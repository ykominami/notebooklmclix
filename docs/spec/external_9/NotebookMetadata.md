# 外部仕様書 — `NotebookMetadata` クラス

**完全修飾名**: `notebooklmclix.notebookmetadata.NotebookMetadata`  
**種別**: ディレクトリクラス

本書は `docs/req/detail_9` の [req_of_file_and_dir.md](../../req/detail_9/req_of_file_and_dir.md) と [req_of_terms.md](../../req/detail_9/req_of_terms.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| モジュール名 | クラス名の小文字 `notebookmetadata` | パッケージ分割 |
| 扱う対象 | `notebook_metadata/` ディレクトリ | `notebook_metadata.yml` 固定ファイル |
| 最新世代 | 数値最大の `<WorkspaceID>.yml` | 更新日時 |

## 1. 概要

Notebook メタデータの成果物種別ディレクトリ `notebook_metadata/` を扱う。配下には世代ファイル `<WorkspaceID>.yml` を追加する。世代ファイルは追加のみで、既存ファイルを上書き・削除しない。責務外: NLM 取得、Notebook 要約、正本全体の調停。

## 2. フレームワーク上の位置付け

- **命名根拠**: 成果物種別ディレクトリ名の PascalCase
- **必須責務**: パス保持、存在確認、作成、最新世代判定、世代存在確認、最新読取、世代追加
- **基底クラス**: なし
- **依存クラス**: `StoreNotebook`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `pathlib.Path` | 合成 | ディレクトリパスと世代ファイルパスの組立 |
| `StoreNotebook` | 参照 | 親ディレクトリ `store/notebooks/<notebook_id>/` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値 / 値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `DIRNAME` | 定数 | `str` | `notebook_metadata` | 成果物種別ディレクトリ名 | 不可 |
| `path` | インスタンス属性 | `Path` | コンストラクタ引数 | `notebook_metadata/` の絶対パス | 生成後は不可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | ディレクトリパスを保持する |
| `exists` | インスタンス | ディレクトリの存在を返す |
| `mkdir` | インスタンス | ディレクトリを作成する |
| `latest_workspace_id` | インスタンス | 最新世代の WorkspaceID を返す |
| `has_generation` | インスタンス | 指定 WorkspaceID の世代ファイル有無を返す |
| `read_latest` | インスタンス | 最新世代ファイルを構造化して返す |
| `append_generation` | インスタンス | 指定 WorkspaceID の世代ファイルを追加する |

## 6. 公開メソッド仕様

### 6.1 `__init__`

- **シグネチャ**: `__init__(self, path: Path) -> None`
- **前提条件**: `path` が `None` でないこと
- **引数**: `path` — `store/notebooks/<notebook_id>/notebook_metadata/`
- **処理**: `self.path` を保持する。ディレクトリ作成はしない

### 6.2 `exists`

- **シグネチャ**: `exists(self) -> bool`
- **戻り値**: `path` がディレクトリとして存在するとき `True`
- **処理**: `Path.is_dir()`

### 6.3 `mkdir`

- **シグネチャ**: `mkdir(self) -> None`
- **処理**: 親を含めて `notebook_metadata/` を作成する。既存なら何もしない
- **例外・エラー**: 権限不足等は `OSError`

### 6.4 `latest_workspace_id`

- **シグネチャ**: `latest_workspace_id(self) -> str | None`
- **戻り値**: `<WorkspaceID>.yml` のうち、数値として最大の WorkspaceID をゼロ埋めしない十進文字列で返す。世代ファイルが無ければ `None`
- **処理**: `*.yml` のファイル名 stem が 1 以上の整数であるものだけを世代候補にする

### 6.5 `has_generation`

- **シグネチャ**: `has_generation(self, workspace_id: str) -> bool`
- **戻り値**: `<workspace_id>.yml` が通常ファイルとして存在するとき `True`
- **例外・エラー**: `workspace_id` が 1 以上の十進文字列でなければ `ValueError`

### 6.6 `read_latest`

- **シグネチャ**: `read_latest(self) -> dict | list | None`
- **戻り値**: 最新世代の YAML をパースした `dict` または `list`。世代が無ければ `None`
- **処理**: `latest_workspace_id()` で対象を決め、UTF-8 YAML として読む。空文書は `None`
- **例外・エラー**: デコード失敗・YAML 構文不正・`dict` / `list` / `None` 以外は `ValueError(path)`

### 6.7 `append_generation`

- **シグネチャ**: `append_generation(self, workspace_id: str, data: dict | list) -> None`
- **処理**: `mkdir()` 後、`<workspace_id>.yml` を UTF-8 YAML で新規作成する。キー順は保持する
- **不変条件**: 既存の世代ファイルは上書きしない。削除もしない
- **例外・エラー**: 同じ世代が既にあれば `FileExistsError`。`workspace_id` が 1 以上の十進文字列でなければ `ValueError`。書込失敗は `OSError`

## 7. 入出力・永続化

- 配置: `store/notebooks/<notebook_id>/notebook_metadata/`
- 世代ファイル: `<WorkspaceID>.yml`
- フォーマット: Notebook メタデータの UTF-8 YAML
- 最新: WorkspaceID が最大の世代ファイル

## 9. 不変条件・状態遷移

- `path` はコンストラクタ後に変わらない
- `append_generation` は追加のみで、既存世代を上書き・削除しない
- `read_latest` は最新世代だけを読む
- `mkdir` 成功後は `exists()` が `True`

## 本仕様書で定義する事項

| 項目 | 決定内容 |
|---|---|
| 完全修飾名のモジュール | クラス名をすべて小文字にしたモジュール |
| I/O 契約 | 成果物種別ディレクトリ + 世代ファイル `<WorkspaceID>.yml` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| Notebook メタデータ世代ディレクトリ | `notebooklmclix.notebookmetadata.NotebookMetadata` |
