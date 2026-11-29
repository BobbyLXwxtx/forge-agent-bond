"""Forge core data models: Bond, Reputation, Assumption, Risk Score."""

from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def new_id(prefix: str = "") -> str:
    return f"{prefix}{uuid4().hex[:12]}" if prefix else str(uuid4())


class BondStatus(str, Enum):
    active = "active"
    released = "released"
    slashed = "slashed"
    disputed = "disputed"
    expired = "expired"


class Bond(BaseModel):
    bond_id: str = Field(default_factory=lambda: new_id("bond_"))
    agent_id: str
    amount_cents: int
    currency: str = "usd"
    status: BondStatus = BondStatus.active
    purpose: str
    conditions: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ReputationEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: new_id("rep_"))
    agent_id: str
    score_delta: float  # positive or negative
    reason: str
    source_task_id: Optional[str] = None
    confidence: float = 1.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentReputation(BaseModel):
    agent_id: str
    score: float = 0.5  # 0.0 – 1.0
    total_events: int = 0
    success_count: int = 0
    failure_count: int = 0
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    history: List[ReputationEvent] = Field(default_factory=list)


class Assumption(BaseModel):
    """From the Autonomous Engineering Swarm Decision Authority Framework."""
    assumption_id: str = Field(default_factory=lambda: new_id("A-"))
    reason: str
    decision: str
    confidence: float
    source: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    validated: bool = False
    validation_result: Optional[str] = None


class RiskScore(BaseModel):
    agent_id: str
    score: float  # 0–100
    factors: Dict[str, float] = Field(default_factory=dict)
    recommendation: str  # allow / review / block
    computed_at: datetime = Field(default_factory=datetime.utcnow)
