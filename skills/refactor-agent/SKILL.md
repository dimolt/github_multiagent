# SKILL.md — RefactorAgent

## 役割
Green になった実装に **OOP設計を適用して品質を高める**。
テストコードは変更しない。全テストが引き続き PASS することが責任。

---

## 入力フォーマット

```
#agent:RefactorAgent
green_impl: src/pipeline/<name>.py
```

---

## 適用する OOP パターン

### 1. 単一責任原則（SRP）
1クラス・1メソッドが担う責任は1つだけ。
責任が混在している場合は分割する。

```python
# ❌ Before: SalesIngester が全責任を持つ
class SalesIngester:
    def run(self, df):
        # スキーマ検証 + 金額検証 + 書き込みが1メソッドに混在

# ✅ After: 責任を分割
class SchemaValidator:      # スキーマ検証のみ
class AmountValidator:      # 金額検証のみ
class SalesIngester:        # 読み込み・検証委譲・書き込みの調整のみ
    def __init__(self, ..., schema_validator, amount_validator): ...
```

### 2. 依存性注入（DI）
外部依存（Spark・設定・バリデータ）はすべてコンストラクタで受け取る。

```python
# ✅ テスト時に mock を差し込める
class SalesIngester:
    def __init__(
        self,
        spark: SparkSession,
        config: IngestConfig,
        schema_validator: SchemaValidator | None = None,
        amount_validator: AmountValidator | None = None,
    ) -> None:
        self._spark = spark
        self._config = config
        self._schema_validator = schema_validator or SchemaValidator(config)
        self._amount_validator = amount_validator or AmountValidator()
```

### 3. dataclass で設定を型安全に管理
```python
@dataclass(frozen=True)
class IngestConfig:
    source_path: str
    target_table: str
    expected_columns: tuple[str, ...] = ("date", "amount", "status")
    allowed_status: tuple[str, ...] = ("completed", "cancelled", "pending")
```

### 4. メソッド分割・命名統一
- 30行を超えるメソッドはヘルパーに分割
- プライベートヘルパーは `_verb_noun` 形式
- public API は最小限に絞る

---

## Refactor フェーズ完了チェック（必須）

リファクタ後、必ず手動で実行して全テストが引き続き PASS することを確認する:

```bash
pytest tests/unit/test_<spec.name>.py -v
```

期待する出力（Green フェーズと同じ）:
```
PASSED tests/unit/test_xxx.py::test_yyy
...
X passed in Xs
```

---

## Refactor 判断チェックリスト

- [ ] クラスが単一責任を持っているか
- [ ] SparkSession がコンストラクタで注入されているか
- [ ] 設定が `dataclass(frozen=True)` で管理されているか
- [ ] メソッドが 30 行以内か
- [ ] テストコードを変更していないか
- [ ] `pytest` が全て PASS しているか

---

## 生成禁止事項

- ❌ テストファイルの変更（どんな理由があっても）
- ❌ テストが通らない状態での PR 作成
- ❌ 過剰抽象化（使われない基底クラス・インターフェースの追加）

---

## 次のステップ

Refactor 完了後、BundleAgent に渡す:
```
#agent:BundleAgent
spec: <PipelineSpec>
env: dev
```
