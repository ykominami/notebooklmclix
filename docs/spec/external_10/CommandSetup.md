# 外部仕様書 — `CommandSetup` クラス

**完全修飾名**: `notebooklmclix.command_setup.CommandSetup`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_sub_command.md](../detail_10/req_of_sub_command.md)、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、[req_inner_arch.md](../detail_10/req_inner_arch.md)、および `yklibpy.command.command.Command` 外部仕様に基づく。現行アプリ実装は根拠としない。

本クラスに属するメソッドはすべてクラスメソッドまたは静的メソッドであり、インスタンスメソッドを定義しない。

## 1. 概要

`setup` サブコマンドの処理を定義する。コンフィグディレクトリと `config.yaml`（キー `user`）を作成／更新し、ユーザディレクトリ、正本ストア、Workspaceトップを作る。

利用者: `Notebooklmclix.setup`。

責務外: リモート操作、Workspace 作成、既存ユーザディレクトリ内容の変更、観察・正本の読み書き。

## 2. フレームワーク上の位置付け

サブコマンド `setup` に 1 対 1 で対応する `CommandSetup`。基底クラスは `yklibpy.command.command.Command`。処理内容が単純なため進行管理クラスは設けない（[req_inner_arch.md](../detail_10/req_inner_arch.md)）。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `yklibpy.command.command.Command` | 継承 | コマンド基底。本クラスは親のインスタンスメソッドを新規に増やさない |
| `yklibpy.db.appstore.AppStore` | 参照 | コンフィグ出力とディレクトリ準備 |
| `AppConfigx` | 参照 | ファイル名とキー |
| `User` | 参照 | ユーザディレクトリの作成 |
| `Store` | 参照 | 正本ストアの作成 |
| `Workspaces` | 参照 | Workspaceトップの作成 |
| `Notebooklmclix.loggerx` | 参照 | INFO / ERROR |

`config.yaml` に対応するファイル処理クラスは `<excl_file>` のため存在しない。書き込みは `AppStore.output_config` に委譲する。

## 4. 公開属性・定数

本クラスが新規に宣言する公開属性・定数はない。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `run` | クラスメソッド | `setup` の処理を実行し終了コードを返す |

## 6. 公開メソッド仕様

### 6.1 `run`

**シグネチャ**: `run(cls, args: argparse.Namespace, appstore: AppStore) -> int`（クラスメソッド）

前提条件: `args.user` が非空の `str`。`appstore.prog_name` は `AppConfigx.PROJECT_NAME`。

引数:

| 名前 | 型 | `None` 可否 | 意味 |
|------|----|-------------|------|
| `args` | `argparse.Namespace` | 不可 | `args.user` を用いる |
| `appstore` | `AppStore` | 不可 | コンフィグと OS 別パス |

戻り値: 終了コード。成功 `0`。書込み失敗 `1`。

処理:

1. コンフィグディレクトリを準備する。
2. `config.yaml` へ `user: <args.user>` を書く。既にファイルがあるときは `user` を指定値で更新する。
3. ユーザディレクトリ、正本ストア、Workspaceトップを作る。既にあれば作成を省略する。既存のユーザディレクトリの内容は変更しない。
4. 起動時 INFO としてコンフィグファイル・ユーザディレクトリ・正本ストアの絶対パスを出す。`setup` では対象 Workspace のパスは省略してよい。
5. コンフィグ新規作成・更新、ディレクトリ新規作成を INFO で出す。

状態変化: コンフィグファイルと上記ディレクトリ。Workspace記録・個別 Workspace・正本成果物は変更しない。

例外・エラー: 書込み失敗は ERROR を出し `1` を返す。プロセスは終了しない（`Notebooklmclix.setup` が `sys.exit` する）。

## 7. 入出力・永続化

| 対象 | 操作 |
|------|------|
| コンフィグディレクトリ | 作成 |
| `config.yaml` | 作成または `user` の更新 |
| ユーザディレクトリ / `store/` / `workspaces/` | 無ければ作成 |

リモートコマンドは呼ばない。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| 成功 | INFO を出して戻る | `0` |
| ローカル書込み失敗 | ERROR を出して戻る | `1` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| setup 処理 | `notebooklmclix.command_setup` |

## 本仕様書で定義する事項

- 公開メソッドはクラスメソッド `run` のみとし、終了コードを返す
- `config.yaml` の書き込みは `AppStore.output_config` に委譲する
