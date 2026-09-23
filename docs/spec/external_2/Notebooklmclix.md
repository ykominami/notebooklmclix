# 外部仕様書 — `Notebooklmclix` クラス

**完全修飾名**: `notebooklmclix.notebooklmclix.Notebooklmclix`
**種別**: 通常クラス

本書は `docs/req/detail_2`（一般部 [req_of_logging.md](../../req/detail_2/req_of_logging.md) および Python 固有部 [req_of_logging_for_python.md](../../req/detail_2/req_of_logging_for_python.md)）、`forward-gen-cli-external-spec` のクラスフレームワーク規則に基づく。ソースコードは根拠にしない。Python 固有部は標準 `logging` を用いる。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| アプリ調停クラス名 | `Notebooklmclix` | `NotebooklmClix` |
| ロガー | 標準 `logging`（プロジェクト Python 要求） | スキルチェックリストの `Loggerx` |
| ログレベル | `INFO`、ストリーム | ファイルハンドラ |
| `AppStore` 初期化 | `prog_name=AppConfigx.PROG_NAME` | 独自ストア |

## 1. 概要

`AppStore` の初期化、設定の読み込み、`Clix` と各 `Command` クラスの調停を行う。責務外: 各サブコマンド内部の取得ロジック。

## 2. フレームワーク上の位置付け

- **命名根拠**: `project` 名 `notebooklmclix`
- **必須責務**: ストア初期化・CLI と Command の調停
- **基底クラス**: なし
- **依存クラス**: `Clix`、`AppConfigx`、`CommandSetup`、`CommandFetch`、`yklibpy.db.appstore.AppStore`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `logging` | 参照 | クラス変数 `logger` |
| `yklibpy.db.appstore.AppStore` | 合成 | 設定パス解決 |
| `notebooklmclix.appconfigx.AppConfigx` | 参照 | プログラム名 |
| `notebooklmclix.clix.Clix` | 委譲 | 引数解析 |
| `notebooklmclix.commandsetup.CommandSetup` | 委譲 | `setup` |
| `notebooklmclix.commandfetch.CommandFetch` | 委譲 | `fetch` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値 / 値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `logger` | クラス変数 | `logging.Logger` | `main` 内で `logging.getLogger(AppConfigx.PROJECT_NAME)` を代入 | 各クラスはこのロガー経由で `error` / `warning` / `info` を呼ぶ | `main` で代入したあとは参照のみ |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `main` | クラスメソッド | ロガー初期化からサブコマンド実行までの入口 |
| `dispatch` | クラスメソッド | 解析済み引数を対応 `Command` へ渡す |

## 6. 公開メソッド仕様

### 6.1 `main`

- **シグネチャ**: `main(cls) -> int`
- **種別**: クラスメソッド
- **前提条件**: なし
- **引数**: なし
- **戻り値**: プロセス終了コード。`dispatch` の返値（`fetch` は `0` / `10` / `20`、`setup` は `0` / `1`）。用法エラーは `SystemExit`。未捕捉例外は `1`
- **処理**:
  1. `logging.basicConfig(level=logging.INFO)` のあと、クラス変数 `logger` に `logging.getLogger(AppConfigx.PROJECT_NAME)` を設定する
  2. `AppStore(prog_name=AppConfigx.PROG_NAME, file_assoc=AppConfigx.file_assoc, user=None, directory_assoc=AppConfigx.directory_assoc)` を構築する
  3. `Clix.setup_parser()` の結果を `Clix.parse_args` に渡す
  4. `dispatch` でサブコマンドを実行し、戻り値を返す
- **状態変化・副作用**: クラス変数 `logger` を設定する。サブコマンドのファイル更新
- **例外・エラー**: `Exception` は標準エラーへトレースバックを出し、`logger` があれば `error`（`unhandled exception`）して `1`。`SystemExit` は捕捉しない

### 6.2 `dispatch`

- **シグネチャ**: `dispatch(cls, appstore: AppStore, args: argparse.Namespace) -> int`
- **種別**: クラスメソッド
- **前提条件**: `args.subcommand` が登録済み名であること
- **引数**: `appstore`、`args`
- **戻り値**: 当該 `Command*.execute` の終了コード
- **処理**: `setup` / `fetch` なら対応クラスの `execute(appstore, args)` へ渡す
- **例外・エラー**: 未知の `subcommand` は `ValueError`（引数は当該名）

## 本仕様書で定義する事項

| 項目 | 決定内容 |
|---|---|
| ロガー | 標準 `logging`。スキルの `Loggerx` 必須はプロジェクト Python 要求が優先 |
| 終了コード | `fetch` は `0` / `10` / `20`、`setup` は `0` / `1` |

## 8. CLI 境界

エントリポイント `notebooklmclix` は本クラスの `main` に委譲する。構文は [[Clix]] を正とする。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| サブコマンド完了 | `Command*.execute` の返値をそのまま返す | `fetch`: `0` / `10` / `20`。`setup`: `0` / `1` |
| 未捕捉の `Exception` | トレースバック（標準エラー）と `logger.error` | `1` |
| 用法不正 | `Clix.parse_args` | `SystemExit`（通常 `2`） |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 調停 | `notebooklmclix.notebooklmclix.Notebooklmclix` |
