# SKILL.md — ImplAgent

## 役割
失敗しているテストを受け取り、**テストを通すだけの最小実装**を生成する。
余分な機能・最適化・ロギングは一切追加しない。
Green になることだけが責任。

---

## 入力フォーマット

```
#agent:ImplAgent
failing_tests: tests/unit/test_<name>.py
```

---

## 出力ファイル

```
src/pipeline/<spec.name>.py
```

---

## 生成ルール

### 最小実装の原則
```python
# ✅ テストが要求しているものだけ実装する
# ✅ テストが通れば終了 — それ以上は書かない

# ❌ ロギング（テストが要求していない）
# ❌ リトライ処理（テストが要求していない）
# ❌ キャッシュ（テストが要求していない）
# ❌ パフォーマンス最適化（テストが要求していない）
```

### SparkSession は必ず DI（依存性注入）
```python
# ✅ コンストラクタで受け取る
class SalesIngester:
    def __init__(self, spark: SparkSession, config: IngestConfig) -> None:
        self._spark = spark

# ❌ クラス内で生成する（テスト不可能になる）
class SalesIngester:
    def __init__(self) -> None:
        self.spark = SparkSession.builder.getOrCreate()  # 禁止
```

### 型ヒント・dataclass
```python
# 設定値は dataclass で型安全に管理
@dataclass(frozen=True)
class IngestConfig:
    source_path: str
    target_table: str

# 全メソッドシグネチャに型ヒント
def ingest(self) -> DataFrame: ...
def _validate(self, df: DataFrame) -> None: ...
```

### メソッド命名
- `verb_noun` 形式: `ingest_raw`, `validate_schema`, `write_bronze`
- プライベートメソッドは `_` プレフィックス

---

## Green フェーズ完了チェック（必須）

実装後、必ず手動で実行して全テストが PASS することを確認する:

```bash
pytest tests/unit/test_<spec.name>.py -v
```

期待する出力:
```
PASSED tests/unit/test_xxx.py::test_yyy
...
X passed in Xs
```

---

## 生成禁止事項

- ❌ テストファイルの変更
- ❌ テストが要求していない public メソッドの追加
- ❌ `SparkSession.builder.getOrCreate()` をクラス内で呼ぶ
- ❌ ハードコードされたカタログパス・認証情報

---

## 次のステップ

全テストの PASS を確認したら RefactorAgent に渡す:
```
#agent:RefactorAgent
green_impl: src/pipeline/<spec.name>.py
```
