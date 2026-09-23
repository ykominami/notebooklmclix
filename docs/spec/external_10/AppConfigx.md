# 外部仕様書 — `AppConfigx` クラス

**完全修飾名**: `notebooklmclix.appconfigx.AppConfigx`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_terms.md](../detail_10/req_of_terms.md)、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、および `yklibpy` の `AppConfig` 外部仕様に基づく。現行アプリ実装は根拠としない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|------|------------|----------|
| `file_type_dict` の `.yml` | `FILE_TYPE_YAML` の拡張子を `.yml` とし、コンフィグのみ `.yaml` を `BASE_NAME_CONFIG` 側で保持する | `.yaml` を標準とし `file_synonym_dict` で `.yml` を同一視する |

## 1. 概要

プロジェクト固有定義（定数、固定文字列、既定値、ファイル・ディレクトリの関連付け）を一元管理する。

利用者: `Notebooklmclix`、`Clix`、各 `Command*`、各ファイル／ディレクトリ処理クラス。

責務外: ファイルの読み書き、リモート操作、サブコマンドの進行管理。

## 2. フレームワーク上の位置付け

クラス名はフレームワークの `AppConfigx` 固定である。必須責務はプロジェクト固有定義の一元管理。基底クラスは `yklibpy.config.appconfig.AppConfig`。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `yklibpy.config.appconfig.AppConfig` | 継承 | ファイル種別定数、`KIND_*`、関連付け辞書の既定構造 |
| 各 `<FilePascalCase>` / `<DirPascalCase>` | 参照される | パス要素・ファイル名の正本 |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|------|------|----|------------------|------|----------|
| `PROJECT_NAME` | クラス定数 | `str` | `"notebooklmclix"` | プロジェクト名。保存先階層とコンフィグディレクトリ名に用いる | 不可 |
| `COMMAND_NAME` | クラス定数 | `str` | `"notebooklmclix"` | コマンド名 | 不可 |
| `CONFIG_KEY_USER` | クラス定数 | `str` | `"user"` | コンフィグファイルのキー | 不可 |
| `CONFIG_FILE_NAME` | クラス定数 | `str` | `"config.yaml"` | コンフィグファイル名（`<excl_file>` のため対応クラスは作らない） | 不可 |
| `WORKSPACES_FILE_NAME` | クラス定数 | `str` | `"workspaces.yml"` | Workspace記録 | 不可 |
| `NLM_PY` | クラス定数 | `list[str]` | `["uv", "tool", "run", "--from", "notebooklm-py", "notebooklm"]` | NLM_PY コマンド | 不可 |
| `YAML_ENCODING` | クラス定数 | `str` | `"utf-8"` | YAML の文字符号化（BOM 無し） | 不可 |
| `STORE_DIR_NAME` | クラス定数 | `str` | `"store"` | 正本ストア | 不可 |
| `WORKSPACES_DIR_NAME` | クラス定数 | `str` | `"workspaces"` | Workspaceトップ | 不可 |
| `NOTEBOOKS_DIR_NAME` | クラス定数 | `str` | `"notebooks"` | Notebook トップ（正本・観察とも同名） | 不可 |
| `SOURCES_DIR_NAME` | クラス定数 | `str` | `"sources"` | Source トップ（正本・観察とも同名） | 不可 |
| `NOTEBOOK_METADATA_DIR_NAME` | クラス定数 | `str` | `"notebook_metadata"` | Notebookメタデータディレクトリ | 不可 |
| `NOTEBOOK_SUMMARY_DIR_NAME` | クラス定数 | `str` | `"notebook_summary"` | Notebook要約ディレクトリ | 不可 |
| `SOURCE_FULLTEXT_DIR_NAME` | クラス定数 | `str` | `"source_fulltext"` | Sourceフルテキストディレクトリ | 不可 |
| `SOURCE_CONTENT_DIR_NAME` | クラス定数 | `str` | `"source_content"` | Source内容ディレクトリ | 不可 |
| `PLANS_DIR_NAME` | クラス定数 | `str` | `"plans"` | 計画 | 不可 |
| `REPORTS_DIR_NAME` | クラス定数 | `str` | `"reports"` | 報告 | 不可 |
| `NOTEBOOK_CANDIDATES_FILE_NAME` | クラス定数 | `str` | `"notebook_candidates.yml"` | Notebook取得候補 | 不可 |
| `NOTEBOOK_CANDIDATES_UPDATED_FILE_NAME` | クラス定数 | `str` | `"notebook_candidates_updated.yml"` | Notebook取得候補更新済 | 不可 |
| `NOTEBOOK_PLAN_FILE_NAME` | クラス定数 | `str` | `"notebook_plan.yml"` | Notebook取得計画 | 不可 |
| `NOTEBOOK_PROGRESS_FILE_NAME` | クラス定数 | `str` | `"notebook_progress.yml"` | Notebook取得実行結果 | 不可 |
| `SOURCE_CANDIDATES_FILE_NAME` | クラス定数 | `str` | `"source_candidates.yml"` | Source取得候補 | 不可 |
| `SOURCE_CANDIDATES_UPDATED_FILE_NAME` | クラス定数 | `str` | `"source_candidates_updated.yml"` | Source取得候補更新済 | 不可 |
| `SOURCE_PLAN_FILE_NAME` | クラス定数 | `str` | `"source_plan.yml"` | Source取得計画 | 不可 |
| `SOURCE_PROGRESS_FILE_NAME` | クラス定数 | `str` | `"source_progress.yml"` | Source取得実行結果 | 不可 |
| `NOTEBOOK_LIST_FILE_NAME` | クラス定数 | `str` | `"notebook_list.yml"` | Notebook一覧 | 不可 |
| `NOTEBOOK_LIST_TEMP_FILE_NAME` | クラス定数 | `str` | `"notebook_list_temp.yml"` | Notebook一覧一時 | 不可 |
| `NOTEBOOK_RELATION_FILE_NAME` | クラス定数 | `str` | `"notebook_relation.yml"` | Notebookリレーション | 不可 |
| `SOURCE_LIST_FILE_NAME` | クラス定数 | `str` | `"source_list.yml"` | Source一覧 | 不可 |
| `SOURCE_LIST_TEMP_FILE_NAME` | クラス定数 | `str` | `"source_list_temp.yml"` | Source一覧一時 | 不可 |
| `PLAN_REPORT_FILE_NAME` | クラス定数 | `str` | `"plan_report.yml"` | 計画報告 | 不可 |
| `EXECUTION_REPORT_FILE_NAME` | クラス定数 | `str` | `"execution_report.yml"` | 実行報告 | 不可 |
| `STATISTICS_FILE_NAME` | クラス定数 | `str` | `"statistics.yml"` | 統計情報 | 不可 |
| `NOTEBOOK_FETCHED_FILE_NAME` | クラス定数 | `str` | `"notebook_fetched.yml"` | 取得済Notebookメタデータ報告 | 不可 |
| `NOTEBOOK_UNFETCHED_FILE_NAME` | クラス定数 | `str` | `"notebook_unfetched.yml"` | 未取得Notebookメタデータ報告 | 不可 |
| `SOURCE_FETCHED_FILE_NAME` | クラス定数 | `str` | `"source_fetched.yml"` | 取得済Sourceメタデータ報告 | 不可 |
| `SOURCE_UNFETCHED_FILE_NAME` | クラス定数 | `str` | `"source_unfetched.yml"` | 未取得Sourceメタデータ報告 | 不可 |
| `GENERATION_FILE_EXT` | クラス定数 | `str` | `".yml"` | 世代ファイルの拡張子 | 不可 |
| `file_type_dict` | クラス変数 | `dict[str, str]` | 親の既定を継承し、YAML 拡張子を `.yml` とする | ファイル種別と拡張子 | 可変（共有） |
| `file_assoc` | クラス変数 | 入れ子辞書 | `KIND_CONFIG` / `config` のみ（`config.yaml`） | `AppStore` がコンフィグパス解決に使う | 可変（共有） |
| `directory_assoc` | クラス変数 | 入れ子辞書 | コンフィグディレクトリとユーザディレクトリ（DB ルート） | `AppStore` がディレクトリ準備に使う | 可変（共有） |

`config.yaml` に対応する `<FilePascalCase>` クラスは作らない。本定数と `AppStore` のみが当該ファイルを扱う。

内部 YAML キー構造は実装で定めてよい。失われてはならない情報は [req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md) 第 6 章を正とする。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `get_file_type` | クラスメソッド（継承） | 拡張子から内部ファイル種別名を返す |

親 `AppConfig.get_file_type` をオーバーライドしない。本クラスが新規に宣言する公開メソッドはない。

## 7. 入出力・永続化

本クラスは I/O を行わない。パス要素の正本である。

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| プロジェクト固有定数 | `notebooklmclix.appconfigx` |

## 本仕様書で定義する事項

- YAML 観察・正本・報告の拡張子を `.yml` とし、`FILE_TYPE_YAML` に対応付ける
- `config.yaml` は `<excl_file>` のためファイル処理クラスを作らず、`AppStore` と本定数のみが扱う
- 内部 YAML キー名は実装定義とし、第 6 章相当の情報保持を契約とする
