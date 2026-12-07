<p align="center"><img src="assets/icon.svg" alt="sdd-html-feature-beta icon" width="96"></p>

# sdd-html-feature-beta

The `develop` branch provides the beta skill alongside the stable `sdd-html-feature`; install it as `sdd-html-feature-beta` without replacing the stable install.

Visual spec-driven development in a single, self-contained HTML page per feature. Review the design, specification and architecture through separate approval gates, challenge the proposal with a fresh reviewer before architecture approval, then build, test and independently verify the result.

## How it works

<img alt="HTML SDD workflow: design, specification, architecture, build and verification" src="assets/infographic.png" height="350">

| Phase | Reviewable result |
| --- | --- |
| Design | Visual proposal, flows, alternatives, reuse, decisions and open questions |
| Spec | Contracts, scenarios and traceability |
| Architecture | Interfaces, dependencies, file-change plan and independent proposal review |
| Build and verify | Tests, implementation, QA and independent grade |
| Approvals | The approvals received in chat |

The page is saved as `sdd/<feature>.html`, works offline and retains readable content without JavaScript. Each page also records its lifecycle (`in-progress`, `paused`, `done`, `dropped` or `superseded`) and the code it covers; `sdd_index.py` turns that into `sdd/INDEX.md`, so any agent changing code can see which specs to follow and which are history; add the [suggested paragraph](docs/guide.md#project-instructions-agentsmd--claudemd) to your `AGENTS.md` or `CLAUDE.md` so every agent checks it. Approval happens in chat. [See the full guide and screenshots](docs/guide.md).

## Quick start

```bash
npx skills add https://github.com/illescasDaniel/sdd-html-feature-skill/tree/develop/skills/sdd-html-feature-beta
```

Ask your agent to use `sdd-html-feature-beta` for a feature. Review the HTML page and approve each gate in chat. See the [manual installation instructions](docs/guide.md#use).

## Experimental: single-approval Markdown variant

`sdd-html-feature-beta-md` exists only on this branch line. It replaces the three approval gates with **one**: the user approves a full design, and everything after that runs without them.

```mermaid
flowchart LR
  classDef gate fill:#fef3c7,stroke:#f59e0b
  classDef auto fill:#dcfce7,stroke:#22c55e
  P[Proposal: design + spec + architecture, always mirrored]:::gate --> A{Approved, no open questions?}:::gate
  A -- changes --> P
  A -- yes --> T[Tests first, then code]:::auto --> R[Two fresh reviewers in parallel]:::auto --> F[One fix round]:::auto --> H[Handoff report]
  R -.-> QA[Black-box QA: uses the app, reads no code]
  R -.-> CR[Code and spec review: reads, never runs]
```

- **One approval, one page.** `sdd/<feature>.md` holds the Design, Spec and Architecture tabs, written together and kept in step: every design frame or flow state and every failure maps to a spec scenario and to the architecture that builds it. In chat the user gets a summary of the spec, the open questions (each with a recommended answer), the design so far and the architecture, and iterates with the agent until nothing is open.
- **The design is the finished product.** For UI changes it is a full, high-fidelity design in a Figma-like tool (FigCraft is the intended default; see [the how-to draft](skills/sdd-html-feature-beta-md/references/design-tool.md)), every screen in every state with real copy; approved frames are exported next to the page so later checks compare against them. For system changes it is Mermaid diagrams, using every type that explains the change (sequence, flowchart, state, class, ER, C4). Wireframe PNGs and the browser step that made them are gone.
- **The spec is complete.** Contracts, scenarios, success criteria, failure handling (retriable or terminal), performance and resource budgets, trust boundaries, compatibility and rollback, and an autonomy boundary that says what the agent may do alone. It is the reference for the checks after the build ([checklist](skills/sdd-html-feature-beta-md/references/spec-contents.md)).
- **Unattended after approval.** Tests first, then code. The agent stops only for destructive or out-of-sandbox actions, for a proposal that turns out to be wrong (which reopens the approval), or when a budget is spent.
- **Two reviewers, one fix round.** A black-box QA tester and a code-and-spec reviewer run in parallel with fresh context. Findings are triaged as claims, fixed test-first, and handed over; a second round happens only on request, because it costs two more subagent runs.

The guidance behind these rules comes from a study guide for the Anthropic Partner Academy CCDV-F course (design doc decisions, failure handling, evals, trust boundaries, human checkpoints, subagent costs); it is cited where it is used and should be re-checked against current documentation. The earlier Markdown gates, the proposal reviewer and the wireframe step are removed; they remain in the git history of `feature/markdown`.

Install it from this branch:

```bash
npx skills add https://github.com/illescasDaniel/sdd-html-feature-skill/tree/feature/markdown/skills/sdd-html-feature-beta-md
```

Status: version 0.3.0, not yet evaluated. The SkillEvaluator 1.3.1 result (A, 100/100, 4 December 2026) belongs to version 0.2.0 and is not valid for this rewrite; [the raw reports](docs/evaluations/2026-12-04-markdown-fork/) are kept as history. Mermaid appears as source in the chat view, since a drawn diagram is larger than the 12 KB chat cap; `scripts/mermaid_check.py` parses every diagram with Mermaid CLI and can write SVG files.

## Requirements and limits

Python 3 runs the page checker and report extractor. Your agent host may not support inline interactive HTML; the saved page remains available locally. QA and grading use independent agents when available, with documented limits and opt-outs. A page interaction is a simulation, not an approval.

## Evaluation

[![NVIDIA SkillEvaluator quality A, 94.8 out of 100; Tier 1 passed; SkillSpector risk 7, one medium advisory](assets/evaluation.svg)](docs/evaluation.md)

The refactored develop candidate gives **A, 94.8/100**, up from B, 89.8 with the same SkillEvaluator 0.9.0 settings. Shorter core instructions, focused references and a concise description improve discoverability and efficiency. Tier 1 passes on the physical checkout; SkillSpector 2.13.3 reports risk **7/100**, one medium tool-scope advisory and no high or critical findings. These keyless static checks do not establish agent performance. The result identifies an uncommitted working tree on `1faeb96`; [evaluation details and raw reports](docs/evaluation.md) include its file hashes and limits.

## Tests

Run `python3 -m unittest discover -s tests -v` for offline checks of the page checkers, report extractor, spec index and the Markdown variant's lint, `proposal` view and Mermaid helper. These script tests do not evaluate whether an agent follows the skill or whether the page works across browsers. [Behavioral cases](evals/README.md) cover approval stops, resume, requirement reopening, proposal review and parent-context isolation; see the [run record](docs/evaluation.md#behavioral-forward-evaluations-27-november-2026) for results and limits.

## License

[MIT](LICENSE).
