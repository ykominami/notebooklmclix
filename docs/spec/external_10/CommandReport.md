# 外部仕様書 — `CommandReport` クラス

**完全修飾名**: notebooklmclix.command_report.CommandReport
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

`report` サブコマンド。対象 Workspace の観察と正本から統計・メタデータ報告を作り、標準出力と `reports/` へ書く。進行管理クラスは設けない。リモート・新 Workspace・正本変更はしない。

## 2. フレームワーク上の位置付け

`CommandReport`。`yklibpy.Command` のサブクラス。メソッドはクラス／静的のみ。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.Command` | 継承 | Command 枠 |
| `WorkspacesFile` / `Workspace` | 参照 | 対象 Workspace |
| `NotebookList` / `SourceList` | 参照 | 観察 |
| 正本最新世代（`*Generation` 経由） | 参照 | 取得済判定 |
| `Statistics` / `NotebookFetched` / `NotebookUnfetched` / `SourceFetched` / `SourceUnfetched` | 参照 | 報告出力 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `run` | クラスメソッド | 報告を生成し終了コードを返す |

## 6. 公開メソッド仕様

### 6.1 `run`

**シグネチャ**: `run(workspace_id: str | None, json_out: bool) -> int`（クラスメソッド）

前提: コンフィグと `user`。確定 Workspace が無い、または指定 ID が記録に無いときは `4`。

処理:

1. `--workspace` 省略時は Workspace記録上の最大 WorkspaceID を対象とする。
2. 観察結果と正本から統計・取得済／未取得メタデータ報告を計算する。
3. 標準出力へ出し、同じ内容を対象 `reports/` へ 1 ファイルずつ書く。`--json` 時は報告本体のみ。

## 7. 入出力・永続化

| 種別 | 対象 |
|---|---|
| 読 | `workspaces.yml`、観察一覧、正本最新世代 |
| 書 | `statistics.yml` / `notebook_fetched.yml` / `notebook_unfetched.yml` / `source_fetched.yml` / `source_unfetched.yml` |

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 成功 | 正常 | `0` |
| 対象 Workspace 不在等 | 処理せず | `4` |
| 書込み失敗 | エラー | `1` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| report | `src/notebooklmclix/command_report.py` |
