# 外部仕様書 — `OriginalStore` クラス

**完全修飾名**: `notebooklmclix.originalstore.OriginalStore`  
**種別**: 通常クラス

本書は `docs/req/detail_9` の [req_of_file_and_dir.md](../../req/detail_9/req_of_file_and_dir.md)、[req_of_sub_command.md](../../req/detail_9/req_of_sub_command.md)、[req_inner_arch.md](../../req/detail_9/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| 正本の単位 | ID ごと・成果物種別ディレクトリごとに世代ファイルを追加する | ID ごとに固定ファイルを上書きする |
| 最新判定 | 成果物種別ディレクトリ内の最大 WorkspaceID | 更新日時 |

## 1. 概要

正本ストアを調停する。Notebook / Source の正本未所持判定と、取得済み成果物の世代ファイル追加を行う。世代ファイルは `<WorkspaceID>.yml` であり、追加のみで、既存世代を上書き・削除しない。責務外: NLM 呼び出し、観察 Workspace への書込、計画 YAML 作成。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_9/req_inner_arch.md)
- **必須責務**: 手順 3 の正本未所持判定、手順 8–9 の正本書込、手順 11 で正本を消さないこと
- **基底クラス**: なし
- **依存クラス**: `Store`、`StoreNotebooks`、`StoreNotebook`、`NotebookMetadata`、`NotebookSummary`、`StoreSources`、`StoreSource`、`SourceFulltext`、`SourceContent`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `Store` | 合成 | `<ユーザディレクトリ>/store/` の基点 |
| `StoreNotebooks` / `StoreNotebook` | 合成 | `store/notebooks/<notebook_id>/` の作成 |
| `NotebookMetadata` / `NotebookSummary` | 合成 | Notebook 成果物種別ディレクトリと世代ファイル操作 |
| `StoreSources` / `StoreSource` | 合成 | `store/sources/<source_id>/` の作成 |
| `SourceFulltext` / `SourceContent` | 合成 | Source 成果物種別ディレクトリと世代ファイル操作 |
| `Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 意味 | 変更可否 |
|---|---|---|---|---|
| `user` | インスタンス属性 | `str` | `<ユーザ>` | 生成後は不可 |
| `store` | インスタンス属性 | `Store` | 正本ストアディレクトリ | 生成後は不可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | 正本ストアの基点を保持する |
| `ensure` | インスタンス | `store/`、`notebooks/`、`sources/` を作る |
| `notebook_held` | インスタンス | Notebook メタデータと要約の最新世代が存在するか返す |
| `source_held` | インスタンス | Source フルテキストと内容の最新世代が存在するか返す |
| `read_notebook_latest` | インスタンス | Notebook の最新メタデータ・要約を読む |
| `read_source_latest` | インスタンス | Source の最新フルテキスト・内容を読む |
| `write_notebook` | インスタンス | WorkspaceID の Notebook 世代ファイルを追加する |
| `write_source` | インスタンス | WorkspaceID の Source 世代ファイルを追加する |

## 6. 公開メソッド仕様

### 6.1 `__init__`

- **シグネチャ**: `__init__(self, user: str) -> None`
- **前提条件**: `user` が空でないこと
- **処理**: `<ユーザディレクトリ>/store/` を基点に、正本 Notebook / Source トップディレクトリを扱う準備をする。作成は `ensure` に委ねる
- **例外・エラー**: `user` が空なら `ValueError`

### 6.2 `ensure`

- **シグネチャ**: `ensure(self) -> None`
- **処理**: `store/`、`store/notebooks/`、`store/sources/` を作成する。既存なら何もしない
- **状態変化・副作用**: ディレクトリを作り得る
- **例外・エラー**: 権限不足等は `OSError`

### 6.3 `notebook_held`

- **シグネチャ**: `notebook_held(self, notebook_id: str) -> bool`
- **戻り値**: `notebook_metadata/` と `notebook_summary/` の両方に最新世代が存在するとき `True`
- **処理**: `NotebookMetadata.latest_workspace_id()` と `NotebookSummary.latest_workspace_id()` がどちらも `None` でないことを確認する。固定ファイルの有無では判定しない
- **例外・エラー**: 不正な ID は `ValueError`

### 6.4 `source_held`

- **シグネチャ**: `source_held(self, source_id: str) -> bool`
- **戻り値**: `source_fulltext/` と `source_content/` の両方に最新世代が存在するとき `True`
- **処理**: `SourceFulltext.latest_workspace_id()` と `SourceContent.latest_workspace_id()` がどちらも `None` でないことを確認する
- **例外・エラー**: 不正な ID は `ValueError`

### 6.5 `read_notebook_latest`

- **シグネチャ**: `read_notebook_latest(self, notebook_id: str) -> tuple[dict | list | None, dict | list | None]`
- **戻り値**: `(metadata, summary)`。それぞれの成果物種別ディレクトリの最新世代を読む。存在しなければ `None`
- **用途**: Planner が変更キー比較に使える正本側の最新内容を取得する

### 6.6 `read_source_latest`

- **シグネチャ**: `read_source_latest(self, source_id: str) -> tuple[dict | list | None, dict | list | None]`
- **戻り値**: `(fulltext, content)`。それぞれの成果物種別ディレクトリの最新世代を読む。存在しなければ `None`
- **用途**: Planner が Source の属性変化または未所持判定に使える最新内容を取得する

### 6.7 `write_notebook`

- **シグネチャ**: `write_notebook(self, notebook_id: str, workspace_id: str, metadata: dict | list, summary: dict | list) -> None`
- **処理**: `store/notebooks/<notebook_id>/notebook_metadata/<WorkspaceID>.yml` と `store/notebooks/<notebook_id>/notebook_summary/<WorkspaceID>.yml` を追加する。内部では `NotebookMetadata.append_generation(workspace_id, metadata)` と `NotebookSummary.append_generation(workspace_id, summary)` を使う
- **不変条件**: 既存の世代ファイルは上書きも削除もしない。複製ディレクトリは作らない
- **例外・エラー**: 同じ WorkspaceID の世代ファイルが既に存在する場合は `FileExistsError`。書込失敗は `OSError`

### 6.8 `write_source`

- **シグネチャ**: `write_source(self, source_id: str, workspace_id: str, fulltext: dict | list, content: dict | list) -> None`
- **処理**: `store/sources/<source_id>/source_fulltext/<WorkspaceID>.yml` と `store/sources/<source_id>/source_content/<WorkspaceID>.yml` を追加する。内部では `SourceFulltext.append_generation(workspace_id, fulltext)` と `SourceContent.append_generation(workspace_id, content)` を使う
- **不変条件**: 既存の世代ファイルは上書きも削除もしない
- **例外・エラー**: 同じ WorkspaceID の世代ファイルが既に存在する場合は `FileExistsError`。書込失敗は `OSError`

## 7. 入出力・永続化

- Notebook 正本: `store/notebooks/<notebook_id>/notebook_metadata/<WorkspaceID>.yml`、`store/notebooks/<notebook_id>/notebook_summary/<WorkspaceID>.yml`
- Source 正本: `store/sources/<source_id>/source_fulltext/<WorkspaceID>.yml`、`store/sources/<source_id>/source_content/<WorkspaceID>.yml`
- 最新世代: 各成果物種別ディレクトリ内で数値として最大の WorkspaceID
- Workspace へ成果物の実体はコピーしない

## 9. 不変条件・状態遷移

- 正本は ID ごと・成果物種別ごとに 1 箇所だけ持つ
- 世代ファイルは追加のみで、上書きも削除もしない
- `notebook_held` / `source_held` は最新世代の存在で判定する
- 手順 11 で Notebook / Source が消えても、正本の既存世代は消さない

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 正本管理 | `notebooklmclix.originalstore.OriginalStore` |
