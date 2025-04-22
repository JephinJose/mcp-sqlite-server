import sqlite3
import logging
import json
from pathlib import Path
import sqlparse
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("sqlite-mcp")

DB = str(Path(__file__).parent / "sample.db")
mcp = FastMCP("sqlite-sample")


def is_readonly(sql):
    stmts = sqlparse.parse(sql)
    if not stmts:
        return False
    for s in stmts:
        first = s.token_first(skip_cm=True)
        if first is None:
            continue
        if first.normalized.upper() not in ("SELECT", "WITH"):
            return False
    return True


@mcp.tool()
def list_tables() -> list[str]:
    con = sqlite3.connect(DB)
    try:
        rows = con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
        return [r[0] for r in rows]
    finally:
        con.close()


@mcp.tool()
def describe_table(name: str) -> list[dict]:
    con = sqlite3.connect(DB)
    try:
        rows = con.execute(f"PRAGMA table_info({name})").fetchall()
        return [{"name": r[1], "type": r[2], "notnull": bool(r[3]), "pk": bool(r[5])} for r in rows]
    finally:
        con.close()


@mcp.tool()
def query(sql: str) -> dict:
    if not is_readonly(sql):
        return {"error": "only SELECT / WITH queries are allowed"}
    con = sqlite3.connect(DB)
    try:
        cur = con.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        return {"columns": cols, "rows": [list(r) for r in rows], "row_count": len(rows)}
    except sqlite3.Error as e:
        return {"error": str(e)}
    finally:
        con.close()


@mcp.resource("sqlite://schema")
def schema_resource() -> str:
    con = sqlite3.connect(DB)
    try:
        rows = con.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL").fetchall()
        return "\n\n".join(r[0] for r in rows)
    finally:
        con.close()


if __name__ == "__main__":
    log.info(f"starting MCP sqlite server on {DB}")
    mcp.run()
