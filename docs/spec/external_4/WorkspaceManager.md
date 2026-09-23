# 外部仕様書 — `WorkspaceManager` クラス

**完全修飾名**: `notebooklmclix.workspacemanager.WorkspaceManager`
**種別**: 通常クラス

本書は `docs/req/detail_4` の領域別定義と [req_inner_arch.md](../../req/detail_4/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| Workspace記録 | `workspaces.yml` | `.yaml` |

## 1. 概要

個別 Workspace の採番、作成、観察ファイル（一覧・所属・計画置き場）の管理を行う。責務外: 計画立案、リモート取得、正本成果物の書込。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_4/req_inner_arch.md)
- **必須責務**: 手順 1, 2（一時一覧書込）, 5, 10, 11, 12（確定一覧）
- **基底クラス**: なし
- **依存クラス**: `UserDir`、`Workspaces`、`Workspace`、`WorkspacesFile`、`Plans`、`Notebooks`、`Sources`、`Notebook`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `UserDir` / `Workspaces` / `Workspace` | 合成 | パス |
| `WorkspacesFile` | 合成 | 記録 |
| `Plans` / `Notebooks` / `Sources` | 合成 | 観察ディレクトリ |
| File クラス（一覧・所属・計画） | 参照 | YAML の読取・書込 |
| `Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 意味 |
|---|---|---|---|
| `user` | インスタンス属性 | `str` | `<ユーザ>` |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | ユーザディレクトリ上の Workspace 枠を保持する |
| `next_id` | インスタンス | 手順 1。次の WorkspaceID を返す |
| `previous_path` | インスタンス | 直前 Workspace のパス、または `None` |
| `create` | インスタンス | 手順 5。個別Workspaceと観察ディレクトリを作り、記録する |
| `write_list_temp` | インスタンス | 手順 2。取得前の `list` を一時一覧へ書く |
| `write_snapshot` | インスタンス | 手順 10。一覧・所属・計画・進捗を書く（成果物は書かない） |
| `prune_gone` | インスタンス | 手順 11。消えた Notebook / Source を観察の所属・リレーションから外す |
| `write_notebook_list` | インスタンス | 手順 12。確定の Notebook 一覧を書く |

## 6. 公開メソッド仕様

### 6.1 `__init__`

- **シグネチャ**: `__init__(self, user: str) -> None`
- **処理**: `UserDir` と `Workspaces`、`WorkspacesFile` のパスを組み立てる。ディレクトリはまだ作らない

### 6.2 `next_id`

- **シグネチャ**: `next_id(self) -> int`
- **戻り値**: `workspaces.yml` の最大整数キー + 1。無ければ `1`

### 6.3 `previous_path`

- **シグネチャ**: `previous_path(self, workspace_id: int) -> Path \| None`
- **戻り値**: `workspace_id > 1` かつ `workspaces/<workspace_id - 1>` がディレクトリならそのパス。なければ `None`

### 6.4 `create`

- **シグネチャ**: `create(self, workspace_id: int) -> Workspace`
- **処理**: ユーザディレクトリ、`workspaces/`、`workspaces/<id>/`、`plans/`、`notebooks/`、`sources/` を `mkdir` する。`workspaces.yml` に当該 ID と作成時刻を残す
- **例外・エラー**: 失敗は `OSError`（呼び出し側は `20`）

### 6.5 `write_list_temp`

- **シグネチャ**: `write_list_temp(self, listed: dict \| list) -> None`
- **処理**: 取得前の `list` 結果を観察の一時一覧へ書く

### 6.6 `write_snapshot`

- **シグネチャ**: `write_snapshot(self, **payloads) -> None`
- **処理**: 一覧・所属・計画・進捗だけを書く。成果物（メタデータ・要約・フルテキスト・内容）を Workspace へコピーしない。手順 11 として消えた Notebook / Source は所属・リレーションに含めない

### 6.7 `prune_gone`

- **シグネチャ**: `prune_gone(self, membership: dict[str, list], observed_source_ids: set[str]) -> None`
- **処理**: 消えた Notebook / Source を観察の所属・リレーションから外す。正本は触らない

### 6.8 `write_notebook_list`

- **シグネチャ**: `write_notebook_list(self, listed: dict \| list) -> None`
- **処理**: 確定した Notebook 一覧を観察へ書く。再 `list` 失敗時は呼び出し側が渡す取得前の結果を書く

## 7. 入出力・永続化

- 観察: `workspaces/<WorkspaceID>/`
- 記録: `<ユーザディレクトリ>/workspaces.yml`

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| Workspace 管理 | `notebooklmclix.workspacemanager.WorkspaceManager` |
