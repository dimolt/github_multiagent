# SKILL.md — SpecAgent

## 役割
自然言語の要件を **PipelineSpec** に変換する。
コードは生成しない。TestAgent が消費できる構造化データを出力することだけが責任。

---

## 入力フォーマット

```
#agent:SpecAgent
要件: <自然言語で要件を記述>
```

例:
```
#agent:SpecAgent
要件: 売上CSVをADLSから読み込み、スキーマを検証し、
      マイナス金額はエラーとして弾いた上で
      Unity Catalog の Bronze Delta テーブルに書き込む
```

---

## 出力フォーマット（PipelineSpec）

SpecAgent は以下のYAML形式で PipelineSpec を出力する:

```yaml
name: sales_ingest                          # スネークケース・動詞不要
description: "売上CSVをADLSから取り込みBronze Deltaに書き込む"

inputs:
  - "abfss://raw@<storage>.dfs.core.windows.net/sales/"

outputs:
  - "catalog.bronze.sales"

business_rules:
  - "status が completed / cancelled / pending 以外の値は拒否する"
  - "date カラムは YYYY-MM-DD 形式であること"
  - "出力テーブルには _ingested_at タイムスタンプを付与する"

error_cases:
  - "amount が負の値 → ValueError: negative amount"
  - "必須カラムが欠損 → ValueError: Missing columns: {columns}"
  - "不正な status 値 → ValueError: Unknown status values: {values}"
```

---

## 生成ルール

- `business_rules` は **テスト可能な文**で書く（曖昧表現禁止）
  - ❌ 「適切なデータのみ処理する」
  - ✅ 「amount < 0 の行は ValueError を raise する」
- `error_cases` は例外クラスとメッセージパターンまで明記する
- `inputs` / `outputs` は Unity Catalog フルパス形式（catalog.schema.table）

---

## 次のステップ

SpecAgent の出力を TestAgent に渡す:
```
#agent:TestAgent
spec: <上記の PipelineSpec を貼り付け>
```
