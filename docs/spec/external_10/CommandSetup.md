# 外部仕様書 — `CommandSetup` クラス

**完全修飾名**: notebooklmclix.command_setup.CommandSetup
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

`setup` サブコマンドの処理。コンフィグとローカル配置の初期化のみ。進行管理クラスは設けない。

## 2. フレームワーク上の位置付け

`Command<SubcommandPascalCase>`（`setup` → `Setup`）。`yklibpy.Command` のサブクラス。メソッドはクラス／静的のみ。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.Command` | 継承 | フレームワーク上の Command |
| `yklibpy.AppStore` | 委譲 | `config.yaml` の作成／`user` 更新 |
| `ConfigNotebooklmclix` / `User` / `Store` / `Workspaces` | 参照 | ディレクトリ作成 |
| `AppConfigx` | 参照 | パス定義 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `run` | クラスメソッド | `--user` を受け初期化を実行し終了コードを返す |

## 6. 公開メソッド仕様

### 6.1 `run`

**シグネチャ**: `run(user: str) -> int`（クラスメソッド）

処理:

1. コンフィグディレクトリを確保し、`AppStore` 経由で `config.yaml` に `user` を書く（既存なら更新）。
2. ユーザディレクトリ、正本ストア、Workspaceトップを作る。既存ユーザディレクトリ内容は変更しない。
3. リモート操作と Workspace 作成はしない。

## 7. 入出力・永続化

| 種別 | 対象 |
|---|---|
| ファイル | `config.yaml`（`AppStore` 経由のみ） |
| ディレクトリ | コンフィグ／ユーザ／`store/`／`workspaces/` |

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 成功 | 正常終了 | `0` |
| 書込み失敗 | 原因が分かるエラー | `1` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| setup | `src/notebooklmclix/command_setup.py` |
