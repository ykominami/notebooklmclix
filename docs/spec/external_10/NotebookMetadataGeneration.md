# 外部仕様書 — `NotebookMetadataGeneration` クラス

**完全修飾名**: `notebooklmclix.notebook_metadata_generation.NotebookMetadataGeneration`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、[req_of_terms.md](../detail_10/req_of_terms.md)、および `yklibpy` の `Storex` 外部仕様に基づく。現行アプリ実装は根拠としない。

## 1. 概要

Notebookメタデータ世代。本体は `metadata --json` の出力全体。`sources` 配列は所属根拠にしない。

利用者: `CommandFetch` / `CommandReport`

責務外: 上書き

## 2. フレームワーク上の位置付け

クラス名は `<file_dir_config>` のファイル名を PascalCase へ変換し、衝突時は親を接頭辞にした `NotebookMetadataGeneration` である。ファイル名 `<WorkspaceID>.yml` が `Workspace` と衝突するため親ディレクトリを接頭辞にした。
本規則（インスタンスメソッド禁止）の対象外であり、パスを保持するためインスタンスメソッドを定義してよい。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `NotebookMetadata` | 参照 | 親 |
| `yklibpy.db.storex.Storex` | 委譲 | YAML |
| `yklibpy.common.timex.Timex` | 参照 | 取得時刻 |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|------|------|----|------------------|------|----------|
| `directory` | インスタンス属性 | `pathlib.Path` | コンストラクタ引数 | 成果物種別ディレクトリ | 参照可 |
| `workspace_id` | インスタンス属性 | `str` | 1 以上のゼロ埋めしない十進文字列 | 世代ファイル名 | 参照可 |
| `path` | インスタンス属性 | `pathlib.Path` | `directory / (workspace_id + '.yml')` | 世代ファイル | 参照可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `__init__` | インスタンス | 世代パスを組み立てる |
| `exists` | インスタンス | 存在判定 |
| `load` | インスタンス | YAML を読む |
| `append` | インスタンス | 新規世代のみ追加 |

## 6. 公開メソッド仕様

### 6.1 `__init__`

**シグネチャ**: `__init__(self, directory: pathlib.Path, workspace_id: str) -> None`

引数: `directory` — 成果物種別ディレクトリ。`workspace_id` — ゼロ埋めしない十進文字列。いずれも `None` 不可。

処理: パスは `directory / (workspace_id + ".yml")`。

### 6.2 `exists`

**シグネチャ**: `exists(self) -> bool`

### 6.3 `load`

**シグネチャ**: `load(self) -> dict[str, Any]`

前提条件: ファイルが存在すること。

戻り値: 成果物本体に加え WorkspaceID・取得時刻・取得元・変更キーを含む辞書。

### 6.4 `append`

**シグネチャ**: `append(self, data: dict[str, Any]) -> None`

前提条件: 対象パスに世代ファイルが無いこと。

処理: 親ディレクトリを作成し新規追加する。既存があれば書き込まない。

例外・エラー: 既存なら `FileExistsError`。その他は `OSError`。

## 7. 入出力・永続化

対象は `<WorkspaceID>.yml`。追加のみ。既存世代の変更・削除・移動はしない。

## 9. 不変条件・状態遷移

同一 `path` への `append` は高々 1 回成功する。既存世代は変更しない。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| 公開メソッドの呼び出し | プロセスは終了しない。失敗は例外 | なし |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| ファイル処理 | `notebooklmclix.notebook_metadata_generation` |

## 本仕様書で定義する事項

- クラス名の衝突回避（親ディレクトリ／役割の接頭辞、世代ファイルの `Generation`、Workspace記録の `WorkspacesFile`）
- 公開メソッド `ensure` / `exists` / `load` / `save` / `append` / `latest_workspace_id`（該当クラスのみ）
