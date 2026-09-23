# 外部仕様書 — `Notebooklmclix` クラス

**完全修飾名**: `notebooklmclix.notebooklmclix.Notebooklmclix`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_sub_command.md](../detail_10/req_of_sub_command.md)、[req_of_logging.md](../detail_10/req_of_logging.md)、および `yklibpy` の `AppStore` / `Loggerx` 外部仕様に基づく。現行アプリ実装は根拠としない。

本クラスに属するメソッドはすべてクラスメソッドまたは静的メソッドであり、インスタンスメソッドを定義しない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|------|------------|----------|
| Python 固有のロギング要求ファイル | `req_of_logging_for_python.md` がスキル探索先に存在しなかったため、一般部に加えフレームワーク必須の `Loggerx` 初期化を採用する | 一般部のみ（`print`）で `Loggerx` を使わない |
| `--json` 時の進捗出力先 | 進捗・警告・エラーは標準エラーへ出す。`Loggerx` は `STREAM_HANDLER` かつ `INFO` で初期化する | 常に `Loggerx` のみ（標準出力系） |
| `_get_or_create` | `Loggerx` 外部仕様の実装対応にあり公開メソッド一覧には無い。`main` 先頭で `init_loggerx` の後に呼び、戻り値を `loggerx` へ格納する | 公開の `info` / `warning` / `error` だけを使う |

## 1. 概要

`AppStore` の初期化、設定の読み込み、`Clix` と各 `Command` クラスの調停を担当する。

利用者: エントリポイント `notebooklmclix:main`。

責務外: 各サブコマンドの具体処理（各 `Command*` へ委譲）、正本・観察ファイルの直接 I/O。

## 2. フレームワーク上の位置付け

クラス名はプロジェクト名 `notebooklmclix` から導出した `Notebooklmclix`（確認済み）。必須責務は `AppStore` 初期化、設定読み込み、`Clix` と `Command*` の調停。基底クラスはない。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `yklibpy.db.appstore.AppStore` | 合成 | コンフィグとユーザディレクトリの準備 |
| `yklibpy.common.loggerx.Loggerx` | 参照 | ロガー初期化と論理レベル出力 |
| `AppConfigx` | 参照 | `file_assoc` / `directory_assoc` / プロジェクト名 |
| `Clix` | 合成 | 引数解析 |
| `CommandSetup` | 委譲 | `setup` |
| `CommandFetch` | 委譲 | `fetch` |
| `CommandReport` | 委譲 | `report` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|------|------|----|------------------|------|----------|
| `loggerx` | クラス変数 | `Loggerx \| None` | `None`。`main` 先頭で設定 | プロセス内で共有するロガー | `main` が設定 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `init_appstore` | クラスメソッド | `AppConfigx` を用いて `AppStore` を初期化する |
| `setup` | クラスメソッド | `CommandSetup` へ委譲する |
| `fetch` | クラスメソッド | `CommandFetch` へ委譲する |
| `report` | クラスメソッド | `CommandReport` へ委譲する |
| `main` | 静的メソッド | ロガー初期化、引数解析、ハンドラ実行、プロセス終了 |

## 6. 公開メソッド仕様

### 6.1 `init_appstore`

**シグネチャ**: `init_appstore(cls, normalized_user: str | None) -> AppStore`（クラスメソッド）

前提条件: なし。

引数:

| 名前 | 型 | `None` 可否 | 意味 |
|------|----|-------------|------|
| `normalized_user` | `str \| None` | 可 | 正規化済みユーザ名。`None` のときはコンフィグから解決する |

戻り値: 初期化済み `AppStore`。`prog_name` は `AppConfigx.PROJECT_NAME`。

処理: `AppConfigx.file_assoc` と `directory_assoc` を渡し `AppStore` を構築する。設定ファイルの読み込みは `AppStore` に委譲する。

状態変化: ローカルファイルはまだ作らない（作成は `CommandSetup`）。

例外・エラー: 構築失敗は呼び出し側へ伝播する。プロセス終了コードは `main` が決める。

### 6.2 `setup`

**シグネチャ**: `setup(cls, args: argparse.Namespace) -> None`（クラスメソッド）

前提条件: `args.user` が非空の `str`。

引数（`args` 属性）:

| 引数 | 属性 | 型 | 説明 |
|------|------|----|------|
| `--user` | `args.user` | `str` | ユーザ名 |
| `--json` | `args.json` | `bool` | `setup` では報告 JSON を出さない。無視してよい |

処理: `init_appstore(args.user)` の後、`CommandSetup.run(args, appstore)` を呼ぶ。戻り値の終了コードで `sys.exit` する。

副作用: コンフィグとディレクトリの作成／更新。プロセス終了。

### 6.3 `fetch`

**シグネチャ**: `fetch(cls, args: argparse.Namespace) -> None`（クラスメソッド）

引数（`args` 属性）:

| 引数 | 属性 | 型 | 説明 |
|------|------|----|------|
| `--limit` | `args.limit` | `int \| None` | 省略時 `None` |
| `--json` | `args.json` | `bool` | 機械可読出力 |

処理: `init_appstore(None)` の後、`CommandFetch.run(args, appstore)` を呼ぶ。戻り値の終了コードで `sys.exit` する。

副作用: 観察・正本・報告の更新、標準出力／標準エラー、プロセス終了。

### 6.4 `report`

**シグネチャ**: `report(cls, args: argparse.Namespace) -> None`（クラスメソッド）

引数（`args` 属性）:

| 引数 | 属性 | 型 | 説明 |
|------|------|----|------|
| `--workspace` | `args.workspace` | `str \| None` | 省略時は最大 WorkspaceID |
| `--json` | `args.json` | `bool` | 機械可読出力 |

処理: `init_appstore(None)` の後、`CommandReport.run(args, appstore)` を呼ぶ。戻り値の終了コードで `sys.exit` する。

副作用: 報告ファイルの更新、標準出力／標準エラー、プロセス終了。

### 6.5 `main`

**シグネチャ**: `main() -> None`（静的メソッド）

前提条件: なし。

処理:

1. `Loggerx.init_loggerx(Loggerx.STREAM_HANDLER, Loggerx.INFO)` を呼ぶ。
2. `Loggerx._get_or_create` を呼び、戻り値を `Notebooklmclix.loggerx` に格納する。
3. `Clix` を `command_dict={"setup": Notebooklmclix.setup, "fetch": Notebooklmclix.fetch, "report": Notebooklmclix.report}` で構築する。
4. `parse_args` する。
5. 選択されたハンドラを実行する。

状態変化: `loggerx` を設定する。ハンドラがプロセスを終了する。

例外・エラー: 未捕捉例外のトレースバックは言語標準（通常は標準エラー）。終了コードは言語ランタイムに従う。

## 7. 入出力・永続化

直接のファイル I/O は持たない。`AppStore` と各 `Command*` に委譲する。ログは `Loggerx` 経由。

## 8. CLI 境界

構文の正本は [Clix.md](Clix.md) 第 8 章。本クラスはハンドラ対応のみを持つ。

## 9. 不変条件・状態遷移

- `loggerx` は `main` 成功後に非 `None`。ハンドラ実行前に設定済みであること。
- インスタンス化せずに利用する。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| `Command*` が返すコード | `sys.exit` する | `0` / `1` / `3` / `4` |
| 用法エラー | `Clix.parse_args` が終了する | `2` |
| 未捕捉例外 | トレースバックを言語標準へ出す | ランタイム既定 |

終了コードの意味の正本は [req_of_sub_command.md](../detail_10/req_of_sub_command.md) 第 5 章。

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| アプリ調停 | `notebooklmclix.notebooklmclix` |
| エントリポイント | `notebooklmclix:main` → `Notebooklmclix.main` |

## 本仕様書で定義する事項

- アプリ調停クラス名を `Notebooklmclix` とする
- `Command*` は終了コードを返し、本クラスが `sys.exit` する
- `main` 先頭で `Loggerx.init_loggerx` と `_get_or_create` を行い `loggerx` に格納する
- `--json` 時の進捗・警告・エラーは標準エラーへ出す
