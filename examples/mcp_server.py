#!/usr/bin/env python3
"""Expose agent-skills retrieval over MCP.

Any MCP client (Claude Code, Cursor, or a custom agent gateway) can call
these tools to search your indexed skills. This surface is retrieval-only:
it reads knowledge, it never writes or takes actions.

Run over stdio (default, for local MCP clients like Claude Code or Cursor):
    python examples/mcp_server.py

Run over the network (for a remote agent gateway):
    change the run() call at the bottom to transport="sse", then point your
    gateway at  http://<host>:8000/sse

Deps:  pip install "mcp[cli]"
"""

from mcp.server.fastmcp import FastMCP

from agent_skills.skill import retrieve
from agent_skills.store import client
from agent_skills import vault

mcp = FastMCP("agent-skills")


def _safe(skill_name: str, query: str, k: int) -> str:
    """Retrieve, but return a readable message instead of crashing the server."""
    try:
        result = retrieve(skill_name, query, k)
        return result or f"No matches in '{skill_name}' for that query."
    except Exception as e:
        return (f"Could not search '{skill_name}': {e}. "
                f"Call list_skills to see what's available.")


@mcp.tool()
def list_skills() -> str:
    """List the knowledge skills (collections) available to search.
    Call this first to discover what you can query."""
    try:
        cols = client().get_collections().collections
    except Exception as e:
        return f"Could not reach the vector store: {e}"
    if not cols:
        return "No skills registered yet."
    return "Available skills:\n" + "\n".join(f"- {c.name}" for c in cols)


@mcp.tool()
def search_vault(query: str, k: int = 4) -> str:
    """Semantic search over the user's Obsidian vault. Returns the most
    relevant note chunks. Use for anything the user has written in their notes.

    Args:
        query: what to look for, in natural language.
        k: number of chunks to return (default 4).
    """
    return _safe(vault.COLLECTION, query, k)


@mcp.tool()
def search_skill(skill_name: str, query: str, k: int = 4) -> str:
    """Semantic search over a named skill collection (see list_skills).

    Args:
        skill_name: which skill to search, e.g. 'obsidian_vault' or 'work_notes'.
        query: what to look for, in natural language.
        k: number of chunks to return (default 4).
    """
    return _safe(skill_name, query, k)


if __name__ == "__main__":
    mcp.run(transport="stdio")   # switch to "sse" for networked gateway access
