# Designing UI in a Figma-like tool

> **Draft.** The agent procedure is final. The FigCraft setup notes come from the project's public listing and were not tried when this was written; the author will verify and polish them on their own machine. Wherever a step below disagrees with what the tool actually does, the tool wins: fix this file.

For a UI change, the design tool file is the design. The user reviews it as the finished product: it must look and read exactly as they expect the final result to. The page and the chat summary only point to it and list its frames.

## What the design must contain

- **Every screen the feature adds or changes, in every state it touches:** default, empty, loading, error (one per failure ID that reaches the screen), success, disabled, and any other state the behaviour creates. A state that is not designed is not decided, and the build would have to guess it.
- **Real copy and real data shapes:** actual labels, messages and numbers from the walkthrough, not lorem ipsum or "Button".
- **Viewports that matter:** the widths the product supports, at least one narrow one (320 px for web) when the screen is responsive. Light and dark if the product has both.
- **Flows:** the transitions between frames (a prototype link or an arrow with the trigger named), so navigation and the order of states are decided too.
- **The project's design system:** reuse its components, tokens and spacing where it has them; a new component is named as new in the page.
- **Fidelity:** exactly what should be built, down to alignment and states. If something is only a sketch, say so in the frame name (`SKETCH`) and do not count it as designed.

## Naming and layout

- One design file page per feature, named after the feature (`csv-export`).
- Frame names `Screen / state` (`Report / too many rows`), each unique, because the page, the scenarios and the QA tester refer to them by name.
- Order frames left to right along the main flow, failure states below the state they come from.
- Put the scenario or failure ID in the frame description (`S2, F1`), so the mirror between design and spec can be checked from either side.

## Agent procedure

1. **Check access at the start.** Look for the design tool's tools (ToolSearch for `figma`, `figcraft`, `penpot`), and for the file the user named. Say what you found. If no design tool is connected, tell the user, and ask whether they will connect one or want to proceed without; a UI proposal without a visual design reaches approval only if the user waives it, which is recorded in Approvals. Describing the screens in text is not a design.
2. **Build the frames** in the tool (create the page, the frames, the components, the flow links) from the walkthrough. Use the tool's linting or audit features, if it has them, to catch off-grid spacing, missing states and contrast problems before the user sees the design.
3. **Mirror into the page.** Fill the Design tab's frame table (frame, node ID, state, viewport, scenario) and the `**Design file:**` line with the file URL and the version or timestamp. Add or update the scenarios for every new frame and state.
4. **Present.** In the chat, give the user the file link, the list of frames that are new or changed this round, and the `proposal` view. The user reviews the frames in the tool; say which ones to open first.
5. **Iterate.** Apply feedback in the tool first, then update the three tabs the same turn, then render again, and name the frames that changed.
6. **Snapshot at approval.** Export every approved frame to PNG into `sdd/assets/<feature>/design/<frame-slug>.png`, embed them in the Design report with `![Report / too many rows](assets/<feature>/design/report-too-many-rows.png)`, and record the file version or timestamp. From then on, the exports are what the QA tester and the code reviewer compare against, since neither is given the tool.
7. **During the build** do not edit the approved frames. A design change found necessary is a stop (`references/workflow.md`, Stops): it reopens the proposal.

## FigCraft (the intended default; unverified draft)

FigCraft is an open-source Figma plugin paired with an MCP server, so a coding agent can create UI, audit, lint and sync tokens in Figma files. From its public listing (repository `divikwu/figcraft`, not independently checked):

- You build it from its GitHub repository with npm (Node.js 20 or later) and import its plugin manifest in Figma Desktop; it is not on the Figma Community.
- The plugin connects to the MCP server through a local WebSocket relay, typically on port 3055 (it tries 3056 to 3060 if that is taken).
- It works alone for UI creation and design quality. The listing says code generation and canvas writes come from Figma's official MCP server, which can run alongside it.

To do on the author's machine, then replace this list with the confirmed steps:

- [ ] Install and connect FigCraft, add its MCP server to the agent host's configuration, and note the exact tool names the agent sees.
- [ ] Confirm which tool creates frames and components, which exports PNGs, and which reads node IDs and file versions.
- [ ] Decide whether the official Figma MCP server is needed for canvas writes or for exports, and how it is authenticated.
- [ ] Write the real "connect and verify" commands here, and the single check an agent runs at the start (step 1 above).
- [ ] Check that the design file link opens for the user and that exports land in `sdd/assets/<feature>/design/`.

Any other tool that lets an agent create frames and export them (the official Figma MCP server, Penpot, and similar) fits the same procedure; only step 1 and the export call change.
