# Claude Desktop / Claude Code: step-by-step build prompts

Use Claude Desktop **Code** tab (if available in your version) or Claude Code CLI. Open the
repository root as the working folder. Use Plan mode first, then review every proposed edit.

## Prompt 0 — project contract
"Read README.md and the entire repository. Do not change files yet. Propose a phased build plan
for a senior-level Databricks Lakehouse POC: Bronze/Silver/Gold, quality quarantine, SCD2,
orchestration, tests, GitHub CI, documentation. Separate local runnable features from cloud-only
steps. Identify risks and ask before adding dependencies or credentials."

## Prompt 1 — create / customize CLAUDE.md
"Create a root CLAUDE.md with project conventions: Python 3.10+, type hints, small functions,
pytest, ruff, no secrets, synthetic data only, deterministic tests, and never claim a cloud run
unless I provide evidence. Include commands to test and the data contract."

## Prompt 2 — inspect sample data
"Profile data/raw/*.csv. Summarize schemas, row counts, duplicate keys, invalid dates,
orphan foreign keys, nulls and business-rule violations. Do not modify raw CSVs. Create
docs/data-quality-baseline.md with observed results."

## Prompt 3 — Bronze implementation
"Implement a Databricks PySpark Bronze notebook/script to ingest the CSVs into Delta tables.
Add ingestion timestamp, source filename, schema handling and idempotent load strategy.
Keep raw source columns. Explain volume/catalog paths I must configure manually."

## Prompt 4 — Silver + quarantine
"Build Silver transformations with explicit schemas, type casting, deduplication, date/quantity/
price checks and referential integrity. Send every rejected row to a quarantine Delta table with
reason codes. Add unit tests and reconcile raw = accepted + rejected + duplicate counts."

## Prompt 5 — Gold dimensional model
"Design and implement a Gold star schema: fact_sales, dim_customer, dim_product, and a date
dimension. Explain grain, surrogate keys, SCD Type 2 customer strategy, incremental MERGE,
and query examples. Add a Mermaid ER diagram."

## Prompt 6 — independent subagent reviews
"Use the architecture-reviewer and data-quality-reviewer subagents in parallel. Ask each to
review without editing. Aggregate their findings, prioritize P0/P1/P2, then propose fixes.
Do not accept a finding without checking it against code."

## Prompt 7 — tests and CI
"Add tests for valid/invalid records, duplicates, null keys, orphan dimensions, SCD2 boundaries,
incremental reruns and reconciliation. Ensure GitHub Actions runs ruff and pytest. Run locally
and report actual pass/fail output."

## Prompt 8 — portfolio packaging
"Create a recruiter-friendly README, architecture diagram, data dictionary, setup/runbook,
trade-offs, limitations, screenshots checklist and 5-minute demo script. Include a resume bullet
clearly labeled as a self-directed POC using synthetic data."

## Prompt 9 — final security / readiness gate
"Review git diff and repository for credentials, tokens, personal data, unlicensed data,
unsafe commands, missing tests, misleading production claims and cloud-cost risks. Do not push
or deploy. Produce a final checklist and wait for my approval."

## Where to use skills, agents, MCP and hooks
- **Skill:** use `.claude/skills/lakehouse-quality/SKILL.md` for repeatable quality-review work.
  Create skills for repeated tasks, not one-off prompts. Invoke `/lakehouse-quality` if listed.
- **Subagents:** use `/agents` in Claude Code to inspect/create agents. Use architecture and
  quality reviewers in parallel for read-only independent reviews; main agent integrates fixes.
- **MCP server/client:** MCP is a protocol. Claude is the MCP client; a GitHub or Databricks MCP
  server exposes tools. Add trusted connectors via Desktop Settings/Connectors or project
  `.mcp.json`. Start with GitHub read-only; add Databricks only after validating provider,
  permissions and server documentation. Never paste PATs into prompts or commit config secrets.
- **Hooks:** later add a pre-commit hook to run ruff/pytest; keep hooks simple and review them.
- **Agent vs subagent:** an agent is a configured specialist prompt/tool policy; a subagent is a
  delegated task instance. Do not grant write/deploy privileges to review agents.
