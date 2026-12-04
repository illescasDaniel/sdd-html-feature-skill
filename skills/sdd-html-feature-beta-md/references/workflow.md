# Workflow and gates

The phase rules for the Markdown page. `SKILL.md` lists the gates; this file holds the rules for each one. Companion files in this folder: `references/reviewer-context.md`, `references/finding-resolution.md`, `references/markdown-page.md` and the agents in `agents/`.

"Render the tab" below means the host's renderer call (Rendering in chat in `SKILL.md`), made in the same turn as the gate; a generated file alone is not a render. **Host rule:** a host with an HTML renderer (Claude desktop, T3 Code, Codex) always gets the HTML view, never Markdown. Check ToolSearch and the host instructions before deciding a host has none, call the renderer, and use `--format md` only on a host with no HTML renderer at all or after the renderer returned an error that you quote in chat.

## 0. Design → design approval

Add the Design tab. It contains:

- The user outcome, a concrete example and boundaries.
- A compact **hero visual** in At a glance: UI mock for frontend, system flow for backend/CLI/library/jobs, both for fullstack, with a text equivalent. Follow Diagrams and visuals in SKILL.md.
- **Full wireframe in the Detailed report** (frontend and fullstack): each screen this feature adds or changes, in each state the change touches (for example empty, loading, error, success), with real copy and one narrow 320 px frame. Untouched screens are not mocked. Other feature types: a `Wireframe: N/A` line with the reason.
- A flow diagram of the main path with real actors and one frame per failure. Stable failure IDs `F1`, `F2`; never renumber.
- A walkthrough of success and failure paths. Frontend: realistic copy and the states each path reaches. Backend/CLI/library/jobs: concrete inputs, outputs, error codes, transcripts, ownership and side effects. Fullstack: map each screen state to the response that causes it.
- Proposed decisions for success criteria, failure handling and recovery, performance and resource budget, trust boundary and validation, compatibility and rollout. State a reason for any inapplicable area. Surface uncertainty; do not invent operational thresholds.
- **Alternatives and reuse:** briefly compare the simplest viable approach with the proposal, including doing nothing when meaningful. Search relevant source for existing components before proposing new ones; record paths/symbols and search scope, or the limitation.
- **Current system:** separate source-backed current behavior from the proposed change; cite the paths/symbols behind material claims. Label unknowns as unknown.
- Out of scope and open questions with a recommended answer. Put open questions in At a glance too, with the same Q ids, options and recommendation.

Before this gate, create design and documentation only. Run the lint, render the Design tab, and end asking for **design approval**. Do not write the spec in the same turn.

## 1. Spec → spec approval

After design approval, resolve unanswered questions and fill the Spec tab. Carry forward agreed answers. Include the five decisions with observable thresholds, contracts and Given/When/Then scenarios with stable IDs `S1`, `S2`. Map every failure ID and material UI state to scenarios; include boundary validation, recovery, partial progress and cancellation when relevant.

One traceability table: design path or state → scenario → planned verification → actual test and code (pending until they exist). Every requirement needs an observable outcome. A material design change returns to design approval. Render the Spec tab and end asking for **spec approval**. Proposed values become approved only with that approval. No production source before it.

## 2. Architecture → architecture approval

Create only the necessary domain types, public interfaces and ports; no adapters, operational migrations, implementation bodies or production UI. Match the project's architecture. List every file change the plan implies as Create, Modify, Delete or Reuse with repository-relative paths, including entry points, config and fixtures. Check current file/API/behavior claims against source and label proposed additions, so an absent planned file is not mistaken for a defect. Record reusable components and why any new equivalent is needed. If no new interface is needed, document that and the existing boundaries; do not invent types.

Add the Architecture tab: a dependency diagram (new, changed, existing, deferred), actual interface diffs, ownership, trust boundaries, test approach, migration order, and a phased plan. Explain every difference from the design. Resolve choices affecting approved behavior or architecture; leave routine implementation choices to the implementer. Run the bounded proposal review below before presenting this gate. Render the Architecture tab and end asking for **architecture approval**. Its `**Gate:**` line states: "After the build, QA and an independent grader run once each automatically. A re-run happens only if you ask. Reply `no QA` or `no grade` to skip either." Record any opt-out in the Approvals tab, in an "Automatic verification" row.

### Bounded proposal review (before architecture approval)

Use `agents/design-reviewer.md` with the fresh-context rules below. It first paraphrases the page without source context, then checks design risks, simplicity, reuse, current-state accuracy and implementation readiness against source. Review all three proposal tabs together; do not add a reviewer swarm or another approval gate.

**Budget:** one initial reviewer and at most one targeted re-check, default 10 minutes per run, per architecture approval cycle. Count failed or timed-out dispatches as attempts; do not retry outside the cap. This budget is separate from the post-build verification budget. Wording edits, findings and resumes do not reset it. A newly approved material design/spec revision may start a new cycle; record the revision and added review cost at its gate. Never re-run merely to obtain a favorable verdict.

**Record and resolve:** put the original paraphrase, result, R# findings, coverage and context receipt in Architecture's detailed report. Its glance shows the result, unresolved findings, limitations, attempts used and the fact that the review is advisory. Apply the finding-resolution rules in `references/finding-resolution.md` to fix, contest with evidence, escalate or decline each finding. Approved design/spec changes return to their owning gate before dependent work. A contested material finding remains visible for the user's decision. If review is skipped, unavailable or incomplete, say so at the architecture gate; do not call self-review independent. Record the skip in Approvals as a workflow choice, not approval.

## 3. Tests and implementation (Build tab, no render of its own)

After architecture approval, derive tests from the scenarios and run them before implementing; distinguish behavioral failures from setup or import failures. Implement in small chunks until scenario coverage and the project's documented quality gate pass. Use fast deterministic tests for core behavior, plus adapter, integration or UI checks where the requirement lives; an all-fakes suite cannot establish real I/O or browser behavior.

Keep the traceability table honest. Never mark a row "done" on manual-only verification; label it manual. Show what ran and what did not. Build does not stop for a render: its result is the first row of the Verify scorecard. Its `**Gate:**` line says QA and grade follow. Do not weaken tests to hide a mismatch. If implementation exposes a flawed requirement, stop dependent work, propose the change to the affected tabs and seek approval for the changed gate before editing them as approved content. Pure wording fixes need no new gate; changes to behavior, scope, contracts, migration, trust boundaries or approved UI do.

## Reviewer context

Before any independent run, read `references/reviewer-context.md`: explicitly disable parent conversation inheritance, pass artifact paths and selected sources rather than private reasoning, and record actual completion and available read evidence. If fresh context is unavailable, label the run unavailable; any main-agent substitute is "not independent". Conversation isolation does not establish filesystem or host-instruction isolation.

Before resolving any R#/Q#/G# finding, read `references/finding-resolution.md`. Preserve the original finding, severity, classification and verdict; add evidence-backed author responses separately. Unresolved contests cannot establish PASS.

## Verification (QA and grade)

Order: build gate passes → **QA** → fix round if QA found defects → **grader** on the post-fix state → fix round if needed → handoff. The grader sees the code after the QA fixes and the QA evidence; fixes made after the grade are re-checked with the quality gate only and listed in the Verify tab as not re-graded.

- **Runs.** Each approved revision gets at most one QA run and one grade run, started automatically after the build. Skip either if the user replied `no QA` or `no grade`, or when the skip rules below apply. One extra run (a QA or grader re-run) happens only when the user asks for it in chat. Never re-spawn just to get a PASS. A QA re-check the grader asks for is listed under Not verified unless the user asks for it.
- **QA** (`agents/qa-tester.md`): runs approved scenarios against the built feature in a temporary copy/worktree; never edits source or uses production/secrets. Pass approved S/F IDs, at most 5 marked extra probes, the feature-specific playbook and a default 20-minute limit. Preserve per-run evidence paths.
- **Grade** (`agents/code-grader.md`): reads the post-fix code, full diff and QA evidence. It may run only the project's documented quality gate and the read-only page lint, never exploratory commands. Missing runtime evidence is recorded as a limitation in the grade; it is not a reason to spawn another run.
- **Skips.** No runtime (docs, guidance, types, config only): QA is n/a with the reason, or, when the user wants one, a behaviour check run by a fresh agent that the main agent spawns (it counts as the QA run) and labelled an *observation* naming the model; the grader still runs. Delegation unavailable: say so; label any implementer QA "not independent" and never call self-review independent. The Verify glance records what ran, n/a, skipped or unavailable, the reason, the model used and the spawns used.
- **Fix to pass.** Every QA defect (`Q#`, result `differs`, or an `extra` probe that found a defect) and every grader finding behind a PARTIAL or FAIL criterion (`G#`) carries a Fix to pass: the exact change with its file and location, and the new or changed test that proves it. The test must fail on the current code and pass after the fix. QA and the grader write the Fix to pass; when you spawn them, ask for it in this form. The implementer copies it unchanged and never writes or edits one. Where the approved spec already decides the behaviour but no scenario or test covers it, the fix is a new test that pins it. If a test would decide behaviour the approved spec leaves open, the reviewer labels the finding *requirement*; its Fix to pass is then the proposed change to the owning tab, not code, and follows the gate-reopening rule below. The implementer never relabels a finding. A finding that cannot be made this specific stays open as a limitation; do not guess a fix.
- **Fix budget.** At most two fix rounds per approved revision, shared by QA and grade findings. A round applies the Fix to pass items, reruns the quality gate and re-checks the affected scenarios yourself (labelled not independent; no new spawn). When the budget is spent, stop, record what was fixed, declined and still open, and hand over.
- **Flawed requirement.** QA and the grader label every finding *implementation* (code differs from the approved spec) or *requirement* (the spec, a contract or the approved UI is wrong, contradictory or impossible), with the evidence. An implementation finding uses a fix round. A requirement finding is never fixed silently and costs no round, but it never changes the spec on the agent's own authority: stop dependent work, show the user the finding and a proposed change, and only with the user's approval in chat update the owning tab and reopen that gate (recorded in the Approvals tab). If the user declines, record it as an accepted limitation. After re-approval the fix budget resets for the new revision (tell the user the added cost when asking for re-approval), and QA re-runs on the affected IDs before a full grade. If the user cannot be reached, record the finding as open, stop and hand over. A second requirement reopening of the same gate stops the automatic flow: hand the decision back to the user.
- **Page lint and paths.** Run `python3 <skill-dir>/scripts/md_view.py --check sdd/<feature>.md`. QA and the grader read `sdd/<feature>.md`.

Record in the Verify tab what was fixed, declined (with the reason) and still open, and what nobody verified. Never claim complete when requirements remain unmet. The Verify tab's layout is in `references/markdown-page.md`.

## Approvals tab

Record only approvals actually received in chat: gate, date, approved content, the user's words. A hash of the approved tab is optional and identifies what was approved, not what the page now shows. Later status or traceability edits are not re-approvals. Record the proposal-review choice, cycle/revision and attempts separately from gate approvals; a review result is never an approval. The Approvals tab is a Markdown table; its rules are in `references/markdown-page.md`.

Publishing, deployment, installation and commits are separate actions requiring their own authorization.

