# 外部仕様書 — `CommandFetch` クラス

**完全修飾名**: `notebooklmclix.commandfetch.CommandFetch`
**種別**: 通常クラス

本書は `docs/req/detail_2` の領域別定義とクラスフレームワーク規則に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| 「取得」の CLI 名 | `fetch` | `get` |
| Workspace記録のファイル名 | `workspaces.yml` | `workspaces.yaml` |
| 計画ファイル名 | `notebook_candidates.yml` 等（[[Plans]] 配下） | 単一 YAML |

## 1. 概要

`fetch` サブコマンドの処理を定義する。全 Notebook と所属 Source を観察し、未所持または変化した成果物だけを正本へ書く。責務外: `setup`。

## 2. フレームワーク上の位置付け

- **命名根拠**: `Command` + `Fetch`
- **必須責務**: 取得の処理
- **基底クラス**: `yklibpy.command.command.Command`
- **依存クラス**: 正本・観察のディレクトリ／ファイルクラス、`Notebooklmclix`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.command.command.Command` | 継承 | Command 契約と `run_command` |
| `yklibpy.db.appstore.AppStore` | 参照 | シグネチャ上受け取る（本処理では使わない） |
| `notebooklmclix.notebooklmclix.Notebooklmclix` | 参照 | `logger` |

正本と観察の各 File / Dir クラスは [[index]] のとおり参照する。

## 4. 公開属性・定数

なし。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `execute` | クラスメソッド | `fetch` を実行する |

非公開の段階分割は外部契約に含めない。

## 6. 公開メソッド仕様

### 6.1 `execute`

- **シグネチャ**: `execute(cls, appstore: AppStore, args: argparse.Namespace) -> int`
- **種別**: クラスメソッド
- **前提条件**: `config.yaml` から `<ユーザ>` が取れること（満たさなければ `1`）
- **引数**: `args.limit` — `int \| None`（1 以上、省略時は対象全件）
- **戻り値**: `0` / `10` / `20`
- **処理**:
  1. `config.yaml` の `user` を読む。無ければ `error`（`user is not set`）して `1`
  2. 次の WorkspaceID を採番する（`workspaces.yml` の最大整数キー + 1。無ければ `1`）
  3. `list --json --no-truncate` で現在の Notebook 集合を取る。取得前の結果は観察の一時一覧に書く
  4. 直前スナップショットと比較し、候補を作る（新規、`modified_at` 変化、正本未所持、所属の変化）
  5. WorkspaceID が 1 より大きく、取得候補 0 かつ削除 0 なら個別Workspaceを作らず `0` で終了する
  6. 観察用ディレクトリと計画を作る。個別Workspaceを作ったときは Workspace記録に残す
  7. 計画中の Notebook を一覧順に `source list` する。失敗は空扱いにせず `warning` として継続する。所属の正は `source list`。`metadata` 内 `sources` は使わない
  8. 未所持または変更検知済みの Source を `--limit` の先頭 N 件取る（省略時は全件）。取り切れなかった候補は残す
  9. 残した Notebook について、正本が無いか変更キーが変わっているときだけ `metadata` と `summary` を呼び、正本へ 1 ファイルずつ書く。未変化なら呼ばない。同一 ID を上書きし、複製ディレクトリは作らない
  10. 対象 Source について、正本が無いか変化しているときだけ `source fulltext` と `source get` を呼び、正本へ書く。未変化なら呼ばない
  11. スナップショットには一覧・所属・計画・進捗だけを書く。成果物を Workspace へコピーしない
  12. 消えた Notebook / Source は観察の所属から外す。正本は消さない
  13. 再 `list` して観察の Notebook 一覧を確定する。失敗時は取得前の `list` を書く
- **状態変化・副作用**: 正本ストアと観察 Workspace の更新。ログは `Notebooklmclix.logger`
- **例外・エラー**: 取得中の失敗は `error` し、トップレベルは `20`。`source list` 個別失敗は `warning` で継続

## 7. 入出力・永続化

- 外部: `<NLM_PYコマンド>` の `list` / `metadata` / `summary` / `source list` / `source fulltext` / `source get`
- 正本: `store/notebooks/<notebook_id>/`、`store/sources/<source_id>/`
- 観察: `workspaces/<WorkspaceID>/`

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| エラーなし、残候補なし | INFO | `0` |
| エラーなし、`--limit` 等で候補残 | INFO | `10` |
| 取得中の失敗 | ERROR | `20` |
| ユーザ未設定 | ERROR | `1` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| fetch 処理 | `notebooklmclix.commandfetch.CommandFetch` |
