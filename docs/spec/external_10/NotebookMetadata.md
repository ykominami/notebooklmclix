# 外部仕様書 — `NotebookMetadata` クラス

**完全修飾名**: `notebooklmclix.notebook_metadata.NotebookMetadata`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、[req_of_terms.md](../detail_10/req_of_terms.md)、および `yklibpy` の `Storex` 外部仕様に基づく。現行アプリ実装は根拠としない。

## 1. 概要

Notebookメタデータディレクトリを扱う。最新世代は WorkspaceID 最大のファイルである。

利用者: `CommandFetch` / `CommandReport`

責務外: 他成果物種別

## 2. フレームワーク上の位置付け

クラス名は `<file_dir_config>` のディレクトリ名を PascalCase へ変換し、衝突時は親を接頭辞にした `NotebookMetadata` である。世代ファイルは `NotebookMetadataGeneration`。
本規則（インスタンスメソッド禁止）の対象外であり、パスを保持するためインスタンスメソッドを定義してよい。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `StoreNotebook` | 参照 | 親 |
| `NotebookMetadataGeneration` | 参照される | 世代 |
| `pathlib.Path` | 参照 | パス |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|------|------|----|------------------|------|----------|
| `path` | インスタンス属性 | `pathlib.Path` | コンストラクタ引数 | 対象ディレクトリ | 参照可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `__init__` | インスタンス | パスを保持する |
| `ensure` | インスタンス | ディレクトリを作成する |
| `exists` | インスタンス | 存在判定 |
| `latest_workspace_id` | インスタンス | 最大 WorkspaceID を返す |

## 6. 公開メソッド仕様

### 6.1 `__init__`

**シグネチャ**: `__init__(self, path: pathlib.Path) -> None`

引数: `path` — 対象ディレクトリ。`None` 不可。

処理: パスを保持する。この時点では作成しない。

### 6.2 `ensure`

**シグネチャ**: `ensure(self) -> None`

処理: 無ければ親を含めて作成する。既存なら何もしない。中身は変更しない。

例外・エラー: `OSError` を伝播する。プロセスは終了しない。

### 6.3 `exists`

**シグネチャ**: `exists(self) -> bool`

処理: ディレクトリが存在するとき `True`。

### 6.4 `latest_workspace_id`

**シグネチャ**: `latest_workspace_id(self) -> str | None`

戻り値: 配下の世代ファイル名（拡張子除く）のうち整数として最大の WorkspaceID。無ければ `None`。数値でない名前は無視する。

## 7. 入出力・永続化

対象は 1 つのディレクトリ。ファイル内容は子クラスが扱う。リモート操作はしない。

## 9. 不変条件・状態遷移

`ensure` は既存エントリを削除しない。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| 公開メソッドの呼び出し | プロセスは終了しない。失敗は例外 | なし |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| ディレクトリ処理 | `notebooklmclix.notebook_metadata` |
| 最新世代判定 | ファイル名を整数比較 |

## 本仕様書で定義する事項

- クラス名の衝突回避（親ディレクトリ／役割の接頭辞、世代ファイルの `Generation`、Workspace記録の `WorkspacesFile`）
- 公開メソッド `ensure` / `exists` / `load` / `save` / `append` / `latest_workspace_id`（該当クラスのみ）
