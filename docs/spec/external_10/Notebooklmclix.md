# 外部仕様書 — `Notebooklmclix` クラス

**完全修飾名**: notebooklmclix.notebooklmclix.Notebooklmclix
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| ロギング実装 | `yklibpy.Loggerx` を採用（スキル検証必須） | プロジェクト `req_of_logging_for_python` は標準 `logging` と記載。差分は本採用で解消し一般部の論理レベルは維持 |
| `_get_or_create` | `init_loggerx` 後にクラス変数 `loggerx` へ Loggerx 利用口を保持。yklibpy に `_get_or_create` が無い場合は `init_loggerx` のみで足りるとする | 独自ファクトリ名 |

## 1. 概要

アプリ調停クラス。`AppStore` の初期化、設定の読み込み、`Clix` と各 `Command` の調停、プロセス入口 `main` を担当する。

利用者: エントリーポイント `notebooklmclix`。

責務外: サブコマンド内の個別 I/O・NLM 呼び出し（各 Command／ドメインクラスへ委譲）。

## 2. フレームワーク上の位置付け

`<アプリ調停クラス>`。名前はプロジェクト名 `notebooklmclix` から `Notebooklmclix`。属するメソッドはすべてクラスメソッドまたは静的メソッド。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.AppStore` | 合成 | 設定・保存先 |
| `yklibpy.Loggerx` | 参照 | ロギング |
| `AppConfigx` | 参照 | プロジェクト定義 |
| `Clix` | 委譲 | CLI 解析 |
| `CommandSetup` / `CommandFetch` / `CommandReport` | 委譲 | サブコマンド実行 |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `loggerx` | クラス変数 | `Loggerx` 利用口 | `main` 先頭で初期化 | 共有ロガー | `init_loggerx` 後に設定 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `main` | クラスメソッド | プロセス入口。Loggerx 初期化、解析、Command へ振り分け |
| `init_appstore` | クラスメソッド | `AppStore` を構築し設定を読む |

## 6. 公開メソッド仕様

### 6.1 `main`

**シグネチャ**: `main() -> int`（クラスメソッド）

前提: なし。

処理:

1. `Loggerx.init_loggerx` を呼び出し、クラス変数 `loggerx` を利用可能にする（`_get_or_create` 相当がライブラリに無い場合は本初期化で足りる）。
2. `Clix` で引数を解析する。
3. サブコマンドに応じ `CommandSetup` / `CommandFetch` / `CommandReport` を呼ぶ。
4. 終了コードを返す。

副作用: ログ初期化、サブコマンドの副作用。

### 6.2 `init_appstore`

**シグネチャ**: `init_appstore(user: str | None = None) -> AppStore`（クラスメソッド）

処理: `AppConfigx` の関連付けで `AppStore` を構築し、`config.yaml` を `AppStore` 経由で読み書き可能にする。File クラスは作らない。

## 8. CLI 境界

コマンド名 `notebooklmclix`。構文の正本は [[Clix]]。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 用法エラー | 解析器標準 | `2` |
| その他 | 各 Command の戻り値 | `0` / `1` / `3` / `4` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 調停・入口 | `src/notebooklmclix/__init__.py` または `notebooklmclix.py` |
