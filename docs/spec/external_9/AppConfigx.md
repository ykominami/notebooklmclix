# 外部仕様書 — `AppConfigx` クラス

**完全修飾名**: `notebooklmclix.appconfigx.AppConfigx`
**種別**: 通常クラス

本書は `docs/req/detail_9` の領域別定義、`forward-gen-cli-external-spec` のクラスフレームワーク規則、および `yklibpy` の `AppConfig` 契約に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| モジュール名 | `appconfigx` | `config` |
| `PROG_NAME` | `PROJECT_NAME` と同じ `"notebooklmclix"` | 別文字列 |

## 1. 概要

プロジェクト固有の定数、固定文字列、既定値、ファイル・ディレクトリの関連付けを一元管理する。責務外: サブコマンド処理、ファイル入出力の実行、CLI 解析。

## 2. フレームワーク上の位置付け

- **命名根拠**: フレームワーク必須クラス `AppConfigx`
- **必須責務**: 定数・既定値・関連付けの保持
- **基底クラス**: `yklibpy.config.appconfig.AppConfig`
- **依存クラス**: なし

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.config.appconfig.AppConfig` | 継承 | ファイル種別・関連付け辞書の既定構造 |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値 / 値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `PROJECT_NAME` | 定数 | `str` | `"notebooklmclix"` | `<プロジェクト名>` | 不可 |
| `PROG_NAME` | 定数 | `str` | `"notebooklmclix"` | `AppStore` の `prog_name` | 不可 |
| `CONFIG_FILE_NAME` | 定数 | `str` | `"config.yaml"` | `<コンフィグファイル>` | 不可 |
| `CONFIG_KEY_USER` | 定数 | `str` | `"user"` | コンフィグのキー | 不可 |
| `NLM_PY_COMMAND` | 定数 | `list[str]` | `["uv", "tool", "run", "--from", "notebooklm-py", "notebooklm"]` | `<NLM_PYコマンド>` | 不可 |
| `DIR_STORE` | 定数 | `str` | `"store"` | `<正本ストアディレクトリ>` | 不可 |
| `DIR_WORKSPACES` | 定数 | `str` | `"workspaces"` | `<Workspaceトップディレクトリ>` | 不可 |
| `DIR_PLANS` | 定数 | `str` | `"plans"` | `<取得計画>` | 不可 |
| `DIR_NOTEBOOKS` | 定数 | `str` | `"notebooks"` | 観察用および正本 `store/notebooks/` | 不可 |
| `DIR_SOURCES` | 定数 | `str` | `"sources"` | 観察用および正本 `store/sources/` | 不可 |
| `DIR_NOTEBOOK_METADATA` | 定数 | `str` | `"notebook_metadata"` | `<Notebookメタデータディレクトリ>` | 不可 |
| `DIR_NOTEBOOK_SUMMARY` | 定数 | `str` | `"notebook_summary"` | `<Notebook要約ディレクトリ>` | 不可 |
| `DIR_SOURCE_FULLTEXT` | 定数 | `str` | `"source_fulltext"` | `<Sourceフルテキストディレクトリ>` | 不可 |
| `DIR_SOURCE_CONTENT` | 定数 | `str` | `"source_content"` | `<Source内容ディレクトリ>` | 不可 |
| `FILE_WORKSPACES` | 定数 | `str` | `"workspaces.yml"` | `<Workspace記録>` | 不可 |
| `GENERATION_EXT` | 定数 | `str` | `".yml"` | 世代ファイル拡張子 | 不可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `get_file_type` | クラスメソッド | 継承。拡張子から内部ファイル種別を返す |
| `generation_filename` | 静的メソッド | WorkspaceID から世代ファイル名を返す |

## 6. 公開メソッド仕様

### 6.1 `get_file_type`

- **シグネチャ**: `get_file_type(cls, file_path: str | None) -> str | None`
- **種別**: クラスメソッド（`AppConfig` から継承）
- **前提条件**: なし
- **引数**: `file_path` — 判定対象パス。`None` 可
- **戻り値**: `"YAML"` / `"JSON"` / `"TOML"`、または `None`
- **処理**: `.yml` / `.yaml` は YAML と判定する
- **状態変化・副作用**: なし
- **例外・エラー**: なし

### 6.2 `generation_filename`

- **シグネチャ**: `generation_filename(workspace_id: str) -> str`
- **種別**: 静的メソッド
- **前提条件**: `workspace_id` はゼロ埋めしない十進文字列（`1`, `2`, …）
- **戻り値**: `"<WorkspaceID>.yml"`
- **処理**: `workspace_id + GENERATION_EXT`
- **例外・エラー**: なし

## 本仕様書で定義する事項

| 項目 | 決定内容 |
|---|---|
| 正本と観察の分離 | 成果物は `store/` 配下の成果物種別ディレクトリ。Workspace は観察のみ |
| 世代ファイル | 追加のみ。最新は WorkspaceID 最大のファイル |
| `config.yaml` | `excl_file` のためファイル処理クラスは置かない |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 定数 | `notebooklmclix.appconfigx.AppConfigx` |
