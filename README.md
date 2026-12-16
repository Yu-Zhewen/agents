# Coordinate existing agents through GitHub Issues

Use one issue for shared decisions and one per workstream. People can ask questions in plain English, and workers can raise decisions on their own trackers. A job can be **running** and **waiting-for-instructions** at the same time.

[Read the skill](.agents/skills/coordinate-github-issues/SKILL.md) · [Download the skill ZIP](https://github.com/Yu-Zhewen/agents/releases/latest/download/coordinate-github-issues.zip) · [Implementation guide](.agents/skills/coordinate-github-issues/references/implementation.md)

## Try it offline

1. Extract the ZIP or copy the complete `.agents/skills/coordinate-github-issues` folder. Open `SKILL.md` in your agent or install the folder in its skills directory.
2. From that folder, run `python -B scripts/rehearse.py` with Python 3.10 or newer. The examples use fictional data. They exercise routing, duplicate suppression, crash recovery and independent labels without contacting any service.
3. Ask your agent to plan the setup. For example, use this prompt.

> Use $coordinate-github-issues to design a dry run with my existing chats. Show which issue maps to each conversation, how you will verify progress and which actions need permission. Keep live writes and scheduling disabled.

## Connect your own tools

The skill includes a [blank project map](.agents/skills/coordinate-github-issues/assets/project-map.example.json), [issue templates and operating rules](.agents/skills/coordinate-github-issues/references/operations.md), and a recurring check prompt. Your agent needs authenticated GitHub access, a way to address the intended conversations, private durable storage and a scheduler for unattended checks. Installing the skill by itself starts no background service.

Keep your live tracker private if it contains private work. Store populated maps, receipts, credentials and conversation history outside the shared skill. A comment can request a discussion. It cannot by itself authorize changes to code, access or jobs.
