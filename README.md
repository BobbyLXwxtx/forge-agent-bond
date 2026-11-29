# Forge – Agentic Risk Layer

**The missing trust and risk infrastructure for multi-agent systems.**

Forge provides bonding, reputation scoring, escrow, and performance guarantees for autonomous agents. Built to sit on top of the [Vesper Orchestrator](https://github.com/BobbyLXwxtx/vesper-orchestrator).

## Install

```bash
pip install -e .
```

## Quick Use

```python
from forge import ForgeService

svc = ForgeService()

# Issue a performance bond
bond = svc.issue_bond(
    agent_id="research_agent",
    amount_cents=50000,          # $500
    purpose="Guarantee research quality for client deliverable",
    conditions=["Output must pass confidence threshold 0.8"],
)

# Record reputation events
svc.record_event("research_agent", score_delta=0.1, reason="High-quality report delivered")
svc.record_event("research_agent", score_delta=-0.2, reason="Missed deadline")

# Compute risk
risk = svc.compute_risk_score("research_agent")
print(risk.recommendation)   # allow | review | block

# Log autonomous assumptions (Decision Authority)
svc.log_assumption(
    reason="Missing explicit validation rule",
    decision="Use existing customer validation standard",
    confidence=0.87,
    source="Customer ADR 14",
)
```

## Models

- `Bond` / `BondStatus`
- `AgentReputation` / `ReputationEvent`
- `Assumption`
- `RiskScore`
- `ForgeService` (in-memory)
- `SQLiteForgeService` (file-backed)

## Status

- Data models + in-memory service: live
- SQLite persistence (`SQLiteForgeService`): live
- Used by the Vesper combined CLI and FastAPI demo
- Public site: https://bobbylxwxtx.github.io/vesper-landing/

Part of the Vesper Autonomous Enterprise system.
