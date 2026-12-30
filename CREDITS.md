# Credits

`verify-agent-work` adapts several ideas from public engineering write-ups and agent documentation, rewritten into a standalone, tool-agnostic workflow:

- **Anthropic** — Separating generation from evaluation and grading work against explicit criteria instead of letting an agent judge its own output.
  - [Building effective AI agents](https://www.anthropic.com/research/building-effective-agents)
  - [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps)
- **Cursor** — Having agents verify changes in an execution environment and attach concrete artifacts (command logs, screenshots, recordings) to pull requests.
  - [Cursor agents can now control their own computers](https://cursor.com/blog/agent-computer-use)
- **Cognition (Devin)** — Drafting a focused test plan and recording real execution evidence in a browser for reviewers.
  - [Testing & Video Recordings](https://docs.devin.ai/work-with-devin/testing-and-recordings)
  - [Verifying Agentic Development at Scale](https://cognition.com/blog/testing-development)
- **GitHub Copilot** — Enforcing separation of duties so a coding agent cannot approve or merge its own pull request.
  - [Risks and mitigations for GitHub Copilot cloud agent](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/risks-and-mitigations)
