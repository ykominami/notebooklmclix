# 外部仕様書 — `CommandReport` クラス

**完全修飾名**: `notebooklmclix.command_report.CommandReport`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_sub_command.md](../detail_10/req_of_sub_command.md)、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、[req_of_logging.md](../detail_10/req_of_logging.md)、[req_inner_arch.md](../detail_10/req_inner_arch.md)、および `yklibpy.command.command.Command` 外部仕様に基づく。現行アプリ実装は根拠としない。

本クラスに属するメソッドはすべてクラスメソッドまたは静的メソッドであり、インスタンスメソッドを定義しない。

## 1. 概要

`report` サブコマンドの処理を定義する。対象 Workspace の観察と正本から、統計情報と取得済／未取得メタデータ報告を作り、標準出力と `reports/` へ書く。

利用者: `Notebooklmclix.report`。

責務外: リモート操作、新しい Workspace の作成、正本の変更、計画報告・実行報告（それらは `fetch` 側）。

## 2. フレームワーク上の位置付け

サブコマンド `report` に 1 対 1 で対応する `CommandReport`。基底クラスは `yklibpy.command.command.Command`。処理が単純なため進行管理クラスは設けない（確認済み、[req_inner_arch.md](../detail_10/req_inner_arch.md)）。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `yklibpy.command.command.Command` | 継承 | コマンド基底 |
| `yklibpy.db.appstore.AppStore` | 参照 | ユーザパス |
| `WorkspacesFile` | 参照 | Workspace記録 |
| `Workspace` | 参照 | 対象 Workspace |
| `NotebookList` | 参照 | 最新観察の Notebook 一覧 |
| `SourceList` | 参照 | 最新観察の Source 一覧 |
| `NotebookMetadata` / `NotebookSummary` / `SourceFulltext` / `SourceContent` | 参照 | 正本の有無と最新世代 |
| `Statistics` / `NotebookFetched` / `NotebookUnfetched` / `SourceFetched` / `SourceUnfetched` | 参照 | 報告ファイル |
| `Notebooklmclix.loggerx` | 参照 | 論理レベル出力 |

## 4. 公開属性・定数

本クラスが新規に宣言する公開属性・定数はない。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `run` | クラスメソッド | `report` を実行し終了コードを返す |

## 6. 公開メソッド仕様

### 6.1 `run`

**シグネチャ**: `run(cls, args: argparse.Namespace, appstore: AppStore) -> int`（クラスメソッド）

前提条件: コンフィグファイルが存在し `user` が設定済みであること。

引数:

| 名前 | 型 | `None` 可否 | 意味 |
|------|----|-------------|------|
| `args` | `argparse.Namespace` | 不可 | `args.workspace`（`str \| None`）、`args.json`（`bool`） |
| `appstore` | `AppStore` | 不可 | 設定済みユーザとパス |

戻り値: 成功 `0`。書込み失敗 `1`。前提不備（コンフィグ、`user`、確定 Workspace 0 件、指定 WorkspaceID が記録に無い）`4`。

処理:

1. 前提を確認する。不備なら ERROR を出して `4` を返す。
2. `--workspace` が無ければ Workspace記録上の最大 WorkspaceID を対象とする。
3. 対象 Workspace の観察結果と正本から、取得済／未取得を判定する。判定の正本は [req_of_terms.md](../detail_10/req_of_terms.md) 第 6 章と [req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md) 第 6.5 節。
4. 統計情報と 4 種のメタデータ報告を計算し、標準出力へ出す。同じ内容を対象 Workspace の `reports/` へ 1 ファイルずつ書く（再計算による上書きを許す）。
5. `--json` なら標準出力は報告 JSON のみ。進捗は標準エラー。
6. 「報告の作成」と「処理完了」を識別できる INFO を出す。

状態変化: 対象 Workspace の報告ファイルのみ。正本と観察一覧は読取のみ。

例外・エラー: 報告ファイル書込失敗は ERROR を出し `1` を返す。リモート操作は発生させない。

## 7. 入出力・永続化

| 対象 | 操作 |
|------|------|
| `workspaces.yml` | 読取 |
| `notebook_list.yml` / `source_list.yml` | 読取 |
| 正本の最新世代ファイル | 読取 |
| `statistics.yml` ほかメタデータ報告 4 ファイル | 書込（上書き可） |

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| 成功 | 報告を出して戻る | `0` |
| 報告書込み失敗 | ERROR | `1` |
| コンフィグ未作成、`user` 未設定、Workspace 不在 | ERROR | `4` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| report 処理 | `notebooklmclix.command_report` |

## 本仕様書で定義する事項

- 公開メソッドはクラスメソッド `run` のみとし、終了コードを返す
- 進行管理クラスは設けない
