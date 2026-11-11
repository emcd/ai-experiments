# Project Guidance

Project-owned knowledge the generated `AGENTS.md` entrypoint must not own.
Structured tracking stays in `nb`.

## Purpose

Provide an application for interacting with AI providers, invoking tools, and
ingesting web content into vector databases.

## Tech Stack

Python, Hatch, Holoviz Panel, OpenAI and Anthropic clients, and OpenSpec.

## Notes

- Architecture and design: `documentation/architecture/`.
- Team organization, role ownership, signoff policy, and merge workflow:
  `ai-experiments:coordination/general/2`.
- Lanes use independent clones under `~/src/CLONES/ai-experiments/<lane>`.
  Synchronize with `git pull --rebase` from the integration repository. Integration
  fetches reviewed commits from lane clones; merges and pushes require human
  approval.
- Application inspection: `hatch run aiwb-application inspect`.
