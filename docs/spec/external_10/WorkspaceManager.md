# 外部仕様書 — `WorkspaceManager` クラス

**完全修飾名**: notebooklmclix.workspace_manager.WorkspaceManager
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

観察 Workspace と Workspace記録の I/O。成果物は扱わない。正本を消さない。成果物を Workspace へコピーしない。

## 2. フレームワーク上の位置付け

追加ドメインクラス。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `Workspaces` / `Workspace` / `WorkspacesFile` / `Plans` / `WorkspaceNotebooks` / `WorkspaceSources` / `Reports` | 参照 | Dir |
| 観察・計画・進捗 File クラス | 参照 | 書込み |
| `NotebookProgress` / `SourceProgress` | 参照 | 進捗 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `allocate_workspace_id` | クラスメソッド | 最大 ID+1（空なら `1`） |
| `write_observation` | クラスメソッド | 観察時点の一覧・リレーション・一時ファイル |
| `ensure_plan_dirs` | クラスメソッド | 計画置き場を含む観察用ディレクトリ |
| `commit_workspace` | クラスメソッド | 候補または削除が 1 件以上のとき記録へ登録 |
| `discard_workspace` | クラスメソッド | 初回以外で候補も削除も無いとき破棄・ID 非消費 |
| `write_progress` | クラスメソッド | 進捗 YAML |
| `write_post_list` | クラスメソッド | 取得後 `notebook_list.yml`（再 list 失敗時は観察内容） |

## 7. 入出力・永続化

Workspace 配下の観察・計画置き場・進捗・報告ディレクトリ。計画ファイル本体は `Planner`、報告本体の一部は `Reporter`。

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| Workspace I/O | `src/notebooklmclix/workspace_manager.py` |
