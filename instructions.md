# GitHub Copilot Instructions — Databricks Multi-Agent TDD

## Agent Roles (Multi-Agent Architecture)

This project uses GitHub Copilot's multi-agent mode.
Each agent has a single responsibility. Never mix roles.

| Agent | File Scope | Responsibility |
|---|---|---|
| `SpecAgent` | `*.spec.md` | Translate requirements → testable specs |
| `TestAgent` | `tests/**/*.py` | Write pytest tests ONLY (TDD Red phase) |
| `ImplAgent` | `src/**/*.py` | Minimum implementation to pass tests (Green) |
| `RefactorAgent` | `src/**/*.py` | OOP refactor — SRP, DI, dataclass (Refactor) |
| `BundleAgent` | `bundle/databricks.yml` | Databricks Asset Bundle config |
| `CIAgent` | `.github/workflows/*.yml` | GitHub Actions CI/CD pipeline |

---

## TDD Cycle — Strict Order

```
SpecAgent → TestAgent → [pytest FAIL] → ImplAgent → [pytest PASS] → RefactorAgent → [pytest PASS]
```

**NEVER skip the Red phase check.**
Tests MUST fail before ImplAgent is invoked.

---

## Python Standards

- Python 3.10+, type hints on ALL signatures
- OOP: classes with single responsibility, DI via constructor
- `dataclass` for all config / value objects
- Method naming: `verb_noun` (e.g. `ingest_raw`, `validate_schema`)
- Max 30 lines per method; extract helpers otherwise

## pytest Standards

- AAA pattern (Arrange / Act / Assert) with blank line separators
- One logical assert per test
- Test name: `test_<method>_<scenario>_<expected_outcome>`
- `scope="session"` for SparkSession, `scope="function"` for data fixtures
- DataFrame comparison: `chispa.assert_df_equality(ignore_nullable=True)`
- Mock Unity Catalog reads with `monkeypatch`

## Databricks / Spark Standards

- SparkSession injected via constructor — NEVER `getOrCreate()` in classes
- Asset Bundle (`databricks.yml`) for all deployment config
- DLT pipelines defined in `src/pipeline/`
- Secrets via `{{secrets/scope/key}}` — NEVER hardcoded

## CI/CD Standards

- All pytest runs on `ubuntu-latest` with `local[1]` Spark
- Databricks CLI `bundle validate` on every PR
- `bundle deploy` only on merge to `main`
- Environment matrix: `dev` / `staging` / `prod`

---

## Anti-patterns (Never generate)

- ❌ Implementation before tests
- ❌ `SparkSession.builder.getOrCreate()` inside production classes
- ❌ Hardcoded credentials or catalog paths
- ❌ `df.collect()` for DataFrame equality — use chispa
- ❌ Mixing agent responsibilities in one file
- ❌ `bundle deploy` triggered on PR (only on main merge)
