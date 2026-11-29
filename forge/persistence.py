"""SQLite persistence for ForgeService."""

from __future__ import annotations
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .models import Bond, BondStatus, AgentReputation, ReputationEvent, Assumption, RiskScore
from .service import ForgeService


class SQLiteForgeService(ForgeService):
    """ForgeService backed by a local SQLite database."""

    def __init__(self, db_path: str = "forge.db"):
        super().__init__()
        self.db_path = Path(db_path)
        self._init_db()
        self._load()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS bonds (
                    bond_id TEXT PRIMARY KEY,
                    data TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reputations (
                    agent_id TEXT PRIMARY KEY,
                    data TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS assumptions (
                    assumption_id TEXT PRIMARY KEY,
                    data TEXT NOT NULL,
                    created_at TEXT
                );
                """
            )

    def _load(self) -> None:
        with self._connect() as conn:
            for row in conn.execute("SELECT data FROM bonds"):
                bond = Bond.model_validate_json(row["data"])
                self._bonds[bond.bond_id] = bond
            for row in conn.execute("SELECT data FROM reputations"):
                rep = AgentReputation.model_validate_json(row["data"])
                self._reputations[rep.agent_id] = rep
            for row in conn.execute("SELECT data FROM assumptions ORDER BY created_at"):
                assumption = Assumption.model_validate_json(row["data"])
                self._assumptions.append(assumption)

    def _save_bond(self, bond: Bond) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO bonds (bond_id, data) VALUES (?, ?)",
                (bond.bond_id, bond.model_dump_json()),
            )

    def _save_reputation(self, rep: AgentReputation) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO reputations (agent_id, data) VALUES (?, ?)",
                (rep.agent_id, rep.model_dump_json()),
            )

    def _save_assumption(self, assumption: Assumption) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO assumptions (assumption_id, data, created_at) VALUES (?, ?, ?)",
                (assumption.assumption_id, assumption.model_dump_json(), assumption.created_at.isoformat()),
            )

    # Override mutating methods to persist
    def issue_bond(self, *args, **kwargs) -> Bond:
        bond = super().issue_bond(*args, **kwargs)
        self._save_bond(bond)
        return bond

    def release_bond(self, bond_id: str) -> Optional[Bond]:
        bond = super().release_bond(bond_id)
        if bond:
            self._save_bond(bond)
        return bond

    def slash_bond(self, bond_id: str, reason: str) -> Optional[Bond]:
        bond = super().slash_bond(bond_id, reason)
        if bond:
            self._save_bond(bond)
        return bond

    def record_event(self, *args, **kwargs) -> AgentReputation:
        rep = super().record_event(*args, **kwargs)
        self._save_reputation(rep)
        return rep

    def log_assumption(self, *args, **kwargs) -> Assumption:
        assumption = super().log_assumption(*args, **kwargs)
        self._save_assumption(assumption)
        return assumption
