# QA Automation Starter Kit: Design Document

Dec 8, 2026 · @Shruti

## Overview

The QA Automation Starter Kit is a reusable Playwright project with AI agents and a small local UI. It takes a client's requirements to reviewed test cases, automated UI and API tests, runs, reports and a dashboard in days instead of weeks.

**Who uses it:** a freelance QA automation consultant (14+ years, framework-building background) delivering work for several clients. The client receives a normal Python project (pytest, Playwright for Python) that runs without any AI.

**Goals**

- Start from wherever the client is: Jira stories, Excel or Word documents, existing manual cases, an API spec, or just a live app.
- Make every repeat action one click: add tests, run, log a defect, update, remove.
- Produce client-ready outputs: test cases, bug reports, reports, a dashboard, CI pipeline.
- Stay simple to use and to maintain. Agents are plain-English Markdown files.

**Design principles**

1. AI does the judgment work (reading requirements, writing cases and code, fixing locators, summaries). Plain code does the predictable work (setup, running, reporting).
2. A person approves before anything is automated, pushed to a tool or logged as a bug.
3. The healer only fixes locators. It never changes assertions.
4. Ask each question once, save the answer, and ask only when a feature is first used.
5. Every change is a git commit, so it can be undone.
6. Secrets are never sent to the AI.

## AI agents

Four core agents do the judgment work; each hands its output to a person before anything leaves the kit.

| Agent | Job | Output | Person checks |
| --- | --- | --- | --- |
| Requirement analyst | Reads Jira, Excel or text, understands each requirement, finds gaps and asks questions | Standard requirements, clarification log, requirements workflow document | Answers questions; client signs off the document |
| Test case writer | Writes scenarios with smoke/regression tags and optional manual cases | Scenarios, Excel/CSV, import files | Approves, edits, retags |
| Automation engineer | Writes UI and API tests in the framework's style, reusing locators from the manual run | pytest test files in Python, with smoke/regression markers | Reviews the code diff |
| Triage analyst | Studies each failure (error, screenshot, trace, logs) and suggests a category with its reason | Suggested category, draft bug | Confirms; chooses Add as bug |

Supporting agents: the manual runner (follows cases via Playwright MCP), the healer (fixes locators only) and the reporter (writes the plain-English summary).

## Version 1 scope

Version 1 is everything needed to deliver a real client project, built in about 3–4 weeks. Everything else waits until a client asks for it.

| Area | Version 1 | Later |
| --- | --- | --- |
| Requirement sources | Jira, Excel, plain text; OpenAPI/Swagger or a Postman collection for API tests | Word, existing TestRail/Xray cases, explore-the-app mode |
| Test design | Ambiguity check, requirements workflow document with client sign-off, scenarios with smoke/regression tags, optional manual cases, review | BDD / Gherkin output |
| Execution | Optional AI manual run via Playwright MCP, UI + API automation, healer | Mobile (Appium), real Safari via cloud grid |
| Actions | Add new tests, Run tests | Update tests, Remove tests, change detection |
| Running | Smoke / Regression / All, browsers, environments, cycles, re-run failed from any cycle | Parallel cloud runs |
| Bugs | Triage analyst, "Add as bug" and manual "Log a defect" to Jira, both with duplicate check | Other bug trackers |
| Results | HTML report, AI summary, basic dashboard, Excel/CSV export | Hosted live dashboard for clients |
| Test management | Excel/CSV import files | Direct push to Xray, TestRail, Azure DevOps, then Zephyr |
| Delivery | Login handling, test data, environments and secrets, CI pipeline file, code review diff, several projects, environment health check, install check, agent quality check, kit updates, timestamped logs with 30-day retention, model per agent, AI usage estimate and monthly budget | Slack/Teams notifications, flaky quarantine, AI cost panel, traceability matrix, private effort estimates |
| Add-on services | — | Accessibility, visual regression, basic performance checks |

## User flows

&#91;embedded content: user flow · setup once, then five actions\]

The first visit runs the setup wizard; every later visit opens the home screen, which shows each project's status, such as "Acme checkout · 142 tests · last run: 138 passed, 4 failed".

- **Add new tests:** new stories or features, through the full pipeline below. Existing tests are checked first to avoid duplicates.
- **Run tests:** choose suite, browsers, environment and cycle; no AI by default.
- **Log a defect:** describe a bug found outside a test; the triage analyst drafts it, checks for duplicates and shows a preview before anything goes to Jira.
- **Update tests (later):** pick a story or test, see the impact (scenarios, files, linked cases), preview the change, approve, re-run only affected tests.
- **Remove tests (later):** shows what will go; linked cases are archived in the test management tool unless permanent delete is chosen.

## Add new tests pipeline

&#91;embedded content: add new tests pipeline · 10 steps, 2 approvals\]

Ten steps take a requirement to a reported, tagged test; the client signs off the requirements and the user approves the test cases.

1. **Requirements.** The requirement analyst reads Jira, Excel or text, understands each requirement and writes it in one standard format: ID, title, description, acceptance criteria, business rules.
2. **Ambiguity check.** Lists missing acceptance criteria, unclear rules, conflicts and missing negative cases as numbered questions; answers are saved with the requirement and kept as a clarification log for the client.
3. **Requirements workflow document.** The requirement analyst writes a client-facing document of the understood requirements, with flows, rules and answered questions (see Requirements workflow document).
4. **Client signs off.** The client reviews, comments and approves the document before any test case is written.
5. **Scenarios + tags.** Short scenarios (ID, title, steps, expected result, priority, linked requirement) tagged `@smoke` / `@regression`. Manual test case documents (Excel, TestRail import, Gherkin) are optional exports of the same scenarios.
6. **You review.** Approve, edit, delete or retag before anything is automated.
7. **Manual run (optional).** An agent follows each case in Chrome via Playwright MCP, saving a screenshot and log per step. Each failure goes to the triage analyst (see Failure triage and bug logging). It also records real locators for the next step.
8. **Automation.** UI and API tests in Python, in the framework's style (page objects, fixtures, test data), tagged and traced to case IDs, shown as a diff before saving.
9. **Run + heal.** pytest runs the new tests with Playwright; the healer runs only when the user asks and may fix locators only, never assertions.
10. **Report + export.** HTML report, AI summary, Excel/CSV of cases, results saved for the dashboard, and a git commit.

## Requirements workflow document

The client approves one plain-language document of the understood requirements before test cases are written, so misunderstandings are fixed in minutes instead of reworked in tests later.

**Contents, per feature or story**

| Part | What it holds |
| --- | --- |
| Summary | What the feature does and for whom, in two or three lines |
| User flow | A diagram of the main path, alternate paths and error paths |
| Business rules | Validations, limits, roles and permissions, calculations |
| Acceptance criteria | Numbered, testable statements linked to the story ID |
| Clarifications | Each ambiguity question with the client's answer |
| Assumptions | What the kit assumed where no answer was given, marked for confirmation |
| Out of scope | What will not be tested in this round |
| Open questions | Anything still unanswered, which blocks test cases for that story |

**Review and sign-off**

- Version 1 exports it as Word or PDF; the client returns comments and approval in the file or by email. A shared online document comes later.
- The client comments, the analyst updates, and the client approves. Approval is recorded with name and date per story.
- Stories can be approved one by one, so signed-off stories move to test cases while others wait.
- An optional setting lets the consultant approve on the client's behalf when the client does not review documents.

**After sign-off**

- The document is versioned (v1.0, v1.1). Test cases are written only from the approved version.
- A requirement change after sign-off is a change request: the kit shows which scenarios, tests and linked cases it affects before anything is updated. This also supports billing for scope changes.

## Running tests

Running uses no AI: runs, re-runs, reports, the dashboard and rule-based failure labels are plain code, so they are fast, free and repeatable. AI triage, the AI summary and the healer run only when the user clicks for them after a run. The Run screen pre-fills the last used choices, and "Use these as default" makes it one click.

**What the Run screen asks**

1. Suite: Smoke, Regression or All. Also by story, by tag, or only failures.
2. Browsers: Chrome, Firefox, Safari (WebKit), optionally Edge. Defaults come from project settings.
3. Environment: dev, staging or UAT.
4. Cycle: a new cycle or an existing one.
5. Optional: run the healer on failures. Its locator fixes are shown as a diff and saved only after approval.

**Tags.** Every scenario gets the `smoke` and/or `regression` pytest marker when written; smoke is a subset of regression. Markers are suggested by priority, editable in review, and carried into Excel, the test management tool and the code: `@pytest.mark.smoke`. Running smoke is `pytest -m smoke`.

**Browsers.** The same test runs on every browser; the choice is pytest-playwright's `--browser chromium|firefox|webkit` option, with `--browser-channel chrome` or `msedge` for branded browsers. Default: smoke on all selected browsers, regression on Chrome only. Safari in Playwright is the WebKit engine, not the Safari app; real Safari on Mac or iPhone needs a cloud grid later. The AI manual run uses Chrome only.

**Cycles.** A cycle is a named group of runs, such as "Sprint 12 regression" or "Release 2.3 UAT". It maps to a test run in TestRail, a test execution in Xray and a cycle in Zephyr.

**Re-run failed from any cycle.** Run history lists every cycle and run. From any cycle, Re-run failed offers:

- failed only, or failed plus flaky
- exclude tests whose linked bug is still open
- only tests whose bug is now marked fixed
- the environment to use

Re-run results join the same cycle. A test's final status in the cycle is its latest result, with the history kept ("failed in run 1, passed in run 2 after JIRA-512 was fixed").

## Failure triage and bug logging

Every failure first gets a rule-based label with no AI (known open bug, environment down, timeout, locator not found). When the user clicks Triage with AI, the triage analyst studies the remaining failures (error, screenshot, trace, logs, recent changes) and suggests one of four choices with its reason. The user confirms, and bugs are never created automatically.

| Choice | Meaning | What happens |
| --- | --- | --- |
| Add as bug | Real application issue | Duplicate check, then an editable bug preview |
| Test issue | Test is wrong or outdated | Sent to the fix / update step |
| Flaky / retry | Unstable result | Run again, or move to quarantine |
| Ignore for now | Known issue or environment problem | Nothing logged |

**Duplicate check.** Add as bug first searches for an open bug linked to that test, using project memory and a Jira search by test ID and label.

- Open bug found: link this failure to it and add a comment, such as "Still failing in run 23, staging".
- No match: show a preview with title, steps, expected vs actual, environment, browser, screenshot, trace link and the linked story. The user edits, then clicks Create.

**Several failures, one cause.** Select several failed tests and create one bug linked to all of them.

**Bug status is remembered.**

- Bug open: later failures show "Known bug: JIRA-512" and do not ask again.
- Bug closed and test passing: marked fixed.
- Bug closed but test still failing: suggest reopening instead of a new bug.

**Labels and fallback.** Every bug gets the label `qa-kit` and the test ID. Without Jira access, the preview can be copied as text or exported.

**Log a defect manually.** A Log a defect button on the home screen and in every report covers bugs found outside a test run, such as exploratory testing or client feedback. The user describes the problem and adds screenshots or files; the triage analyst drafts the title, steps, expected vs actual and severity. The same duplicate search and editable preview apply, and nothing is sent until the user clicks Create.

## Reports and dashboard

The report explains one run for debugging; the dashboard shows all runs for progress and quality.

**Report (per run)**

- pytest-html report: pass/fail, errors, screenshots, videos and links to Playwright traces
- Results per browser, such as "Checkout fails only on Firefox"
- AI summary in plain English for the client, written only when the user clicks Summarise
- A failures list on the kit's report page: each failed test shows its rule-based label (and the triage analyst's suggestion with its reason, if Triage with AI was used), a link to its pytest-html report and Playwright trace, and a **Log defect** button. The button opens the duplicate check and the editable bug preview; nothing is sent until Create. A test already linked to an open bug shows that bug's ID instead, with Add comment.

**Dashboard (all runs), version 1**

- Summary: total tests, pass rate, flaky tests, stories covered
- Filters: Smoke / Regression / All, environment, browser, cycle
- Trend: pass rate across recent runs
- Needs attention: flaky tests, repeated failures, slow tests, stories with no tests
- Click any run to open its report

**Later:** manual vs automated counts, AI manual run results, failures by feature, environment comparison.

**How it works.** After each run, a pytest hook in the runtime plugin saves a results file to `runs/`. The dashboard reads those files; no database or server is needed in version 1. Detailed reports follow the 30-day retention, while each run's small summary is kept for trends. One button exports the dashboard as a single HTML file or PDF for the weekly client email.

## Settings and saved answers

Every answer is saved once, at one of three levels, and the user is asked again only when a new feature is first used.

| Level | File | Holds | In git |
| --- | --- | --- | --- |
| Profile (all projects) | `~/.qa-kit/profile.json` | Name, model per agent, default browsers, report style, log retention, list of project folders | No |
| Project | `project.json` | URLs and environments, app type, requirement source, manual cases and format, test management tool, browsers, tags, cycles, run defaults | Yes |
| Secrets | `.env` per project | Passwords, API tokens, Jira and TestRail keys | Never |

**Ask-once rules**

- Setup asks only the basics: project name, app URL, app type, requirement source.
- Other questions are asked when the feature is first used. Browsers and CI are asked on the first Automate; the test management tool on the first push.
- Each setting is Set, Not now or Not asked yet. Not now is never asked at login; it shows on the home screen as a quiet "Not set up yet" checklist.
- Run choices are pre-filled from the last run.
- A Settings page shows every saved answer by section, each with Edit. Changing one never reruns the wizard.

```json
{
  "project": "Acme checkout",
  "appType": "web+api",
  "environments": { "staging": "https://staging.acme.com" },
  "requirements": { "source": "jira", "projectKey": "ACME" },
  "manualCases": { "enabled": true, "format": "excel" },
  "automation": { "status": "not_now" },
  "browsers": null,
  "testManagement": { "status": "not_asked" },
  "runDefaults": { "suite": "smoke", "env": "staging" }
}
```

## Test management integration

Version 1 exports import files that any tool accepts. Direct push comes next, for the tools most companies use.

| Order | Tool | Typical users |
| --- | --- | --- |
| 1 | Jira + Xray | Companies already on Jira |
| 2 | TestRail | Product companies, agencies |
| 3 | Azure DevOps Test Plans | Microsoft-stack and large enterprises |
| 4 | Jira + Zephyr (Scale / Squad) | Companies already on Jira |
| Later | qTest, PractiTest, Qase | When a client asks |

**Rules for every adapter**

- Push test cases after approval, into the right folder or suite, linked to the Jira story.
- Push results after each run into the same test run or cycle. Reuse existing Playwright reporters and result-import APIs where they exist.
- No duplicates: `tcm-map.json` maps each scenario to its tool ID (S-012 = C1534), so re-runs update instead of create.
- Always ask first: "Push 42 new cases and update 6 in TestRail?"
- Removed tests are marked obsolete or archived, not hard-deleted.
- Without API access, export the tool's own CSV/Excel import format.
- Tokens live in `.env` only.

## Delivery essentials

These seven items keep real client projects from getting stuck; all are in version 1.

1. **Login handling.** Log in once per role and reuse the session with Playwright's `storageState`. Separate test users per role (admin, customer). The README asks the client to turn off OTP and captcha on the test environment.
2. **Test data.** A `test-data/` setup per environment, AI-suggested valid, invalid and boundary data, and cleanup after runs so tests stay independent.
3. **Environments and secrets.** Dev, staging and UAT URLs and credentials in `.env`. Secrets are never sent to the AI.
4. **Bug logging.** Triage and "Add as bug" with duplicate check (see Failure triage and bug logging).
5. **CI/CD pipeline file.** Generated for GitHub Actions, GitLab, Jenkins or Azure Pipelines, with a nightly schedule.
6. **Code review.** A diff of generated automation code before saving, plus linting and coding-style rules from `CLAUDE.md`.
7. **Several projects.** Each client project is its own folder and git repo created from the kit, with its own settings, data and history. The home screen lists the project folders saved in the profile.

## Reliability and upkeep

Four checks keep the kit trustworthy across runs, agent changes and client projects; all are in version 1.

1. **Environment health check.** Before every run, about 30 seconds of checks: app reachable, test login works, key APIs respond. If one fails, the run stops with a clear message such as "Staging is down", so no false failures or bugs are created.
2. **Agent quality check.** A fixed demo app with known requirements and expected test cases. After any change to an agent's instructions, the agents run against it and the results are compared with the expected set. Every scenario must cite the exact requirement line it came from, so nothing is invented.
3. **Install check.** `qa-kit doctor` checks Python, the project's virtual environment, Node (needed by Claude Code and Playwright MCP), Playwright browsers, the Claude Code login, `.env` values and the Jira connection, and says what to fix.
4. **Kit updates.** Both packages are versioned. Installing a newer playwright-uiapi-core wheel updates the framework, and `qa-kit update` refreshes agent files, commands and the UI in a client project without touching that client's tests, data or settings.

**Run control**

- Long AI steps save progress after each story or test. If the Claude usage limit is reached or the app is closed, the step pauses and resumes from the last saved point instead of restarting.

## Logging and retention

Every action writes timestamped logs, and logs and reports older than 30 days are deleted automatically.

| Log | What it records |
| --- | --- |
| Run log | Each test's start, end, result, browser, environment, retries and duration |
| Agent log | Which agent ran, its input files, questions asked, outputs written, duration and AI usage |
| Approval log | Who approved what and when: requirement sign-off, scenarios, code diffs, healer fixes, bugs created, pushes |
| Integration log | Every Jira and test management call and its result |
| App log | UI and server events, errors, health checks and install checks |

**Format**

- One line per event, as JSON: timestamp, level (debug, info, warn, error), project, run or cycle ID, component, message.
- Timestamps in ISO 8601 with the time zone, such as `2026-12-08T17:05:12+05:30`.
- One folder per day, such as `logs/2026-12-08/run.log`.
- Passwords, tokens and other secrets are masked before anything is written.
- A Logs page in the UI filters by date, level, run, cycle and agent.

**Retention**

- Logs, HTML reports, traces, videos and screenshots are kept for 30 days at most. Settings can lower this, not raise it.
- An automatic cleanup runs when the app starts and once a day.
- Before that, Export run saves one run's report and logs as a zip outside the kit.
- Each run keeps a small summary (counts and pass rate, a few KB) so the dashboard trend can span more than 30 days.
- Not deleted: requirements documents and their sign-offs, scenarios, tests and project memory, which live in git. Bugs in Jira keep their own attachments.

## Cost efficiency

The kit spends AI only on judgment work, on the cheapest model that does each job well, and only on what is new or changed.

**Model per agent** (default; changeable per project in Settings)

| Agent | Default model | Moves up when |
| --- | --- | --- |
| Requirement analyst | Sonnet | Very long or conflicting requirements |
| Test case writer | Sonnet | — |
| Automation engineer | Sonnet | A test still fails after 2 fix attempts: one retry on Opus |
| Manual runner | Sonnet | — |
| Triage analyst | Haiku | Evidence is unclear: second look on Sonnet |
| Healer | Haiku | Locator still not found: one retry on Sonnet |
| Reporter (summary) | Haiku | — |

**Plain code before AI**

- Runs, reports, dashboard, exports, duplicate searches and health checks use no AI.
- Triage applies rules first: a test linked to an open bug, a failed health check or a known timeout pattern is labelled without AI. Only the rest goes to the triage analyst.

**Do the work once**

- Agents work only on new or changed stories, found through project memory; unchanged scenarios and tests are never regenerated.
- The automation engineer reuses locators recorded by the manual run instead of exploring the app again.

**Send less**

- Each agent gets only what its task needs: one story, its scenarios and the related page objects, not the whole project.
- Triage gets the error, the failing step and a trace summary, not the full trace.
- The manual run reads Playwright MCP's accessibility snapshot of each page and takes screenshots only at checks and failures.
- Agent instructions and `CLAUDE.md` stay stable between calls so prompt caching makes repeated context cheap.

**Limits and visibility**

- Fix loops stop after 2 attempts and hand the test to the user.
- The manual run defaults to new cases and smoke cases, not the full suite.
- Before a large action, the UI shows its expected AI usage, such as "20 stories, about 1.5M tokens", based on past runs.
- Each project has a monthly AI budget; the home screen warns at 80% and asks before going over 100%.

**Pro plan mode (default)**

The kit is designed to run on a single Claude Pro subscription. In this mode:

- No Opus: Sonnet for main work, Haiku for triage, healer and summaries; Opus retries are off.
- Stories are processed in batches of 5–10, with requirements and cases in one session and automation in the next.
- When the plan's usage limit is reached, the step pauses and resumes from the last saved point after the limit resets.
- The AI manual run is off by default; when turned on, it covers new and smoke cases only.
- Running tests, reports, the dashboard and re-runs use no AI.

A larger plan is considered only when a paid client project needs faster AI work, and its cost goes into that client's price.

## Folder structure and tech stack

Claude Code is the orchestrator: the UI and the slash commands both run the same agent files, so no custom orchestration code is needed.

**Stack:** Python 3.12, pytest with pytest-playwright, pytest-rerunfailures and pytest-xdist, pytest-html reports, FastAPI for the UI, Typer for the `qa-kit` command, Claude Code subagents and headless mode, Playwright MCP. Node.js is installed only because Claude Code and Playwright MCP need it. Full details are in the Tech Stack document.

**Packaging: three pieces**

| Piece | Type | Holds | Goes to the client |
| --- | --- | --- | --- |
| `playwright-uiapi-core` | Wheel, registered as a pytest plugin | Fixtures for browsers, login sessions, config and `.env`, test data, base page and API client, health check, results files, JSON logs | Yes, as a dependency |
| `qa-kit` | Wheel with the `qa-kit` command | UI, setup wizard, dashboard, logs and cleanup, doctor, requirement readers, exporters, connectors, agent templates, Claude Code launcher | Never |
| Client project | Created by `qa-kit init <name>` | `pyproject.toml`, `pytest.ini`, tests, page objects, data, `project.json`, `.env` | It is the client's project |

Both wheels stay private: built with `python -m build`, kept in a private GitHub repository, and installed from the file or the private repository. The full folder layout of all three is in the Folder Structure document; the client project looks like this:

```
acme-checkout/                one client project, its own git repo
├── pyproject.toml            depends on playwright-uiapi-core
├── pytest.ini                smoke and regression markers
├── conftest.py  project.json  .env
├── CLAUDE.md  .claude/  .mcp.json   kit files, removed on handover
├── requirements/  scenarios/
├── pages/  api/  tests/ui/  tests/api/
├── test_data/
├── runs/                     summaries kept, reports 30 days
├── logs/                     30 days, not in git
├── memory/                   traceability, tcm-map, bug links
└── exports/
```

**README sections:** prerequisites, install, configure AI and `.env`, connect Jira, start the UI, the home screen actions, logs and retention, folder structure, review steps, adding a source or agent, CI setup, troubleshooting.

## Security and privacy

Clients ask about this in the first call, so the answers are built in.

- Secrets live only in `.env`: never committed, never shown in the UI, never sent to the AI.
- Tests run against test environments only, with test users and test data.
- Writing to a client's systems (Jira bugs, test management pushes) always needs approval first.
- Every change to tests is a git commit with a clear message, with an Undo last change button. Undo covers project files only; bugs and test management pushes already sent are not undone automatically.
- AI is used inside the kit only; the delivered project runs as plain Playwright.
- Later: an AI cost and privacy panel (usage per action, model choice, masking of personal data in logs).

## Roadmap

&#91;embedded content: roadmap · version 1, two phases, add-ons\]

Version 1 takes about four weeks; nothing after it starts until version 1 has been used on a first client project, and later items are built in the order clients ask for them. Bands are not to scale.

## Business and delivery

The kit makes the consultant 3–5× faster and provides the demo; clients pay for the expertise and the delivery.

- **Client handover.** An "Export for client" button produces a clean Python project (tests, page objects, playwright-uiapi-core, Playwright, pytest), a client README and a run guide, without qa-kit, the UI or the AI agent files.
- **Ownership.** Contracts state that the client owns their tests and the consultant owns the toolkit.
- **Demo project.** A ready project on a public sample app, for sales calls and a 3–5 minute LinkedIn demo video.
- **Time-saved metrics.** Track effort per project, such as "142 tests in 9 days", for proposals.
- **Sellable add-ons.** Manual test case documents, AI-assisted manual testing, accessibility, visual regression and performance checks, each priced separately.

**Private effort estimates (later).** Optional and off by default. The requirement analyst counts scenarios from the signed-off requirements document and sorts them into complexity bands (simple UI, medium UI, complex UI, API); a fixed formula adds setup work and a buffer and gives a low / expected / high range in hours. Band hours start from the consultant's own figures and are recalibrated from actual hours after each project. Estimates are stored only in `~/.qa-kit/estimates/`, never in the client repo, documents, dashboard or handover export. The same method prices change requests.

## Sources

- [Playwright Test Agents documentation](https://playwright.dev/docs/test-agents)
