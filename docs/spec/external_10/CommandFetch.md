# 外部仕様書 — `CommandFetch` クラス

**完全修飾名**: `notebooklmclix.command_fetch.CommandFetch`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_sub_command.md](../detail_10/req_of_sub_command.md)、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、[req_of_logging.md](../detail_10/req_of_logging.md)、[req_inner_arch.md](../detail_10/req_inner_arch.md)、および `yklibpy.command.command.Command` 外部仕様に基づく。現行アプリ実装は根拠としない。

本クラスに属するメソッドはすべてクラスメソッドまたは静的メソッドであり、インスタンスメソッドを定義しない。

## 1. 概要

`fetch` サブコマンドの入口である。`--limit` / `--json` を受け取り、観察から実行報告までの進行結果を終了コードへ写す。

利用者: `Notebooklmclix.fetch`。

責務外: NLM_PY の直接実行、正本・観察の直接 I/O（11 章のクラスへ委譲する）。手順 1–8 の本体は持たない。

## 2. フレームワーク上の位置付け

サブコマンド `fetch` に 1 対 1 で対応する `CommandFetch`。基底クラスは `yklibpy.command.command.Command`。複数クラスに分割するため進行管理は `Orchestrator` が行う（[req_inner_arch.md](../detail_10/req_inner_arch.md)）。`Orchestrator` は本フレームワークの対象クラス配列外であり、本クラスの公開契約ではなく実装対応とする。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `yklibpy.command.command.Command` | 継承 | コマンド基底。NLM_PY 実行は実装対応の `Fetcher` が親の実行 API を用いてよい |
| `yklibpy.db.appstore.AppStore` | 参照 | コンフィグとユーザパス |
| `AppConfigx` | 参照 | NLM_PY コマンド列とパス定数 |
| 観察・正本・報告の `<FilePascalCase>` / `<DirPascalCase>` | 参照（委譲先が使用） | 永続化 |
| `Notebooklmclix.loggerx` | 参照 | 論理レベル出力 |

公開メソッドから `Orchestrator` を型として公開しない。

## 4. 公開属性・定数

本クラスが新規に宣言する公開属性・定数はない。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `run` | クラスメソッド | `fetch` を実行し終了コードを返す |

## 6. 公開メソッド仕様

### 6.1 `run`

**シグネチャ**: `run(cls, args: argparse.Namespace, appstore: AppStore) -> int`（クラスメソッド）

前提条件: コンフィグファイルが存在し `user` が設定済みであること。満たさないときは処理せず終了コード `4`。

引数:

| 名前 | 型 | `None` 可否 | 意味 |
|------|----|-------------|------|
| `args` | `argparse.Namespace` | 不可 | `args.limit`（`int \| None`）、`args.json`（`bool`） |
| `appstore` | `AppStore` | 不可 | 設定済みユーザとパス |

戻り値: `0` 残候補なしの正常終了。`1` 取得中の失敗またはローカル書込み失敗。`3` 制限により候補が残る正常終了。`4` 実行前提の不備。失敗と残候補が同時なら `1`。

処理: `--limit` / `--json` を進行管理へ渡し、手順 1–8 の順序を変えずに完了させる。各段の具体処理は持たない。進行管理は次を保証すること。

1. ログイン確認（最初のリモート操作より前に `login` を 1 回）。
2. 観察（WorkspaceID 採番、`list` と `source list`、観察ファイル書き込み）。
3. 候補抽出。
4. 計画確定（制限適用。確定後は候補を参照しない）。
5. 計画報告。
6. 実行（計画に載った項目のみ。未変化なら `metadata` / `summary` / `fulltext` / `get` を呼ばない）。
7. 取得後の一覧更新（再 `list` 失敗時は観察時点を採用）。
8. 実行報告。

補足（[req_of_sub_command.md](../detail_10/req_of_sub_command.md) 4.3）:

- 制限下の Notebook 対象は、計画の N 件に 1 件以上寄与したもの、または `source list` 成功かつ空。
- 残候補は計画に載せない。
- 候補または観察上の削除が無ければ（初回以外）Workspace を確定せず WorkspaceID も消費しない。最新確定 Workspace へ計画報告（取得予定 0）を書き、実行しない。
- 認証起因の失敗は当該操作について `login` 1 回と再試行 1 回まで。
- 1 項目の失敗で全体を中断しない。

起動時 INFO でコンフィグファイル・ユーザディレクトリ・正本ストア・対象 Workspace のパスと WorkspaceID を出す。`--json` のとき進捗・警告・エラーは標準エラーへ出し、標準出力は報告 JSON のみとする。報告の本体は対応する報告ファイルと同じ値であること。

状態変化: 確定時は観察 Workspace・Workspace記録・正本世代ファイル（追加のみ）・報告ファイル。破棄時は新規 Workspace を残さない。

例外・エラー: 本メソッドは未捕捉例外を業務失敗に正規化せず、戻り値で終了コードを返す。NLM_PY が実行できないときは `4`。

## 7. 入出力・永続化

リモートは NLM_PY（JSON）。ローカルは [req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md) の観察・正本・報告。本クラスは直接書かない。

外部コマンド: `AppConfigx.NLM_PY` に `login` / `list --json --no-truncate` / `source list` / `metadata` / `summary` / `source fulltext` / `source get`。プロファイル指定はしない。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| エラーなし、残候補なし | 完了メッセージを出す | `0` |
| 取得中の失敗または書込み失敗 | 失敗件数を ERROR で出す。残候補があっても本コード | `1` |
| エラーなし、制限により残候補あり | WARNING で残候補を出す | `3` |
| コンフィグ未作成、`user` 未設定、NLM_PY 実行不能 | 処理せず ERROR | `4` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| fetch 入口 | `CommandFetch` |
| 進行管理 | `Orchestrator` |
| NLM_PY | `Fetcher` |
| 観察 Workspace I/O | `WorkspaceManager` |
| 正本 | `OriginalStore` |
| 候補と計画 | `Planner` |
| 計画報告・実行報告 | `Reporter` |

## 本仕様書で定義する事項

- 公開メソッドはクラスメソッド `run` のみとし、終了コードを返す
- `Orchestrator` / `Fetcher` / `WorkspaceManager` / `OriginalStore` / `Planner` / `Reporter` は対象クラス配列外とし、11 章の実装対応に置く
