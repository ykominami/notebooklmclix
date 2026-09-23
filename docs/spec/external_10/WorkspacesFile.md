# 外部仕様書 — `WorkspacesFile` クラス

**完全修飾名**: `notebooklmclix.workspaces_file.WorkspacesFile`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、[req_of_terms.md](../detail_10/req_of_terms.md)、および `yklibpy` の `Storex` 外部仕様に基づく。現行アプリ実装は根拠としない。

## 1. 概要

Workspace記録 `workspaces.yml`。確定した Workspace の一覧（WorkspaceID、作成時刻、取得実行の有無、残候補の有無）。採番は最大 WorkspaceID + 1（空なら `1`）。確定時のみ登録する。

利用者: `CommandFetch` / `CommandReport`

責務外: 個別 Workspace ディレクトリの作成

## 2. フレームワーク上の位置付け

クラス名は `<file_dir_config>` のファイル名を PascalCase へ変換し、衝突時は親を接頭辞にした `WorkspacesFile` である。ファイル名が `workspaces/` と衝突するため `File` を接尾した。
本規則（インスタンスメソッド禁止）の対象外であり、パスを保持するためインスタンスメソッドを定義してよい。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `User` | 参照 | 親 |
| `AppConfigx` | 参照 | ファイル名 |
| `yklibpy.db.storex.Storex` | 委譲 | YAML |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|------|------|----|------------------|------|----------|
| `path` | インスタンス属性 | `pathlib.Path` | コンストラクタ引数 | 対象ファイル | 参照可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `__init__` | インスタンス | パスを保持する |
| `exists` | インスタンス | 存在判定 |
| `load` | インスタンス | YAML を読む |
| `save` | インスタンス | YAML を書く |

## 6. 公開メソッド仕様

### 6.1 `__init__`

**シグネチャ**: `__init__(self, path: pathlib.Path) -> None`

引数: `path` — 対象ファイル。`None` 不可。処理: パスを保持する。

### 6.2 `exists`

**シグネチャ**: `exists(self) -> bool`

### 6.3 `load`

**シグネチャ**: `load(self) -> dict[str, Any]`

前提条件: ファイルが存在すること。

戻り値: UTF-8（BOM 無し）YAML。内部キーは実装で定めてよいが、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md) 第 6 章の情報は失われてはならない。

例外・エラー: 不存在・読込失敗は例外を伝播する。

### 6.4 `save`

**シグネチャ**: `save(self, data: dict[str, Any]) -> None`

引数: `data` — `None` 不可。

処理: 親ディレクトリを作成し UTF-8（BOM 無し）YAML（`.yml`）で書く。観察・計画・進捗・報告は同一 Workspace 内の再計算による上書きを許す。

## 7. 入出力・永続化

対象は 1 つの `.yml`。実 I/O は `Storex` に委譲してよい。リモート操作はしない。

## 9. 不変条件・状態遷移

`path` の拡張子は `.yml`。文字符号化は UTF-8（BOM 無し）。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| 公開メソッドの呼び出し | プロセスは終了しない。失敗は例外 | なし |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| ファイル処理 | `notebooklmclix.workspaces_file` |

## 本仕様書で定義する事項

- クラス名の衝突回避（親ディレクトリ／役割の接頭辞、世代ファイルの `Generation`、Workspace記録の `WorkspacesFile`）
- 公開メソッド `ensure` / `exists` / `load` / `save` / `append` / `latest_workspace_id`（該当クラスのみ）
