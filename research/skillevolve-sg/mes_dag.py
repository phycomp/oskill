"""SQLite-backed evolution graph for MetaSkill-Evolve's branch states.

Nodes store b=(s,m,h) plus evaluation results. Two edge types: lineage
(parent -> direct child) and inspiration (source -> borrowing child). Both
point from an earlier node to a later one, so the graph is acyclic.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class BranchState:
    """One evaluated branch: task skill s, meta-skill m, history h."""

    node_id: int
    s: str
    m: dict
    U: float
    delta_U: float
    tags: tuple[str, ...]
    selection_count: int
    archived: bool

    @property
    def in_archive(self) -> bool:
        """Only ΔU>0 nodes enter the archive; ΔU<=0 stay in G as clues."""
        return self.delta_U > 0


class EvolutionDAG:
    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self._create_schema()

    def _create_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS nodes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                s TEXT NOT NULL,
                m TEXT NOT NULL,
                U REAL NOT NULL,
                delta_U REAL NOT NULL,
                tags TEXT NOT NULL,
                selection_count INTEGER NOT NULL DEFAULT 0,
                archived INTEGER NOT NULL DEFAULT 0,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS edges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                src INTEGER NOT NULL,
                dst INTEGER NOT NULL,
                kind TEXT NOT NULL CHECK(kind IN ('lineage','inspiration')),
                created_at INTEGER NOT NULL,
                FOREIGN KEY(src) REFERENCES nodes(id),
                FOREIGN KEY(dst) REFERENCES nodes(id)
            );
            CREATE INDEX IF NOT EXISTS idx_edges_dst ON edges(dst);
            """
        )
        self.conn.commit()

    # ---- writes ---------------------------------------------------------

    def add_node(
        self,
        *,
        s: str,
        m: dict,
        U: float,
        delta_U: float,
        tags: Iterable[str],
        created_at: int,
    ) -> int:
        cur = self.conn.execute(
            """INSERT INTO nodes(s,m,U,delta_U,tags,archived,created_at)
               VALUES(?,?,?,?,?,?,?)""",
            (
                s,
                json.dumps(m, ensure_ascii=False, sort_keys=True),
                U,
                delta_U,
                json.dumps(list(tags), ensure_ascii=False),
                int(delta_U > 0),
                created_at,
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def add_edge(self, src: int, dst: int, kind: str, created_at: int) -> None:
        if kind not in ("lineage", "inspiration"):
            raise ValueError(f"unknown edge kind: {kind}")
        if src >= dst:
            raise ValueError("edges must point from earlier to later (no cycles)")
        self.conn.execute(
            "INSERT INTO edges(src,dst,kind,created_at) VALUES(?,?,?,?)",
            (src, dst, kind, created_at),
        )
        self.conn.commit()

    def bump_selection(self, node_id: int) -> None:
        self.conn.execute(
            "UPDATE nodes SET selection_count=selection_count+1 WHERE id=?", (node_id,)
        )
        self.conn.commit()

    # ---- reads ----------------------------------------------------------

    @staticmethod
    def _to_state(row: sqlite3.Row) -> BranchState:
        return BranchState(
            node_id=row["id"],
            s=row["s"],
            m=json.loads(row["m"]),
            U=row["U"],
            delta_U=row["delta_U"],
            tags=tuple(json.loads(row["tags"])),
            selection_count=row["selection_count"],
            archived=bool(row["archived"]),
        )

    def get(self, node_id: int) -> BranchState:
        row = self.conn.execute("SELECT * FROM nodes WHERE id=?", (node_id,)).fetchone()
        if row is None:
            raise KeyError(node_id)
        return self._to_state(row)

    def all_nodes(self) -> list[BranchState]:
        rows = self.conn.execute("SELECT * FROM nodes ORDER BY id").fetchall()
        return [self._to_state(r) for r in rows]

    def children_of(self, node_id: int, kind: str = "lineage") -> list[BranchState]:
        rows = self.conn.execute(
            """SELECT n.* FROM edges e JOIN nodes n ON n.id=e.dst
               WHERE e.src=? AND e.kind=? ORDER BY n.id""",
            (node_id, kind),
        ).fetchall()
        return [self._to_state(r) for r in rows]

    def inspirations_for(self, node_id: int) -> list[BranchState]:
        return self.children_of(node_id, kind="inspiration")

    def archive(self) -> list[BranchState]:
        """ΔU>0 nodes only."""
        return [n for n in self.all_nodes() if n.in_archive]

    def find_by_tag(self, tag: str) -> list[BranchState]:
        """Cross-branch retrieval; includes ΔU<=0 nodes by design."""
        return [n for n in self.all_nodes() if tag in n.tags]

    def count_edges(self, kind: str | None = None) -> int:
        if kind is None:
            row = self.conn.execute("SELECT COUNT(*) AS n FROM edges").fetchone()
        else:
            row = self.conn.execute(
                "SELECT COUNT(*) AS n FROM edges WHERE kind=?", (kind,)
            ).fetchone()
        return int(row["n"])

    def close(self) -> None:
        self.conn.close()
