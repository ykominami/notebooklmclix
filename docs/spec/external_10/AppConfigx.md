# 外部仕様書 — `AppConfigx` クラス

**完全修飾名**: notebooklmclix.appconfigx.AppConfigx
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| directory_assoc / file_assoc のキー詳細 | `yklibpy.AppConfig` の枠に `req_of_file_and_dir` の論理名を載せる | 独自キー体系 |

## 1. 概要

プロジェクト固有定義（定数、固定文字列、既定値、ファイル・ディレクトリの関連付け）を一元管理する。

利用者: `Notebooklmclix`、各 Command、Dir/File クラス。

責務外: 実ファイル I/O（`AppStore` に委譲）、サブコマンド処理。

## 2. フレームワーク上の位置付け

必須ロール `AppConfigx`。`yklibpy.AppConfig` のプロジェクト拡張として位置付ける。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.AppConfig` | 継承または参照 | 共通定数・関連付け枠 |
| `req_of_file_and_dir` / `req_of_terms` | 参照（要求） | パス・用語 |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `PROG_NAME` | クラス定数 | `str` | `notebooklmclix` | プロジェクト名／保存階層名 | 不可 |
| `CONFIG_FILE_NAME` | クラス定数 | `str` | `config.yaml` | コンフィグファイル名（`<excl_file>`） | 不可 |
| `NLM_PY_CMD` | クラス定数 | `list[str]` | `uv tool run --from notebooklm-py notebooklm` 相当 | NLM_PY 起動コマンド | 不可 |
| `file_assoc` / `directory_assoc` | クラス変数 | 入れ子辞書 | `AppConfig` 枠＋本プロジェクト定義 | 関連付け | 可変（共有） |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `get_config_dir` | クラスメソッド | OS 別コンフィグディレクトリを返す |
| `get_user_dir` | クラスメソッド | OS 別ユーザディレクトリを返す |

## 6. 公開メソッド仕様

### 6.1 `get_config_dir`

**シグネチャ**: `get_config_dir() -> Path`（クラスメソッド）

処理: Windows は `%APPDATA%/notebooklmclix/`、Unix 系は `~/.config/notebooklmclix/` を返す。

### 6.2 `get_user_dir`

**シグネチャ**: `get_user_dir(user: str) -> Path`（クラスメソッド）

処理: Windows は `%LOCALAPPDATA%/notebooklmclix/<user>/`、Unix 系は `~/.local/share/notebooklmclix/<user>/` を返す。

## 7. 入出力・永続化

直接のファイル I/O は行わない。`config.yaml` は File クラス化せず `AppStore` 経由。

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| プロジェクト設定 | `src/notebooklmclix/appconfigx.py` |
