# 外部仕様書 — `CommandSetup` クラス

**完全修飾名**: `notebooklmclix.commandsetup.CommandSetup`
**種別**: 通常クラス

本書は `docs/req/detail_9` の領域別定義、[req_inner_arch.md](../../req/detail_9/req_inner_arch.md)、およびクラスフレームワーク規則に基づく。ソースコードは根拠にしない。`config.yaml` に対応するファイル処理クラスは `excl_file` のため置かない。

## 1. 概要

`setup` サブコマンドの処理を定義する。`<コンフィグファイル>` に `user` を書く。責務外: 取得パイプライン。

## 2. フレームワーク上の位置付け

- **命名根拠**: `Command` + `Setup`
- **必須責務**: `setup` の処理
- **基底クラス**: `yklibpy.command.command.Command`
- **依存クラス**: `AppConfigx`、`ConfigDir`、`Notebooklmclix`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.command.command.Command` | 継承 | Command 契約 |
| `yklibpy.db.appstore.AppStore` | 参照 | シグネチャ上受け取る（本処理では使わない） |
| `notebooklmclix.appconfigx.AppConfigx` | 参照 | ファイル名とキー |
| `notebooklmclix.configdir.ConfigDir` | 参照 | コンフィグディレクトリ |
| `notebooklmclix.notebooklmclix.Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

なし。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `execute` | クラスメソッド | `setup` を実行する |

## 6. 公開メソッド仕様

### 6.1 `execute`

- **シグネチャ**: `execute(cls, appstore: AppStore, args: argparse.Namespace) -> int`
- **種別**: クラスメソッド
- **前提条件**: なし
- **引数**: `appstore` — 未使用。`args.user` — `str \| None`
- **戻り値**: `0` 成功、`1` 失敗
- **処理**:
  1. `args.user` が `None` または空白のみなら環境変数 `USERNAME` を使う。それも空なら `error`（`user is empty`）して `1`
  2. コンフィグディレクトリを `mkdir` し、`config.yaml` に `{user: <username>}` を UTF-8 YAML で書く
  3. `info`（`setup done`）して `0`
- **状態変化・副作用**: `config.yaml` を作成または置換する
- **例外・エラー**: 書込失敗は `error` して `1`

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 書込成功 | INFO | `0` |
| ユーザ空・書込失敗 | ERROR | `1` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| setup 処理 | `notebooklmclix.commandsetup.CommandSetup` |
