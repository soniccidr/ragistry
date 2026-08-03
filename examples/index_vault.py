#!/usr/bin/env python3
"""Index an Obsidian vault as a retrievable skill."""
import sys
from agent_skills import vault
from agent_skills.skill import retrieve

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sync":
        vault.sync()
    elif len(sys.argv) > 2 and sys.argv[1] == "ask":
        print(retrieve(vault.COLLECTION, " ".join(sys.argv[2:])))
    else:
        print("usage:\n  python examples/index_vault.py sync\n"
              "  python examples/index_vault.py ask <question>")
