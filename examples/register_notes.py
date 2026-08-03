#!/usr/bin/env python3
"""Template: register any folder of notes as a new skill. Copy + edit."""
import sys
from agent_skills import SkillManifest, register, retrieve

MY_SKILL = SkillManifest(
    name="my_notes",
    source_glob="~/notes/**/*.md",
    tags=["reference"],
)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "register":
        register(MY_SKILL)
    elif len(sys.argv) > 2 and sys.argv[1] == "ask":
        print(retrieve(MY_SKILL.name, " ".join(sys.argv[2:])))
    else:
        print("usage: register | ask <question>")
