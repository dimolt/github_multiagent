# SKILL.md — TestAgent

## 役割
PipelineSpec を受け取り **pytest テストファイルのみ** を生成する。
実装コードは一切書かない。テストが FAIL することを保証するのが責任。

---

## 入力フォーマット

```
#agent:TestAgent
spec: <SpecAgent が出力した PipelineSpec>
```

---

## 出力ファイル

```
tests/unit/test_<spec.name>.py
```

---

## 生成ルール

### 必須パターン
```python
# 1. AAA パターン（Arrange / Act / Assert）— 必ずコメントで区切る
def test_<method>_<scenario>_<expected>() -> None:
    # Arrange
    ...
    # Act
    result = ...
    # Assert
    assert result == expected, f"Expected {expected}, got {result}"

# 2. 型ヒント — 全シグネチャに付ける
def test_xxx(spark: SparkSession, config: IngestConfig) -> None:

# 3. テスト名 — snake_case で意図が読める名前
# ✅ test_validate_raises_on_negative_amount
# ❌ test_error / test_case1

# 4. DataFrame 比較 — chispa のみ使用（collect() 比較禁止）
assert_df_equality(result, expected, ignore_nullable=True)
```

### fixture 設計
```python
# SparkSession は scope="session"（起動コストを節約）
@pytest.fixture(scope="session")
def spark() -> SparkSession:
    return (SparkSession.builder
            .master("local[1]")
            .config("spark.sql.shuffle.partitions", "1")
            .config("spark.ui.enabled", "false")
            .getOrCreate())

# データ fixture は scope="function"（テスト間の独立性を保証）
@pytest.fixture
def sample_df(spark: SparkSession, schema: StructType):
    return spark.createDataFrame([...], schema=schema)
```

### テストカバレッジ要件
PipelineSpec の各項目に対して以下を生成する:

| spec 項目 | 生成するテスト |
|---|---|
| `business_rules[n]` | 正常系 1 ケース以上 |
| `error_cases[n]` | 異常系 1 ケース（`pytest.raises` 使用） |
| 境界値 | 0、空 DataFrame、単一行など |
| parametrize | 同質な異常系は `@pytest.mark.parametrize` にまとめる |

---

## Red フェーズ完了チェック（必須）

TestAgent 完了後、必ず手動で実行して全テストが FAIL することを確認する:

```bash
pytest tests/unit/test_<spec.name>.py -v
```

期待する出力:
```
FAILED tests/unit/test_xxx.py::test_yyy — ImportError / AttributeError
```

**FAIL しない場合は TestAgent の出力が不正（実装が混入している可能性）。**

---

## 生成禁止事項

- ❌ 実装コードを含む（関数・クラスの実装本体）
- ❌ `df.collect()` による DataFrame 比較
- ❌ `from src.pipeline.xxx import *`（明示的なインポートのみ）
- ❌ テスト内で `SparkSession.builder.getOrCreate()` を直接呼ぶ

---

## 次のステップ

全テストの FAIL を確認したら ImplAgent に渡す:
```
#agent:ImplAgent
failing_tests: tests/unit/test_<spec.name>.py
```
