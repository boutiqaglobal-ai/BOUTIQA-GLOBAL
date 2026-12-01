"""Minimal WSGI API for the Saudi communication hub.

Deploy behind HTTPS with a production WSGI server and reverse proxy. This module
does not start a public server or configure DNS/TLS on its own.
"""
import hmac, json, os
from wsgiref.util import request_uri
from saudi_communication_hub import (
    Channel, CommunicationError, CommunicationRequest, MessagePurpose,
    build_hub_from_env, verify_meta_signature,
)

MAX_BODY = 64 * 1024

class CommunicationAPI:
    def __init__(self, hub=None, admin_token=None, meta_verify_token=None,
                 meta_app_secret=None):
        self.hub = hub or build_hub_from_env()
        self.admin_token = admin_token if admin_token is not None else os.getenv("BOUTIQA_ADMIN_API_TOKEN", "")
        self.meta_verify_token = meta_verify_token if meta_verify_token is not None else os.getenv("META_WEBHOOK_VERIFY_TOKEN", "")
        self.meta_app_secret = meta_app_secret if meta_app_secret is not None else os.getenv("META_APP_SECRET", "")

    @staticmethod
    def _response(start_response, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        start_response(status, [("Content-Type", "application/json; charset=utf-8"),
                                ("Content-Length", str(len(body))),
                                ("Cache-Control", "no-store")])
        return [body]

    def __call__(self, environ, start_response):
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "/")
        if method == "GET" and path == "/health":
            return self._response(start_response, "200 OK", {"status": "ok", "country": "SA"})
        if path == "/webhooks/meta" and method == "GET":
            return self._meta_verify(environ, start_response)
        if path == "/webhooks/meta" and method == "POST":
            return self._meta_event(environ, start_response)
        if path == "/v1/messages" and method == "POST":
            return self._send_message(environ, start_response)
        return self._response(start_response, "404 Not Found", {"error": "not_found"})

    def _authorized(self, environ):
        if not self.admin_token:
            return False
        supplied = environ.get("HTTP_AUTHORIZATION", "")
        return hmac.compare_digest(supplied, "Bearer " + self.admin_token)

    def _read_body(self, environ):
        try:
            length = int(environ.get("CONTENT_LENGTH") or "0")
        except ValueError:
            raise CommunicationError("Invalid content length.")
        if length <= 0 or length > MAX_BODY:
            raise CommunicationError("Request body missing or too large.")
        return environ["wsgi.input"].read(length)

    def _send_message(self, environ, start_response):
        if not self._authorized(environ):
            return self._response(start_response, "401 Unauthorized", {"error": "unauthorized"})
        try:
            data = json.loads(self._read_body(environ))
            req = CommunicationRequest(
                channel=Channel(data["channel"]),
                recipient=data["recipient"],
                body=data["body"],
                purpose=MessagePurpose(data["purpose"]),
                country_code=data.get("country_code", "SA"),
                template_name=data.get("template_name"),
                template_language=data.get("template_language", "ar"),
                correlation_id=data.get("correlation_id"),
            )
            result = self.hub.dispatch(req)
            return self._response(start_response, "202 Accepted", {
                "status": result.status, "channel": result.channel,
                "provider_message_id": result.provider_message_id,
                "detail": result.detail,
            })
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            return self._response(start_response, "400 Bad Request", {"error": "invalid_request", "detail": str(exc)[:200]})
        except CommunicationError as exc:
            return self._response(start_response, "422 Unprocessable Entity", {"error": "policy_or_provider_rejected", "detail": str(exc)[:200]})

    def _meta_verify(self, environ, start_response):
        from urllib.parse import parse_qs
        query = parse_qs(environ.get("QUERY_STRING", ""))
        mode = query.get("hub.mode", [""])[0]
        token = query.get("hub.verify_token", [""])[0]
        challenge = query.get("hub.challenge", [""])[0]
        if mode == "subscribe" and self.meta_verify_token and hmac.compare_digest(token, self.meta_verify_token):
            body = challenge.encode("utf-8")
            start_response("200 OK", [("Content-Type", "text/plain"), ("Content-Length", str(len(body)))])
            return [body]
        return self._response(start_response, "403 Forbidden", {"error": "verification_failed"})

    def _meta_event(self, environ, start_response):
        try:
            raw = self._read_body(environ)
        except CommunicationError as exc:
            return self._response(start_response, "400 Bad Request", {"error": str(exc)})
        signature = environ.get("HTTP_X_HUB_SIGNATURE_256", "")
        if not verify_meta_signature(self.meta_app_secret, raw, signature):
            return self._response(start_response, "401 Unauthorized", {"error": "invalid_signature"})
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            return self._response(start_response, "400 Bad Request", {"error": "invalid_json"})
        # Store provider event IDs before downstream processing to make retries safe.
        entries = event.get("entry", []) if isinstance(event, dict) else []
        accepted = 0
        for entry in entries:
            event_id = str(entry.get("id") or "")
            if event_id and self.hub.store.record_event_once("meta", event_id):
                accepted += 1
        return self._response(start_response, "200 OK", {"received": True, "new_events": accepted})
