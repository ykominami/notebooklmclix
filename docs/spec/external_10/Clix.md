# 外部仕様書 — `Clix` クラス

**完全修飾名**: notebooklmclix.clix.Clix
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

`yklibpy.Cli` を使い、`setup` / `fetch` / `report` の構文、引数、オプション、ハンドラ対応を定義する。

利用者: `Notebooklmclix.main`。

責務外: サブコマンド本体の業務処理（各 `Command*`）。

## 2. フレームワーク上の位置付け

必須ロール `Clix`。`yklibpy.Cli` を利用する薄い定義層。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.Cli` | 合成／委譲 | パーサとサブパーサ |
| `CommandSetup` / `CommandFetch` / `CommandReport` | 参照 | ハンドラ対応 |
| `req_of_sub_command` | 参照（要求） | 構文 |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `cli` | クラス変数またはインスタンス | `Cli` | 構築時 | パーサ保持 | 参照可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `build` | クラスメソッド | サブコマンド定義済みの `Cli` を構築して返す |
| `parse` | クラスメソッド | プロセス引数を解析する |

## 6. 公開メソッド仕様

### 6.1 `build`

**シグネチャ**: `build() -> Cli`（クラスメソッド）

処理: `setup --user`、`fetch [--limit] [--json]`、`report [--workspace] [--json]`、共通の `-h` / `--help` / `--version` を定義する。上記以外のサブコマンドは設けない。

### 6.2 `parse`

**シグネチャ**: `parse() -> argparse.Namespace`（クラスメソッド）

処理: `Cli.parse_args` 相当。用法エラーは終了コード `2`。

## 8. CLI 境界

| 構文 | 必須／任意 |
|---|---|
| `notebooklmclix setup --user <name>` | `--user` 必須 |
| `notebooklmclix fetch [--limit <N>] [--json]` | いずれも任意 |
| `notebooklmclix report [--workspace <WorkspaceID>] [--json]` | いずれも任意 |

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 引数解析失敗・値不正 | 用法エラー | `2` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| CLI 定義 | `src/notebooklmclix/clix.py` |
