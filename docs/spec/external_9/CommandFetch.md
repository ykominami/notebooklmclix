# 外部仕様書 — `CommandFetch` クラス

**完全修飾名**: `notebooklmclix.commandfetch.CommandFetch`
**種別**: 通常クラス

本書は `docs/req/detail_9` の領域別定義、[req_inner_arch.md](../../req/detail_9/req_inner_arch.md)、およびクラスフレームワーク規則に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| fetch 本体 | [[Orchestrator]] へ委譲 | `CommandFetch` 内に全手順を置く |
| Workspace記録のファイル名 | `workspaces.yml` | `workspaces.yaml` |

## 1. 概要

`fetch` サブコマンドの CLI 境界を定義する。`--limit` を受け取り [[Orchestrator]] へ渡す。手順 1–12 の本体は持たない。責務外: `setup`、正本・観察の直接操作。

## 2. フレームワーク上の位置付け

- **命名根拠**: `Command` + `Fetch`
- **必須責務**: `fetch` サブコマンドの入口
- **基底クラス**: `yklibpy.command.command.Command`
- **依存クラス**: `Orchestrator`、`Notebooklmclix`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.command.command.Command` | 継承 | Command 契約 |
| `yklibpy.db.appstore.AppStore` | 参照 | シグネチャ上受け取る（本処理では使わない） |
| `notebooklmclix.orchestrator.Orchestrator` | 委譲 | 手順 1–12 |
| `notebooklmclix.notebooklmclix.Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

なし。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `execute` | クラスメソッド | `fetch` を実行する |

## 6. 公開メソッド仕様

### 6.1 `execute`

- **シグネチャ**: `execute(cls, appstore: AppStore, args: argparse.Namespace) -> int`
- **種別**: クラスメソッド
- **前提条件**: `config.yaml` から `<ユーザ>` が取れること（満たさなければ `1`）
- **引数**: `args.limit` — `int \| None`（1 以上、省略時は対象全件）
- **戻り値**: `0` / `10` / `20`、ユーザ未設定は `1`
- **処理**:
  1. `config.yaml` の `user` を読む。無ければ `error`（`user is not set`）して `1`
  2. `Orchestrator(user=user).run(limit=args.limit)` の返値を返す
- **状態変化・副作用**: Orchestrator 経由で正本と観察を更新する。ログは `Notebooklmclix.logger`
- **例外・エラー**: Orchestrator の終了コードをそのまま返す

## 8. CLI 境界

構文と `--limit` は [[Clix]] を正とする。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| ユーザ未設定 | ERROR | `1` |
| その他 | [[Orchestrator]] の返値 | `0` / `10` / `20` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| fetch 入口 | `notebooklmclix.commandfetch.CommandFetch` |
