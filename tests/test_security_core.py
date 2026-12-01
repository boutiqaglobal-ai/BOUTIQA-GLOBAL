import unittest
from security_core import (
    create_hmac_webhook_signature, generate_secret_token, hash_password,
    require_secret_from_env, verify_hmac_webhook, verify_password,
)

class SecurityCoreTests(unittest.TestCase):
    def test_password_hash_and_verify(self):
        encoded = hash_password("a-long-unique-password-2026")
        self.assertTrue(verify_password("a-long-unique-password-2026", encoded))
        self.assertFalse(verify_password("wrong-password-2026", encoded))

    def test_password_rejects_short_value(self):
        with self.assertRaises(ValueError):
            hash_password("short")

    def test_token_requires_256_bits(self):
        self.assertGreaterEqual(len(generate_secret_token()), 40)
        with self.assertRaises(ValueError):
            generate_secret_token(16)

    def test_webhook_signature_and_replay_window(self):
        secret = "test-secret-that-is-long-enough"
        body = b'{"event":"order.shipped"}'
        signature = create_hmac_webhook_signature(secret, "1700000000", body)
        self.assertTrue(verify_hmac_webhook(secret, "1700000000", body, signature,
                                           now=1700000000))
        self.assertFalse(verify_hmac_webhook(secret, "1700000000", body + b"x",
                                            signature, now=1700000000))
        self.assertFalse(verify_hmac_webhook(secret, "1700000000", body, signature,
                                            now=1700001000))

    def test_secret_loader_fails_closed(self):
        with self.assertRaises(RuntimeError):
            require_secret_from_env("BOUTIQA_TEST_SECRET_THAT_SHOULD_NOT_EXIST")

if __name__ == "__main__":
    unittest.main()
