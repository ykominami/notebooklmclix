# 外部仕様書 — `OriginalStore` クラス

**完全修飾名**: notebooklmclix.original_store.OriginalStore
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

正本の有無・最新世代・追記。観察ファイルは書かない。既存世代の上書き・削除・複製ディレクトリ作成はしない。観察から消えた実体の正本も消さない。

## 2. フレームワーク上の位置付け

追加ドメインクラス。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `Store` / `StoreNotebooks` / `StoreNotebook` / `StoreSources` / `StoreSource` | 参照 | Dir |
| `NotebookMetadata` / `NotebookSummary` / `SourceFulltext` / `SourceContent` | 参照 | 成果物種別 Dir |
| `*Generation` File クラス | 参照 | 世代ファイル追加 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `inspect_keys` | クラスメソッド | 未所持／最新世代の変更キーを返す |
| `append_generation` | クラスメソッド | 4 種成果物を `<WorkspaceID>.yml` として追加 |

## 6. 公開メソッド仕様

### 6.1 `inspect_keys`

判定は成果物種別ディレクトリ内の WorkspaceID 最大の世代ファイルで行う。

### 6.2 `append_generation`

既存世代は上書きも削除もしない。

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 正本 | `src/notebooklmclix/original_store.py` |
