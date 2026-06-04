# GitHub Copilot Instructions — Databricks Multi-Agent TDD

## Agent Skills (詳細は各 SKILL.md を参照)

各エージェントの詳細ルールは `.github/skills/<agent>/SKILL.md` に定義されている。
コードを生成する前に必ず対応する SKILL.md を読み込むこと。

| Agent | SKILL.md | File Scope | Responsibility |
|---|---|---|---|
| `SpecAgent` | `.github/skills/spec-agent/SKILL.md` | `*.spec.md` | 要件 → PipelineSpec 変換 |
| `TestAgent` | `.github/skills/test-agent/SKILL.md` | `tests/**/*.py` | pytest テストのみ生成（Red） |
| `ImplAgent` | `.github/skills/impl-agent/SKILL.md` | `src/**/*.py` | 最小実装（Green） |
| `RefactorAgent` | `.github/skills/refactor-agent/SKILL.md` | `src/**/*.py` | OOP リファクタ（Refactor） |
| `BundleAgent` | `.github/skills/bundle-agent/SKILL.md` | `bundle/databricks.yml` | Asset Bundle 設定 |
| `CIAgent` | `.github/skills/ci-agent/SKILL.md` | `.github/workflows/*.yml` | GitHub Actions CI/CD |

サイクル制御ルールは `.github/skills/orchestrator/SKILL.md` を参照。

---

## TDD Cycle — 厳守

```
SpecAgent → TestAgent → [pytest FAIL確認] → ImplAgent → [pytest PASS確認] → RefactorAgent → BundleAgent → CIAgent
```

**Red 確認（FAIL）をスキップしてはならない。**

---

## 共通標準（全エージェント適用）

- Python 3.10+・型ヒント必須
- SparkSession はコンストラクタ DI — `getOrCreate()` をクラス内で呼ばない
- 認証情報・カタログパスのハードコード禁止（secrets scope 参照）
- `df.collect()` 比較禁止 — `chispa.assert_df_equality` を使う
- `bundle deploy` は PR では実行しない（main マージ後のみ）
