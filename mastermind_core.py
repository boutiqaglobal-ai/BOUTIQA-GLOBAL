"""Safe, dry-run-first coordination core for BOUTIQA GLOBAL AI agents.

This module provides agent registration, task contracts, deterministic policy
checks, a SQLite audit trail, and a dry-run orchestrator. It intentionally does
not execute network, payment, advertising, messaging, deployment, or other
external side effects.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
import json
import os
import sqlite3
from typing import Iterable
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class TaskStatus(str, Enum):
    PROPOSED = "proposed"
    DRY_RUN = "dry_run"
    APPROVAL_REQUIRED = "approval_required"
    DENIED = "denied"


class DecisionStatus(str, Enum):
    ALLOW_DRY_RUN = "allow_dry_run"
    APPROVAL_REQUIRED = "approval_required"
    DENY = "deny"


@dataclass(frozen=True)
class AgentSpec:
    agent_id: str
    name: str
    description: str
    allowed_actions: tuple[str, ...]
    countries: tuple[str, ...] = ("SA",)
    enabled: bool = True

    def __post_init__(self) -> None:
        if not self.agent_id or not self.agent_id.replace("-", "").replace("_", "").isalnum():
            raise ValueError("agent_id must be a non-empty stable identifier")
        if not self.name.strip():
            raise ValueError("agent name is required")
        if not self.allowed_actions:
            raise ValueError("at least one allowed action is required")


@dataclass(frozen=True)
class TaskRequest:
    agent_id: str
    action: str
    objective: str
    country: str = "SA"
    task_id: str = field(default_factory=lambda: str(uuid4()))
    idempotency_key: str = field(default_factory=lambda: str(uuid4()))
    metadata: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.agent_id or not self.action or not self.objective.strip():
            raise ValueError("agent_id, action, and objective are required")
        if len(self.objective) > 1000:
            raise ValueError("objective exceeds 1000 characters")
        if len(self.metadata) > 20:
            raise ValueError("metadata contains too many fields")
        for key, value in self.metadata.items():
            if len(str(key)) > 64 or len(str(value)) > 256:
                raise ValueError("metadata field exceeds allowed length")


@dataclass(frozen=True)
class PolicyDecision:
    status: DecisionStatus
    reason: str
    policy_version: str = "1.0"


# Actions safe enough for planning or local, reversible internal work only.
DRY_RUN_ACTIONS = frozenset({
    "analyze", "draft", "summarize", "classify", "recommend",
    "internal_read", "reversible_internal",
})

# These always require an independently authorized approval workflow.
HIGH_IMPACT_ACTIONS = frozenset({
    "publish", "send_message", "launch_campaign", "spend_budget",
    "change_price", "change_commission", "accept_seller", "verify_supplier",
    "suspend_account", "refund", "capture_payment", "payout", "settlement",
    "change_bank_details", "submit_tax_filing", "submit_customs_declaration",
    "deploy_production", "change_permissions", "delete_data",
})


class AgentRegistry:
    def __init__(self, agents: Iterable[AgentSpec] = ()) -> None:
        self._agents: dict[str, AgentSpec] = {}
        for agent in agents:
            self.register(agent)

    def register(self, agent: AgentSpec) -> None:
        if agent.agent_id in self._agents:
            raise ValueError("agent_id is already registered")
        self._agents[agent.agent_id] = agent

    def get(self, agent_id: str) -> AgentSpec | None:
        return self._agents.get(agent_id)

    def list_agents(self) -> tuple[AgentSpec, ...]:
        return tuple(self._agents[key] for key in sorted(self._agents))


class PolicyEngine:
    """Deterministic allowlist; an LLM cannot override these decisions."""

    def evaluate(self, task: TaskRequest, agent: AgentSpec | None,
                 kill_switch: bool = False) -> PolicyDecision:
        if kill_switch:
            return PolicyDecision(DecisionStatus.DENY, "global_kill_switch_enabled")
        if agent is None:
            return PolicyDecision(DecisionStatus.DENY, "unknown_agent")
        if not agent.enabled:
            return PolicyDecision(DecisionStatus.DENY, "agent_disabled")
        if task.country not in agent.countries:
            return PolicyDecision(DecisionStatus.DENY, "country_not_allowed")
        if task.action in HIGH_IMPACT_ACTIONS:
            return PolicyDecision(DecisionStatus.APPROVAL_REQUIRED,
                                  "high_impact_action_requires_authorized_approval")
        if task.action not in DRY_RUN_ACTIONS:
            return PolicyDecision(DecisionStatus.DENY, "action_not_in_safe_allowlist")
        if task.action not in agent.allowed_actions:
            return PolicyDecision(DecisionStatus.DENY, "action_not_granted_to_agent")
        return PolicyDecision(DecisionStatus.ALLOW_DRY_RUN,
                              "permitted_for_dry_run_only")


class AuditLog:
    """SQLite audit log. Store identifiers and outcomes, never secrets or raw PII."""

    def __init__(self, path: str = "data/mastermind_audit.sqlite3") -> None:
        if path != ":memory:":
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self._db = sqlite3.connect(path)
        self._db.row_factory = sqlite3.Row
        self._db.execute("""
            CREATE TABLE IF NOT EXISTS mastermind_audit (
                event_id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                agent_id TEXT NOT NULL,
                action TEXT NOT NULL,
                country TEXT NOT NULL,
                decision TEXT NOT NULL,
                reason TEXT NOT NULL,
                policy_version TEXT NOT NULL,
                created_at TEXT NOT NULL,
                metadata_json TEXT NOT NULL
            )
        """)
        self._db.execute("""
            CREATE INDEX IF NOT EXISTS idx_mastermind_audit_task
            ON mastermind_audit(task_id, created_at)
        """)
        self._db.commit()

    def record(self, task: TaskRequest, event_type: str,
               decision: PolicyDecision) -> None:
        safe_metadata = {
            str(k): str(v)[:256] for k, v in task.metadata.items()
            if not any(secret in str(k).lower()
                       for secret in ("token", "password", "secret", "authorization", "email", "phone"))
        }
        self._db.execute("""
            INSERT INTO mastermind_audit VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid4()), task.task_id, event_type, task.agent_id, task.action,
            task.country, decision.status.value, decision.reason,
            decision.policy_version, utc_now(),
            json.dumps(safe_metadata, ensure_ascii=False, sort_keys=True),
        ))
        self._db.commit()

    def events_for_task(self, task_id: str) -> list[dict[str, object]]:
        rows = self._db.execute(
            "SELECT * FROM mastermind_audit WHERE task_id=? ORDER BY created_at",
            (task_id,),
        ).fetchall()
        return [dict(row) for row in rows]

    def close(self) -> None:
        self._db.close()


class Mastermind:
    """Coordinates proposals and records policy outcomes; no external execution."""

    def __init__(self, registry: AgentRegistry, audit: AuditLog | None = None,
                 policy: PolicyEngine | None = None) -> None:
        self.registry = registry
        self.audit = audit or AuditLog()
        self.policy = policy or PolicyEngine()
        self.kill_switch = False
        self._seen_idempotency_keys: set[str] = set()

    def set_kill_switch(self, enabled: bool) -> None:
        self.kill_switch = bool(enabled)

    def submit(self, task: TaskRequest) -> dict[str, object]:
        if task.idempotency_key in self._seen_idempotency_keys:
            decision = PolicyDecision(DecisionStatus.DENY, "duplicate_idempotency_key")
            self.audit.record(task, "duplicate_rejected", decision)
            return {"task_id": task.task_id, "status": TaskStatus.DENIED.value,
                    "decision": decision.status.value, "reason": decision.reason}
        self._seen_idempotency_keys.add(task.idempotency_key)

        agent = self.registry.get(task.agent_id)
        decision = self.policy.evaluate(task, agent, self.kill_switch)
        self.audit.record(task, "task_evaluated", decision)

        if decision.status == DecisionStatus.ALLOW_DRY_RUN:
            status = TaskStatus.DRY_RUN
        elif decision.status == DecisionStatus.APPROVAL_REQUIRED:
            status = TaskStatus.APPROVAL_REQUIRED
        else:
            status = TaskStatus.DENIED

        return {
            "task_id": task.task_id,
            "status": status.value,
            "decision": decision.status.value,
            "reason": decision.reason,
            "executed": False,
        }

    def close(self) -> None:
        self.audit.close()


def default_registry() -> AgentRegistry:
    """Initial Saudi-first agent catalogue; capabilities are proposal-only."""
    return AgentRegistry((
        AgentSpec("mastermind", "Mastermind Orchestrator",
                  "Routes tasks and checks policy outcomes.",
                  ("analyze", "summarize", "recommend")),
        AgentSpec("growth-marketing", "Growth and Marketing",
                  "Analyses acquisition and drafts campaign materials.",
                  ("analyze", "draft", "summarize", "recommend")),
        AgentSpec("supplier-intelligence", "Supplier Intelligence",
                  "Researches and scores potential independent sellers.",
                  ("analyze", "classify", "summarize", "recommend")),
        AgentSpec("creative-experience", "Creative and Experience",
                  "Drafts design and accessibility improvements.",
                  ("analyze", "draft", "recommend")),
        AgentSpec("customer-support", "Customer Support",
                  "Drafts policy-grounded customer support responses.",
                  ("analyze", "draft", "summarize", "classify")),
        AgentSpec("trust-safety", "Trust and Safety",
                  "Analyses abuse signals and recommends safe handling.",
                  ("analyze", "classify", "recommend")),
        AgentSpec("analytics-finance", "Analytics and Finance",
                  "Analyses operational metrics without moving funds.",
                  ("analyze", "summarize", "recommend")),
        AgentSpec("compliance-knowledge", "Compliance Knowledge",
                  "Organizes source-backed compliance research.",
                  ("analyze", "summarize", "classify")),
    ))
