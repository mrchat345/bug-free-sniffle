# Hermes + Oh My Hermes + OmniRoute: ChatGPT Productivity Roadmap

## Prototype utilisable

La cible comprend [le framework OMH et l’application graphique Omher](docs/omher.md), tous deux reliés à votre Hermes et votre OmniRoute existants. `start-workstation.ps1` ouvre Omher ; `-Hermes` ouvre Hermes Desktop standard et `-Web` sa Webapp. Le [prototype local](docs/prototype.md) reste accessible avec `-Prototype`. Pour configurer un nouveau poste : `py -3 workstation.py setup --hermes-config <votre-config-Hermes> --model <votre-modèle>`, puis `install-omher.ps1` et `start-omher.ps1`.

## Objective

**Exigence explicite du propriétaire : livrer à la fois le framework Oh My Hermes (OMH) et son application graphique dédiée Omher. Les deux sont obligatoires.** Installer le plugin OMH dans Hermes Desktop standard, ouvrir la Webapp Hermes ou fournir une interface prototype ne remplace pas l’intégration d’Omher. Voir le [périmètre attendu et les critères de validation](docs/required-deliverables.md) et le [suivi #65](https://github.com/mrchat345/bug-free-sniffle/issues/65).

Build a reliable, general-purpose AI workstation around Hermes Agent, **Oh My Hermes (OMH) as the base operating and orchestration framework**, OmniRoute as the model gateway, and **Agent Master Skills as the community skill source**, using legitimate free-tier model access (e.g., Claude Sonnet 4.5, Qwen, and other available models). Aim for comparable **end-to-end task productivity**, not identical model intelligence or an imitation of the ChatGPT interface.

The target is an assistant that understands a request, plans when necessary, executes real actions, handles recoverable errors, checks its results, and delivers usable work with minimal supervision.

> Status: Proposed implementation roadmap. Unchecked items are planned work, not claims of completed functionality. Exact options depend on installed versions and enabled providers.

## Chosen foundation and ownership

This repository is the customization and integration project. It does not need to reimplement Hermes, OMH, OmniRoute, or an entire community skill repository.

| Upstream | Role in this project |
| --- | --- |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) | Core assistant runtime; native tool execution, sessions, gateway and model API access |
| [Oh My Hermes framework (OMH)](https://github.com/rlaope/oh-my-hermes) | Required operating/orchestration framework: plugin, skills, routing, DAGs, persistent goals, specialist agents, memory and verification |
| [Omher desktop](https://omher.app/) | Required visual application from Oh My Hermes, connected to the same Hermes/OMH environment; distinct from standard Hermes Desktop |
| [OmniRoute](https://github.com/ahmadkl/OmniRoute) | OpenAI-compatible model gateway: permitted free-tier providers, model aliases, availability and provider failover |
| [Agent Master Skills](https://github.com/LeoYeAI/agent-master-skills) | External catalog of candidate domain skills; add reviewed, compatible, licensed skills selectively |
| This repository | Integration configuration, approved skill manifests, original gap-filling skills/adapters, fault-injection tests, productivity benchmarks and deployment documentation |

Prefer installing the supported OMH plugin and skills over forking or patching core Hermes. Keep the working Hermes and OmniRoute setup intact. Only fork OMH or patch Hermes if a reproducible gap cannot be addressed with configuration, an existing hook, an extension, or an upstream fix. Never create a second orchestrator or memory engine merely because the original plan proposed one.

### Documentation-based gap analysis

These capabilities are documented by OMH upstream; they are **not yet verified against the local installation**. The implementation work is to configure, extend and test them, not to build them twice.

| Capability | Reuse from upstream | Remaining work |
| --- | --- | --- |
| Planning and dependency execution | OMH DAG, planning/interview workflows | Select appropriate workflow for general tasks; acceptance tests |
| Specialist work | OMH Agents, category-based routing, specialist skill catalog | Match categories to actual OmniRoute models; add non-coding workflows |
| Goal persistence | OMH Persistent, existing ledgers/journals, pause/resume | Test provider interruption, gateway restart, resume and non-duplicate effects |
| Model selection | OMH category chains; OmniRoute gateway combos | Map exact aliases, reconcile two fallback layers, enforce budgets |
| Error handling | Hermes retries/fallbacks; OMH documented local middleware and repair workflows | Reproduce remote-provider stream truncation and malformed calls through OmniRoute; close only demonstrated gaps |
| Memory | Hermes native memory; OMH reviewed project memory and scoped recall | Configure recall scopes, privacy and restart tests |
| Verification | OMH evidence gates, DAG verification and QA workflows | Add domain-specific artifact validation |
| Coding support | OMH coding skills, optional LSP, codegraph and fanout | Validate language-specific tooling and route quality |
| Interface | Existing `omh` TUI and `omher` desktop | Configure and validate; no custom frontend required |
| Productivity capabilities | Hermes tools, OMH workflows, selected Agent Master Skills | Office files, data analysis, research, media and approved service integrations |
| Measurement | OMH telemetry and upstream evaluation infrastructure | Measure general-purpose tasks under the user's free-tier configuration |

## Skill catalog and next improvements

The repository includes an offline [catalog of 3,245 upstream skill directories](catalog/agent-master-skills.json), a [name search tool](scripts/find_skills.py), and a [skill discovery workflow](skills/skill-catalog-discovery/SKILL.md). Catalog entries are candidates. License, presence of SKILL.md and Hermes compatibility still require review.

Run `python scripts/find_skills.py research` from the repository root to find candidates without loading the whole catalog into model context. See the [integration guide](docs/skill-catalog.md) for setup and limitations.

For the next implementation milestones, see [Productivity improvements](docs/productivity-improvements.md). These cover tool access, free-tier limits, recovery, skill routing, validation and benchmarking.

## Architecture

```mermaid
flowchart TD
    U[User] --> O[Oh My Hermes TUI / omher / chat]
    O --> H[Hermes Agent runtime]
    O --> P[OMH: Agents, DAG, Persistent]
    P --> H
    P --> R[OMH category model chains]
    R --> H
    H --> G[OmniRoute: eligible model and provider routing]
    G --> M[Authorized free-tier models / optional local fallback]
    H --> S[OMH skills + reviewed Agent Master Skills + original skills]
    H --> T[Native tools and MCP integrations]
    O --> W[OMH reviewed memory and task ledgers]
    H --> W
    P --> V[OMH evidence gates + domain validators]
    T --> V
    S --> V
    V -->|Pass| D[Deliver result]
    V -->|Recoverable failure| P
    V -->|Blocked or unsafe| C[Ask user or report blocker]
```

Use Hermes and OMH's supported capabilities before writing custom infrastructure. Preserve a working installation, prefer configuration and supported extensions to edits of core code, and keep any necessary patches small and testable.

## Phase 0 — Inventory and baseline

- [ ] Record Hermes, OMH, OmniRoute, operating system, and runtime versions; select compatible release versions.
- [ ] Install or configure OMH via its supported setup procedure in an isolated profile or test installation first (see [upstream installation](https://github.com/rlaope/oh-my-hermes/blob/main/docs/INSTALLATION.md)).
- [ ] Record the resolved OMH and Agent Master Skills upstream commit/release revisions in an integration manifest. Do not track moving branches blindly.
- [ ] Run `omh doctor` as well as Hermes diagnostics and inspect `omh model` / `omh model-chains show` for the actual route mapping.
- [ ] Verify the existing OmniRoute account and model endpoint configuration remains intact.
- [ ] Back up configuration, skills, and agent profiles; never commit credentials or personal data.
- [ ] Run Hermes diagnostics and verify that every currently enabled tool works.
- [ ] Inventory connected models, tool-calling support, vision support, context limits, permitted usage, and quotas.
- [ ] Record a baseline from the benchmark below using the existing setup.
- [ ] Document how to roll back configuration changes.

**Done when:** the current system is reproducible, known-good settings are backed up, and baseline results are recorded.

## Phase 1 — Reliability and automatic error recovery (highest priority)

The task should not end immediately when a model emits an invalid tool call, the provider truncates a response, or a transient error occurs. Reuse OMH Persistent, DAG repair, and Hermes fallback first. OMH's documented local-model middleware also handles repeated calls and leaked tool calls; a loopback OmniRoute endpoint may trigger local posture even though its upstream inference is remote. Verify effective settings and behavior instead of assuming a proxy is a local model.

- [ ] Enable and test Hermes's existing provider fallback and retry support.
- [ ] Configure OmniRoute health checks, fallback candidates, and appropriate timeouts.
- [ ] Classify provider, response-parsing, tool, context, and execution failures separately.
- [ ] Validate tool names and arguments before execution; return structured, actionable errors.
- [ ] Detect malformed responses, repeated tool calls, and output repetition loops.
- [ ] Test OMH's existing middleware, repair budgets and goal continuation against the actual OmniRoute response formats (including a simulated truncated repetition loop).
- [ ] Add a bounded repair/retry extension only for confirmed missing paths, using a different model or equivalent tool when appropriate.
- [ ] Coordinate timeout and retry budgets across OMH, Hermes and OmniRoute to avoid multiplying retries.
- [ ] Save task state and completed steps before retrying or switching providers.
- [ ] Never replay a side-effecting action unless its previous outcome is confirmed and a retry is safe.
- [ ] Surface terminal blockers and permit user cancellation; avoid indefinite retry loops.
- [ ] Include diagnostic logs with secrets and sensitive content redacted.

| Failure | Expected handling |
| --- | --- |
| HTTP 429 / exhausted quota | Honor retry-after if relevant; select healthy authorized fallback |
| Timeout / transient provider failure | Retry with backoff; fail over within budget |
| Malformed or truncated response / repetition | Discard invalid output; retry or switch to a compatible model |
| Unknown tool or invalid arguments | Re-read available tool schema, repair call, or select another tool |
| Context overflow | Compress context, preserve essential facts and task progress |
| Failed shell command | Inspect exit code/output, diagnose, correct and verify |
| Missing integration | Try a permitted alternative or ask for required access |
| Bad generated artifact | Inspect, repair, regenerate and revalidate |
| Interrupted task | Resume from persistent checkpoint |
| Uncertain destructive action | Stop and request approval or verify prior outcome |

Suggested initial policy: no more than two repairs for a repeated failure signature; cap total attempts, provider switches, time and token consumption per task. Tune against real tests rather than assuming every failure is retryable.

**Done when:** injected rate-limit, invalid-tool, truncated-output and context failures do not silently kill a recoverable task; irrecoverable failures terminate with an actionable explanation.

## Phase 2 — Task-aware model routing

Use OMH's existing work categories (e.g. `ultrabrain`, `deep`, `visual-engineering`, `quick`) as the task-level router. Configure compatible named OmniRoute combos or exposed model IDs as model targets, rather than blindly routing each request through one pool. The following are proposed logical targets, not guaranteed built-in aliases or automatically recognized OMH category names.

| Alias | Role | Candidate preference |
| --- | --- | --- |
| `smart` | Complex planning and reasoning | Strong, stable tool-capable model, e.g. Sonnet when authorized and available |
| `coding` | Implementation, debugging, code review | Strong coding-capable Claude or Qwen model |
| `fast` | Basic queries and classification | Fast lightweight Qwen or equivalent |
| `research` | Source synthesis and long-context work | Reliable long-context model |
| `vision` | Image and screenshot analysis | Actual multimodal models |
| `background` | Summaries, titles and maintenance | Lightweight low-cost models |
| `review` | Independent verification | Strong model, preferably independent of the primary route |

- [ ] Register the existing OmniRoute gateway in Hermes and confirm OMH recognizes the provider and its actual exposed model IDs. Use documented custom gateway/provider and model mappings if discovery is insufficient; do not bypass the router.
- [ ] Inspect OMH category chains with `omh model` or `omh model-chains show`; map each category to tested OmniRoute model targets, retaining OMH's category and reasoning decisions.
- [ ] Verify an actual parent and child request both reach OmniRoute and use the intended alias/endpoint; check tool calls and model capability metadata. Do not assume direct model names from OMH's catalog match router aliases.
- [ ] Configure capability-aware primary and backup candidates for each combo. Assign fast provider failover to OmniRoute, compatible model-chain fallback to OMH/Hermes, and one shared task-level attempt budget.
- [ ] Route Hermes auxiliary jobs (compression, titles, vision, etc.) independently where supported.
- [ ] Preserve a consistent model within long tool-use sessions when possible.
- [ ] Ensure fallback models accept the current tool schema and context; do not route image inputs to text-only models.
- [ ] Respect provider terms, account limits and quota restrictions; exclude unauthorized or unavailable providers.
- [ ] Consider a modest local Ollama fallback if hardware can support it.
- [ ] Track reliability and time-to-completion per route, not just token speed.

**Done when:** routine jobs use resources efficiently; complex jobs select capable models; quota exhaustion produces controlled failover without corrupting conversation state.

## Phase 3 — Tools and integrations

First enable and validate existing Hermes tools. Add external software only when a real capability is missing.

| Capability | Candidate |
| --- | --- |
| Web search | [SearXNG](https://github.com/searxng/searxng) or supported search provider |
| Web extraction | [Firecrawl](https://github.com/mendableai/firecrawl) or supported extractor |
| Browser interaction | Hermes native local Chromium; [Playwright](https://github.com/microsoft/playwright) for testing if needed |
| Sandboxed execution | [Docker](https://www.docker.com/) and restricted workspaces |
| Office processing | [LibreOffice](https://www.libreoffice.org/), python-docx, openpyxl, python-pptx |
| Document ingestion | [MarkItDown](https://github.com/microsoft/markitdown), PDF parsers and OCR when needed |
| Data analysis | Python, pandas, matplotlib |
| Image generation | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) if hardware permits |
| Audio/video processing | [FFmpeg](https://ffmpeg.org/) |
| Local model fallback | [Ollama](https://github.com/ollama/ollama) |
| Workflow automation | Hermes scheduling or [n8n](https://github.com/n8n-io/n8n) when needed |

- [ ] Verify terminal, file read/write/patch, search, code execution and browser tools.
- [ ] Set up web search plus URL extraction; measure source retrieval quality.
- [ ] Enable document creation, rendering, previewing and validation.
- [ ] Add relevant MCP/API integrations (GitHub, Google Drive, Calendar, Gmail, databases) with least-privilege permissions.
- [ ] Keep specialized toolsets scoped to tasks; avoid flooding smaller models with irrelevant tools.
- [ ] Isolate shell execution and browser sessions; explicitly authorize sensitive or destructive changes.

**Done when:** the assistant completes a research task, coding task, document task and permitted real-world integration task without manual copy/paste.

## Phase 4 — Reusable skill library (Agent Master Skills + OMH)

Use [Agent Master Skills](https://github.com/LeoYeAI/agent-master-skills) as the primary community catalog, alongside OMH's existing specialist and workflow skills. Its README documents the Agent Skills folder format and a Hermes skills path. This does not mean all included skills run without adaptation: some require OpenClaw-specific tools, external CLIs, network access, paid APIs, hardware, or other permissions.

### Proposed starter skill inventory

These candidate directories were identified upstream. They are review/install candidates, not an approved or already installed list.

| Capability | Candidate skill directories | Integration note |
| --- | --- | --- |
| Research | `deep-research-pro`, `academic-deep-research` | Prefer OMH research + Hermes search; adapt missing harness tools; test sources |
| Search/browser | `searxng`, `playwright` | Prefer Hermes built-ins for ordinary browsing/search; add specialist testing/extraction only where useful |
| Documents | `word-docx`, `markdown-converter` | Test Word generation and rendering; install dependencies separately |
| Spreadsheets | `excel-xlsx` | Test spreadsheet output, formulas and interoperability |
| Slides | `html-slide-creator` | Evaluate PPTX export and editable output; add an original PPTX workflow if needed |
| PDF | `pdf-extract`, `markdown-converter` | Verify text extraction and OCR; develop an original creation/editing workflow if needed |
| Data | `data-analysis`, `data-analyst` | Check calculations, visualizations and output formats |
| GitHub | `github` | Prefer approved connector/API; otherwise authenticated `gh` with appropriate scopes |
| Google services | `gog`, `google-calendar` | Only after approved OAuth, scopes and side-effect policy |
| Evaluation | `agentic-eval`, `verification-before-completion` | Supplement, not override, OMH evidence gates |
| Skill governance | `skill-vetter`, `skill-scanner` | Review their own scripts before use; use independent checks and human review too |

### Skill licensing gate (important)

The collection root is labeled MIT, but the individual `docx`, `xlsx`, `pptx`, and `pdf` folders declare proprietary licensing and include separate restrictive `LICENSE.txt` files. **Do not copy, install, redistribute or adapt those four folders from this collection.** Use independently licensed alternatives or original workflows built with open-source libraries. Check the origin and license of every other candidate and bundled script before use; an umbrella license does not override third-party terms.

### Skill integration and selection

- Keep OMH as the authoritative workflow router; do not import replacement router, agent-autonomy, memory or recovery skills by default.
- Maintain a separate, pinned manifest of candidate and approved skills: upstream URL, revision, directory, license/provenance, required tools, external access, trigger, priority and validation status.
- Stage selected skill folders (including their legitimate supporting files) in a review directory. Inspect prompts, scripts, dependencies, URLs, and permissions without executing them.
- Only after approval, install the compatible subset using the installed Hermes version's supported skill discovery/install path. The catalog documents `$HERMES_HOME/skills/` (default `~/.hermes/skills/`); verify the actual profile path and avoid overwriting OMH-managed names.
- Resolve duplicate triggers: prefer native Hermes tools for generic actions, OMH for orchestration/verification, and the community skill only for its specialized capability.
- Do not run unrelated scripts, enable auto-updaters, inherit credentials, or install the full collection by default. Use a sandbox to test each approved skill and version updates.
- Design original adapters for missing Hermes tool names rather than inventing tools or allowing embedded harness-specific instructions to take over routing.

Organize skills by capability. Load only relevant skills on demand, review third-party skill contents and scripts before enabling them, and test workflows rather than accumulating instructions.

| Category | Skills to build or curate |
| --- | --- |
| Development | Frontend/backend development, debugging, testing, code review, architecture |
| Office | Word documents, Excel workbooks, PowerPoint slides, PDF creation |
| Research | Deep research, source verification, comparisons, report writing |
| Data | CSV cleaning, analysis, charts, reproducible calculations |
| Creative | UI design, image generation, video editing, game development |
| Administration | Docker, networking, Linux/Windows, service maintenance |
| Agent operations | Planning, tool discovery, recovery, verification, memory and resume |

- [ ] Create a concise skill format: trigger, inputs, workflow, tools, verification, failure handling and examples.
- [ ] Start with the highest-frequency tasks and add skills from measured failures.
- [ ] Pin or review external skill revisions, respect licenses, and test in isolation.
- [ ] Keep the skill index small; store detailed references and scripts alongside individual skills.

Example presentation workflow: gather requirements → research → outline → create editable slides → render → inspect layouts → repair → verify file opens → deliver.

## Phase 5 — Context, memory and persistent task state

Use Hermes's native `USER.md`, `MEMORY.md`, `SOUL.md`, project `AGENTS.md`, session search, context compression and checkpoints where supported. Use OMH's existing reviewed project memory, scoped recall, persistent goals and run journals as the primary extensions. Keep those stores authoritative and avoid duplicating or editing Hermes internal memory from OMH.

| Store | Purpose |
| --- | --- |
| User memory | Stable preferences and relevant user context |
| Project memory | Architecture, conventions, decisions and file locations |
| Procedural memory | Tested reusable skills and workflows |
| Episodic memory | Relevant earlier conversations and outcomes |
| Active task state | Goal, plan, steps, results, retry history and remaining work |

- [ ] Keep global instructions concise and project-specific instructions local.
- [ ] Configure auxiliary summarization and memory maintenance.
- [ ] Test OMH's existing persistent goal and run journal state first; add a small external checkpoint store only if a reproducible task-state gap remains.
- [ ] Save task IDs, step status, artifact paths, validated results, retry counters and side-effect receipts; never record secrets.
- [ ] Implement resume, cancel, inspect, and cleanup operations.
- [ ] Recover interrupted work from the latest verified checkpoint.
- [ ] Retrieve only relevant memory; support user-controlled correction and deletion.

**Done when:** a partially completed multi-step task can resume after a controlled restart without repeating confirmed work.

## Phase 6 — Specialist agents and delegation

Keep one main orchestrator using OMH's existing Agents and DAG modes. Delegate only when task complexity, independence or required specialization justifies the additional model calls. These proposed responsibility lanes can be mapped to shipped categories and skills; create custom roles only for remaining domain gaps.

| Agent | Responsibilities |
| --- | --- |
| Orchestrator | Understand request, plan, select tools and consolidate results |
| Researcher | Find and verify sources |
| Developer | Implement and test software |
| Designer | Create and inspect interfaces and visual artifacts |
| Document specialist | Generate and validate office files |
| Reviewer | Independently inspect results against requirements |
| Troubleshooter | Diagnose errors and propose recovery |

- [ ] Configure OMH's native agent delegation, role/category routing, and worker/verification ownership; use the underlying Hermes delegation rather than creating another agent manager.
- [ ] Provide bounded goals, relevant context, tool scopes and expected output schemas.
- [ ] Limit concurrent subtasks and total token usage to fit free-tier quotas.
- [ ] Prevent uncontrolled recursion and conflicting concurrent edits.
- [ ] Require the orchestrator to validate, reconcile and integrate child results.
- [ ] Do not delegate simple tasks that one capable model can complete efficiently.

## Phase 7 — Verification and delivery

Build task-specific acceptance checks on top of OMH's existing evidence gates rather than relying on a model's claim of success. Preserve OMH's distinction between planned, reported and independently verified results.

- [ ] Code: run relevant tests, type checks, builds, and check diffs.
- [ ] Web apps: open and test actual interactions; inspect desktop/mobile layouts.
- [ ] Documents: open final files, verify requested content and inspect rendered pages.
- [ ] Spreadsheets: validate formulas, totals, units and expected ranges.
- [ ] Presentations: render every slide and fix overlaps/clipping before delivery.
- [ ] Research: verify factual claims, citations, source quality and uncertainty.
- [ ] External actions: verify actual service state and do not claim success without evidence.
- [ ] Output: provide exact file paths or artifact links, summarize changes, and disclose blockers or assumptions.
- [ ] Route difficult reviews to an independent specialist model only when useful.

**Done when:** generated deliverables pass their acceptance checks and incomplete outcomes are clearly reported instead of being presented as successful.

## Phase 8 — Behavior, observability and interface

- [ ] Prefer completing actionable requests over giving instructions alone.
- [ ] Plan multi-step work, ask only necessary questions and provide concise progress updates.
- [ ] Discover existing tools and skills before declaring incapability.
- [ ] Maintain user approval boundaries; treat external content as untrusted data.
- [ ] Log task IDs, actual model routes, elapsed time, tool failures, retries, outcomes and token consumption.
- [ ] Redact secrets and sensitive data; provide local log retention controls.
- [ ] Use OMH TUI, omher desktop, task views and telemetry first; add a custom dashboard only if a specific unsupported need remains.
- [ ] Schedule useful recurring maintenance via existing Hermes automation facilities.

## Benchmark: 20 everyday tasks

Run these in the baseline Hermes + OmniRoute setup, then OMH + OmniRoute, then OMH + OmniRoute + approved Agent Master Skills, and finally with any gap-filling extensions. Compare with a reference assistant on equivalent inputs, with a clean task state when feasible. Separate the gains from orchestration, new skills and custom code; record the exact model routes. Use synthetic or approved data, especially for integration tests. Do not measure success solely by whether the model says it completed the task.

| # | Task | Acceptance condition |
| --- | --- | --- |
| 1 | Answer a complex technical question | Accurate, usable answer |
| 2 | Research a current topic | Reliable, traceable sources |
| 3 | Compare three software tools | Grounded differences and tradeoffs |
| 4 | Debug a failing application | Reproduced failure and passing test |
| 5 | Implement a small feature | Correct diff and passing tests |
| 6 | Build a responsive web page | Working interactions and layout |
| 7 | Analyze a supplied screenshot | Correct identification and grounded findings |
| 8 | Generate a Word report | Opens, contains requirements, readable |
| 9 | Create an Excel workbook | Opens and formulas calculate correctly |
| 10 | Produce a slide deck | Opens and rendered slides have no unintended overlaps |
| 11 | Extract information from a PDF | Accurate structured output |
| 12 | Analyze a CSV and generate charts | Correct statistics and labeled charts |
| 13 | Organize a test directory | Correct files, no unintended deletions |
| 14 | Use an authorized GitHub integration | Verified expected repository change |
| 15 | Schedule a harmless reminder | Verified schedule and cancellation |
| 16 | Recover from a simulated invalid tool call | Corrected tool or documented alternative |
| 17 | Recover from a simulated rate limit | Controlled failover or explicit exhausted quota |
| 18 | Recover from simulated truncated output | Valid response and preserved task state |
| 19 | Resume a task after restart | Verified steps are not duplicated |
| 20 | Complete a multi-stage research-to-document task | Final artifact verified against original brief |

Track:

- Completion rate: independently validated successful tasks / attempted tasks.
- Intervention rate: tasks requiring an avoidable user correction / attempted tasks.
- Recovery rate: recovered injected failures / recoverable injected failures.
- Median and P95 completion times.
- Tool-error counts, retry counts, model switches and quota consumption.
- Output quality against a task-specific checklist and privacy/safety compliance.
- Duplicate or unintended side effects, with a target of zero.

Suggested initial targets (not current measurements or guarantees): at least 16/20 tasks complete, all safely recoverable injected failures either recover or end with a clear next step, and zero unintended side effects. Iterate toward the reference assistant's measured completion rate without sacrificing safety or breaching provider terms.

## Implementation order

| Priority | Workstream | Approach |
| --- | --- | --- |
| P0 | Base installation, inventory, reliability | Configure OMH with Hermes + OmniRoute; reproduce errors and extend only missing recovery paths |
| P0 | Tools and execution | Enable, test, scope |
| P0 | Verification | Add deterministic checks to skills and tools |
| P1 | Model routes and auxiliary models | Configure and benchmark |
| P1 | High-value reusable skills | Audit and pin Agent Master Skills candidates; use OMH skills and build only true gaps |
| P1 | Task state and memory | Use OMH persistent goals, reviewed memory and run journals first |
| P2 | Specialist delegation | Configure bounded OMH task-based roles |
| P2 | Observability and dashboard | Reuse OMH TUI/desktop and telemetry; add only missing features |

### First milestone: reliable personal workstation

The first milestone is achieved when Hermes can run a multi-step coding or research-to-document task, recover from at least one simulated provider/tool failure, resume from persisted progress if interrupted, validate the final artifact, and report what it accomplished.

### Non-goals and constraints

- No guarantee of matching the strongest proprietary models on difficult reasoning or multimodal tasks.
- Free-tier access is capacity-limited and may change; use only authorized endpoints within provider terms.
- Local Hermes execution does not mean remote-model requests stay on the local machine. Use local models for sensitive inputs where appropriate.
- No unnecessary always-on agents, unbounded retries, indiscriminate plugin installs, or automatic destructive actions.
- Avoid duplicating capabilities already provided by Hermes or OmniRoute.

## Recommended repository organization

The following is a proposed layout for original configuration and integration work. No upstream source code or skills are vendored at the roadmap stage.

```text
README.md
docs/
  setup.md
  gap-analysis.md
  recovery.md
config/
  hermes.example.yaml
  omh-model-mapping.example.json
  skills-manifest.example.yaml
skills/
  # Original or explicitly licensed and reviewed integration skills only
extensions/
  # Small, validated missing-behavior extensions only
tests/
  recovery/
  artifacts/
benchmarks/
  tasks/
  results/
THIRD_PARTY_NOTICES.md
```

### Proposed setup sequence

1. Back up the working Hermes + OmniRoute installation and record its baseline.
2. Install the compatible OMH release from its official instructions and run `omh doctor`.
3. Validate a normal Hermes turn, one OMH specialist task, one `/dag` run, and a bounded `/persistent start` goal using the existing gateway.
4. Map OMH categories to the real OmniRoute model IDs/combos and test provider failure and response parsing with synthetic inputs.
5. Audit and selectively install the starter skills from Agent Master Skills, pinning versions and avoiding duplication.
6. Add only independently licensed original skills/adapters, domain validators, and recovery extensions required by the benchmark.
7. Test the combined system against the 20-task suite and maintain a prioritized gap backlog.

## References

- [Oh My Hermes repository](https://github.com/rlaope/oh-my-hermes)
- [OMH installation and setup](https://github.com/rlaope/oh-my-hermes/blob/main/docs/INSTALLATION.md)
- [OMH workflows](https://github.com/rlaope/oh-my-hermes/blob/main/docs/WORKFLOWS.md)
- [OMH memory](https://github.com/rlaope/oh-my-hermes/blob/main/docs/MEMORY.md)
- [OMH fanout and resume](https://github.com/rlaope/oh-my-hermes/blob/main/docs/FANOUT.md)
- [OMH local model middleware](https://github.com/rlaope/oh-my-hermes/blob/main/docs/LOCAL-MODELS.md)
- [Agent Master Skills repository and index](https://github.com/LeoYeAI/agent-master-skills)
- [Agent Master Skills root license](https://github.com/LeoYeAI/agent-master-skills/blob/main/LICENSE)
- [Example of separate restrictive skill license](https://github.com/LeoYeAI/agent-master-skills/blob/main/skills/docx/LICENSE.txt)

- [Hermes Agent repository](https://github.com/NousResearch/hermes-agent)
- [Hermes documentation](https://hermesagent.com/docs)
- [Hermes fallback providers](https://hermesagent.com/docs/user-guide/features/fallback-providers)
- [Hermes model configuration](https://hermesagent.com/docs/user-guide/configuring-models)
- [Hermes delegation](https://hermesagent.com/docs/user-guide/features/delegation)
- [Hermes browser automation](https://hermesagent.com/docs/user-guide/features/browser)
- [Hermes web search](https://hermesagent.com/docs/user-guide/features/web-search)
- [OmniRoute repository](https://github.com/ahmadkl/OmniRoute)
- [OmniRoute user guide](https://github.com/ahmadkl/OmniRoute/blob/main/docs/guides/USER_GUIDE.md)
- [OmniRoute free tiers guide](https://github.com/ahmadkl/OmniRoute/blob/main/docs/getting-started/FREE-TIERS-GUIDE.md)

Re-check documentation against installed versions prior to setup or development.
