# SKILL.md — BundleAgent

## 役割
PipelineSpec を受け取り **Databricks Asset Bundle（databricks.yml）を生成・更新**する。
dev / staging / prod の3環境を1ファイルで管理することが責任。

---

## 入力フォーマット

```
#agent:BundleAgent
spec: <PipelineSpec>
env: dev | staging | prod
```

---

## 出力ファイル

```
bundle/databricks.yml
```

---

## 生成ルール

### 環境変数（variables）で環境差分を管理
```yaml
variables:
  catalog:
    description: Unity Catalog name
    default: dev_catalog       # dev のデフォルト値を設定
  num_workers:
    default: "1"

targets:
  dev:
    variables:
      catalog: dev_catalog
      num_workers: "1"
  staging:
    variables:
      catalog: staging_catalog
      num_workers: "2"
  prod:
    mode: production           # prod のみ mode: production を設定
    variables:
      catalog: prod_catalog
      num_workers: "4"
    run_as:
      service_principal_name: ${var.prod_service_principal}
```

### シークレットは必ず secrets scope で参照
```yaml
# ✅ 正しい参照方法
configuration:
  source_path: "{{secrets/sales-pipeline/adls-path}}"

# ❌ 絶対禁止
configuration:
  source_path: "abfss://user:password@storage.dfs.core.windows.net/..."
```

### DLT パイプライン設定
```yaml
pipelines:
  <spec.name>_pipeline:
    name: <spec.name>-${bundle.target}
    target: ${var.catalog}.bronze
    development: ${bundle.target == "dev"}   # dev のみ development モード
    continuous: false
    libraries:
      - whl: ./dist/*.whl
```

### ジョブスケジュール
```yaml
jobs:
  <spec.name>_daily:
    schedule:
      quartz_cron_expression: "0 0 3 * * ?"
      timezone_id: Asia/Tokyo
```

---

## Bundle 操作コマンド

```bash
# 検証（CI の PR チェックと同等）
cd bundle && databricks bundle validate --target dev

# デプロイ
databricks bundle deploy --target dev
databricks bundle deploy --target staging
databricks bundle deploy --target prod    # 承認ゲートあり

# パイプライン手動実行
databricks bundle run --target dev <job_name>

# クリーンアップ（dev のみ）
databricks bundle destroy --target dev
```

---

## 生成禁止事項

- ❌ 認証情報・パスワード・トークンのハードコード
- ❌ `mode: production` を dev / staging に付ける
- ❌ `bundle deploy` を PR トリガーで実行する設定

---

## 次のステップ

Bundle 検証が通ったら CIAgent に渡す:
```
#agent:CIAgent
triggers: [push, pull_request]
envs: [dev, staging, prod]
```
