# Project context — QA Automation Starter Kit

Summary of the planning conversation (December 2026). Detailed design docs:
- Design document: https://claude.ai/artifact/LJ8j4Q2r6bfyshTkK3xR4h
- Tech stack: https://claude.ai/artifact/5KwF3Y2mo7pKwJLmJ7L3T7
- Folder structure: https://claude.ai/artifact/T8zWN8PXcrqm1U5L5kMGNN
(Export each as Markdown from the doc's Export menu into this `docs/` folder so Claude Code can read them.)

## Business goal
- Freelance QA automation consulting (Bangalore, 14+ years experience, strong in automation and framework building).
- The kit makes delivery 3–5x faster and is the demo for sales (LinkedIn video, demo project on a public sample app).
- Client receives a normal Python project (pytest + Playwright) that runs without AI. The kit itself stays private.
- Budget: one Claude Pro subscription. Kit defaults to "Pro plan mode": Sonnet for main work, Haiku for small jobs, no Opus, batches of 5–10 stories, pause and resume at usage limits.

## Core flow
Setup wizard once, then home screen with five actions: Add new tests, Run tests, Log a defect, Update tests (later), Remove tests (later).

Add new tests pipeline (10 steps, 2 approvals):
1. Requirements (Jira, Excel, text; OpenAPI/Postman for API) — requirement analyst agent
2. Ambiguity check — asks numbered questions
3. Requirements workflow document — client-facing summary, flows, rules, answers
4. Client signs off (Word/PDF in v1)
5. Scenarios + smoke/regression tags; manual cases optional (Excel, TestRail import, Gherkin)
6. You review
7. Manual run via Playwright MCP (optional)
8. Automation (UI + API, Python, framework style, shown as diff)
9. Run (plain pytest); healer only on request, locators only
10. Report + export + git commit

## AI agents (Claude Code subagents, Markdown files)
Core: requirement analyst, test case writer, automation engineer, triage analyst.
Supporting: manual runner (Playwright MCP), healer, reporter.

## Running (no AI)
- Choose suite (smoke / regression / all / by story / failed), browsers (Chrome, Firefox, WebKit, Edge), environment, cycle.
- Cycles group runs; "re-run failed" works for any cycle; latest result counts, history kept.
- Failures get rule-based labels; "Triage with AI" only on click.
- Each failure has a Log defect button: duplicate check in Jira, editable preview, nothing sent until Create.

## Reports, dashboard, logs
- pytest-html report per run; kit report page with failures list.
- Dashboard: totals, pass rate trend, flaky, slow, stories without tests.
- Logs: run, agent, approval, integration, app — JSON, timestamped, 30-day retention.

## Settings
- Profile (`~/.qa-kit/profile.json`), project (`project.json`, in git), secrets (`.env`, never in git).
- Ask each question once; ask only when a feature is first used.
- Make sure ANTHROPIC_API_KEY is NOT set, so Claude Code uses the Pro subscription (`/status` to check).

## Version 1 scope (about 4 weeks)
- Week 1: `playwright-uiapi-core` plugin + sample project (demo on practicesoftwaretesting.com: UI + API + admin/customer roles, report, results, logs)
- Week 2: agents and slash commands in Claude Code
- Week 3: UI (FastAPI) and connectors (Jira, Excel)
- Week 4: dashboard, CI pipeline file, demo
Later: Update/Remove, direct push to Xray/TestRail/Azure DevOps, Word source, BDD, notifications, private effort estimates, mobile.

## Current status
- Mac, Python 3.13.5, VS Code with Claude Code extension, logged in with Claude Pro.
- Demo app: https://practicesoftwaretesting.com (UI) and https://api.practicesoftwaretesting.com (API, bearer token expires after 5 min).
- Done in playwright-uiapi-core: plugin skeleton, results/summary files, JSON logs, login_as, BaseApi/api_as, health check.
