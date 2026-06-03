# SKILL.md — Databricks Multi-Agent TDD

> Copilot マルチエージェント × TDD × Asset Bundle × GitHub Actions の
> Single Source of Truth。迷ったらここを参照。

---

## 1. エージェント一覧と起動コメント

```python
# #agent:SpecAgent   "要件を日本語で書く"
# #agent:TestAgent   spec=<SpecAgent出力>
# #agent:ImplAgent   failing_tests=tests/unit/test_xxx.py
# #agent:RefactorAgent  green_impl=src/pipeline/xxx.py
# #agent:BundleAgent spec=<spec> env=dev
# #agent:CIAgent     triggers=[push,pull_request]
```

Copilot Chat で使う場合:
```
@workspace /agent SpecAgent
要件: 売上CSVをADLSからBronze Deltaテーブルに取り込む。スキーマを検証し、
マイナス金額はエラーとする。Unity Catalog に書き込む。
```

---

## 2. TDDサイクル チェックリスト

### Red フェーズ
```bash
pytest tests/ -v     # ← 全テストが FAIL であることを確認
```
- [ ] `test_*.py` ファイルが存在する
- [ ] 全テストが `ImportError` または `AttributeError` で FAIL
- [ ] 実装ファイルが存在しない

### Green フェーズ
```bash
pytest tests/ -v     # ← 全テストが PASS
```
- [ ] `src/pipeline/*.py` が存在する
- [ ] テストが要求していない機能がない

### Refactor フェーズ
```bash
pytest tests/ -v     # ← 引き続き全テストが PASS
```
- [ ] クラスが単一責任 (SRP)
- [ ] SparkSession がコンストラクタで注入されている (DI)
- [ ] 設定が `dataclass` で管理されている
- [ ] テストコードは変更していない

---

## 3. Asset Bundle 操作

```bash
# セットアップ
databricks configure

# 検証 (PRでCIが自動実行)
cd bundle && databricks bundle validate --target dev

# 手動デプロイ
databricks bundle deploy --target dev
databricks bundle deploy --target staging

# パイプライン実行確認
databricks bundle run --target dev sales_daily_pipeline

# クリーンアップ
databricks bundle destroy --target dev
```

---

## 4. GitHub Secrets 設定（リポジトリに登録が必要）

| Secret名 | 説明 |
|---|---|
| `DATABRICKS_DEV_HOST` | dev workspace URL |
| `DATABRICKS_DEV_TOKEN` | dev PAT or SP token |
| `DATABRICKS_STAGING_HOST` | staging workspace URL |
| `DATABRICKS_STAGING_TOKEN` | staging PAT or SP token |
| `DATABRICKS_PROD_HOST` | prod workspace URL |
| `DATABRICKS_PROD_TOKEN` | prod PAT or SP token |

**prod は GitHub Environments の "Required reviewers" で承認ゲートを設定すること。**

---

## 5. ローカル開発 クイックスタート

```bash
# 環境構築
python -m venv .venv
source .venv/bin/activate
pip install pyspark chispa pytest pytest-cov

# テスト実行
pytest tests/ -v --tb=short

# カバレッジ確認
pytest tests/ --cov=src --cov-report=term-missing
```

---

## 6. CI/CD フロー早見表

```
PR作成
  │
  ├─ pytest (local Spark) ──── FAIL → ブロック
  │
  └─ bundle validate dev ───── FAIL → ブロック

main マージ
  │
  ├─ pytest ✅
  │
  ├─ deploy dev ✅
  │
  ├─ deploy staging ✅
  │
  └─ [承認待ち] deploy prod ✅
```

---

## 7. トラブルシューティング

| 症状 | 原因 | 対処 |
|---|---|---|
| `bundle validate` が失敗 | `databricks.yml` の変数未定義 | `--var` オプションで上書き確認 |
| prod deploy が自動実行される | Environment設定漏れ | GitHub → Settings → Environments → prod → Required reviewers を設定 |
| SparkSession が遅い | `scope="function"` | `conftest.py` で `scope="session"` に変更 |
| Copilot が実装を先に書く | `instructions.md` が読まれていない | VS Code を再起動 / `.github/copilot/` のパスを確認 |
| `chispa` スキーマ不一致 | nullable 差異 | `ignore_nullable=True` を追加 |
