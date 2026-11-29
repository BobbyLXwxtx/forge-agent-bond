"""Simple in-memory service for bond issuance and reputation updates."""

from __future__ import annotations
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from .models import (
    Bond,
    BondStatus,
    AgentReputation,
    ReputationEvent,
    Assumption,
    RiskScore,
)


class ForgeService:
    """Minimal bond + reputation service. In-memory for MVP; replace with DB later."""

    def __init__(self):
        self._bonds: Dict[str, Bond] = {}
        self._reputations: Dict[str, AgentReputation] = {}
        self._assumptions: List[Assumption] = []

    # ---------- Bonds ----------
    def issue_bond(
        self,
        agent_id: str,
        amount_cents: int,
        purpose: str,
        conditions: Optional[List[str]] = None,
        days_valid: int = 30,
        currency: str = "usd",
    ) -> Bond:
        bond = Bond(
            agent_id=agent_id,
            amount_cents=amount_cents,
            currency=currency,
            purpose=purpose,
            conditions=conditions or [],
            expires_at=datetime.utcnow() + timedelta(days=days_valid),
        )
        self._bonds[bond.bond_id] = bond
        return bond

    def get_bond(self, bond_id: str) -> Optional[Bond]:
        return self._bonds.get(bond_id)

    def release_bond(self, bond_id: str) -> Optional[Bond]:
        bond = self._bonds.get(bond_id)
        if bond and bond.status == BondStatus.active:
            bond.status = BondStatus.released
            return bond
        return None

    def slash_bond(self, bond_id: str, reason: str) -> Optional[Bond]:
        bond = self._bonds.get(bond_id)
        if bond and bond.status == BondStatus.active:
            bond.status = BondStatus.slashed
            bond.metadata["slash_reason"] = reason
            return bond
        return None

    # ---------- Reputation ----------
    def get_or_create_reputation(self, agent_id: str) -> AgentReputation:
        if agent_id not in self._reputations:
            self._reputations[agent_id] = AgentReputation(agent_id=agent_id)
        return self._reputations[agent_id]

    def record_event(
        self,
        agent_id: str,
        score_delta: float,
        reason: str,
        source_task_id: Optional[str] = None,
        confidence: float = 1.0,
    ) -> AgentReputation:
        rep = self.get_or_create_reputation(agent_id)
        event = ReputationEvent(
            agent_id=agent_id,
            score_delta=score_delta,
            reason=reason,
            source_task_id=source_task_id,
            confidence=confidence,
        )
        rep.history.append(event)
        rep.total_events += 1
        if score_delta >= 0:
            rep.success_count += 1
        else:
            rep.failure_count += 1

        # Simple exponential moving average style update
        alpha = 0.15
        rep.score = max(0.0, min(1.0, (1 - alpha) * rep.score + alpha * (rep.score + score_delta)))
        rep.last_updated = datetime.utcnow()
        return rep

    def compute_risk_score(self, agent_id: str) -> RiskScore:
        rep = self.get_or_create_reputation(agent_id)
        # Naive risk: invert reputation + penalize recent failures
        base = (1.0 - rep.score) * 70
        failure_penalty = min(30.0, rep.failure_count * 3.0)
        score = min(100.0, base + failure_penalty)

        if score < 30:
            recommendation = "allow"
        elif score < 60:
            recommendation = "review"
        else:
            recommendation = "block"

        return RiskScore(
            agent_id=agent_id,
            score=round(score, 2),
            factors={
                "reputation": rep.score,
                "failures": float(rep.failure_count),
                "total_events": float(rep.total_events),
            },
            recommendation=recommendation,
        )

    # ---------- Assumptions (Decision Authority) ----------
    def log_assumption(
        self,
        reason: str,
        decision: str,
        confidence: float,
        source: str,
    ) -> Assumption:
        assumption = Assumption(
            reason=reason,
            decision=decision,
            confidence=confidence,
            source=source,
        )
        self._assumptions.append(assumption)
        return assumption

    def list_assumptions(self, limit: int = 50) -> List[Assumption]:
        return self._assumptions[-limit:]
