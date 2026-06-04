# SKILL.md — CIAgent

## 役割
**GitHub Actions ワークフロー（.github/workflows/ci.yml）を生成・更新**する。
PR では検証のみ、main マージ後に段階的デプロイを行う設定にすることが責任。

---

## 入力フォーマット

```
#agent:CIAgent
triggers: [push, pull_request]
envs: [dev, staging, prod]
```

---

## 出力ファイル

```
.github/workflows/ci.yml
```

---

## ジョブ構成（変更禁止）

```
PR 作成時:
  job1: test        → pytest (local Spark)
  job2: validate    → bundle validate --target dev

main マージ時:
  job1: test        → pytest
  job3: deploy-dev  → bundle deploy --target dev     (自動)
  job4: deploy-staging → bundle deploy --target staging (自動)
  job5: deploy-prod → bundle deploy --target prod    (承認必須)
```

**`bundle deploy` は PR 時に実行してはならない。**

---

## 生成ルール

### pytest ジョブ
```yaml
test:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-python@v5
      with:
        python-version: "3.10"
        cache: pip
    - run: pip install pyspark chispa pytest pytest-cov
    - run: |
        pytest tests/ \
          --cov=src \
          --cov-report=xml \
          --tb=short -v
      env:
        PYSPARK_PYTHON: python
```

### bundle validate ジョブ（PR のみ）
```yaml
bundle-validate:
  needs: test
  if: github.event_name == 'pull_request'
  steps:
    - run: databricks bundle validate --target dev
      env:
        DATABRICKS_HOST: ${{ secrets.DATABRICKS_DEV_HOST }}
        DATABRICKS_TOKEN: ${{ secrets.DATABRICKS_DEV_TOKEN }}
```

### deploy ジョブ（main マージのみ）
```yaml
deploy-dev:
  needs: test
  if: github.event_name == 'push' && github.ref == 'refs/heads/main'
  environment: dev
```

### prod 承認ゲート
```yaml
deploy-prod:
  needs: deploy-staging
  environment: prod    # GitHub Settings → Environments → prod → Required reviewers を設定
```

---

## GitHub Secrets 設定（リポジトリに必要）

| Secret 名 | 説明 |
|---|---|
| `DATABRICKS_DEV_HOST` | dev workspace URL |
| `DATABRICKS_DEV_TOKEN` | dev PAT or SP token |
| `DATABRICKS_STAGING_HOST` | staging workspace URL |
| `DATABRICKS_STAGING_TOKEN` | staging PAT or SP token |
| `DATABRICKS_PROD_HOST` | prod workspace URL |
| `DATABRICKS_PROD_TOKEN` | prod PAT or SP token |

---

## GitHub Environments 設定手順

1. リポジトリ → Settings → Environments
2. `prod` environment を作成
3. **Required reviewers** に承認者を設定
4. `staging` / `dev` は承認不要でOK

---

## 生成禁止事項

- ❌ PR トリガーで `bundle deploy` を実行する
- ❌ Secrets をワークフローファイルにハードコードする
- ❌ prod を `if: always()` で実行する（staging 成功後のみ）
- ❌ `needs` を省略して並列デプロイを許可する
