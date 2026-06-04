# SKILL.md — Orchestrator

## 役割
全エージェントを **TDDサイクル順** に制御するルーター。
個々のエージェントSKILL.mdを読み込み、正しい順序で呼び出す。

---

## エージェント実行順序（変更禁止）

```
SpecAgent → TestAgent → [Red確認] → ImplAgent → [Green確認] → RefactorAgent → BundleAgent → CIAgent
```

各ステップは前のステップが完了してから開始する。
**TestAgent の後は必ず `pytest` を手動実行して FAIL を確認すること。**

---

## PipelineSpec（エージェント間の共有データ構造）

SpecAgent が生成し、後続エージェントが参照する。

```
PipelineSpec:
  name          : str          # スネークケース (例: sales_ingest)
  description   : str          # 要件の自然言語説明
  inputs        : list[str]    # Unity Catalog 入力テーブルパス
  outputs       : list[str]    # Unity Catalog 出力テーブルパス
  business_rules: list[str]    # テスト可能な業務ルール
  error_cases   : list[str]    # 例外・バリデーションエラー条件
```

---

## AgentTask（ステート受け渡し）

```
AgentTask:
  role      : AgentRole        # 現在のエージェント種別
  spec      : PipelineSpec     # 変更不可・全エージェントで共有
  artifacts : dict[str, Path]  # 生成ファイルのパスを蓄積
    "test_file"   → tests/unit/test_<name>.py
    "impl_file"   → src/pipeline/<name>.py
    "bundle_file" → bundle/databricks.yml
    "ci_file"     → .github/workflows/ci.yml
```

---

## Copilot Chat での呼び出し方

### フルサイクル実行
```
@workspace #orchestrator run_full_cycle
spec.name: sales_ingest
spec.description: "売上CSVをADLSから取り込みBronze Deltaに書き込む"
spec.inputs: ["abfss://raw@storage.dfs.core.windows.net/sales/"]
spec.outputs: ["catalog.bronze.sales"]
```

### 特定ステップから再開
```
@workspace #orchestrator run_from ImplAgent
artifacts.test_file: tests/unit/test_sales_ingest.py
```

---

## フェーズ間のゲート（スキップ禁止）

| ゲート | 確認方法 | 合格条件 |
|---|---|---|
| Red ゲート | `pytest tests/ -v` | 全テストが FAIL |
| Green ゲート | `pytest tests/ -v` | 全テストが PASS |
| Refactor ゲート | `pytest tests/ -v` | 引き続き全テストが PASS |
| Bundle ゲート | `databricks bundle validate` | エラーなし |
| CI ゲート | PR → Actions | test + validate が PASS |

---

## 参照先 SKILL.md

| エージェント | SKILL.md パス |
|---|---|
| SpecAgent | `.github/skills/spec-agent/SKILL.md` |
| TestAgent | `.github/skills/test-agent/SKILL.md` |
| ImplAgent | `.github/skills/impl-agent/SKILL.md` |
| RefactorAgent | `.github/skills/refactor-agent/SKILL.md` |
| BundleAgent | `.github/skills/bundle-agent/SKILL.md` |
| CIAgent | `.github/skills/ci-agent/SKILL.md` |
