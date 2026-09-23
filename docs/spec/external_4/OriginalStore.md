# 外部仕様書 — `OriginalStore` クラス

**完全修飾名**: `notebooklmclix.originalstore.OriginalStore`
**種別**: 通常クラス

本書は `docs/req/detail_4` の領域別定義と [req_inner_arch.md](../../req/detail_4/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| `Store` との関係 | Dir クラス `Store` はパス枠。本クラスが正本操作を調停する | `Store` を廃止して本クラスのみ |

## 1. 概要

正本ディレクトリの管理を行う。未所持判定と、ID 単位 1 箇所への成果物書込。責務外: リモート取得、観察 Workspace。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_4/req_inner_arch.md)
- **必須責務**: 手順 3 の正本未所持判定、手順 8–9 の正本書込、手順 11 で正本は消さない
- **基底クラス**: なし
- **依存クラス**: `Store`、`StoreNotebooks`、`StoreNotebook`、`StoreSources`、`StoreSource`、正本 File クラス

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `Store` および配下 Dir | 合成 | `store/notebooks/<id>` / `store/sources/<id>` |
| `NotebookMetadata` / `NotebookSummary` | 参照 | 正本 Notebook |
| `SourceFulltext` / `SourceContent` | 参照 | 正本 Source |
| `Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 意味 |
|---|---|---|---|
| `user` | インスタンス属性 | `str` | `<ユーザ>` |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | 正本パスを組み立て、親を `mkdir` する用意をする |
| `ensure` | インスタンス | `store/` と `notebooks/` / `sources/` を作る |
| `notebook_held` | インスタンス | 手順 3。メタデータと要約が両方あるか |
| `source_held` | インスタンス | 手順 3。フルテキストと内容が両方あるか |
| `write_notebook` | インスタンス | 手順 8。同一 ID の正本を上書きする |
| `write_source` | インスタンス | 手順 9。同一 ID の正本を上書きする |

## 6. 公開メソッド仕様

### 6.1 `__init__` / `ensure`

- **シグネチャ**: `__init__(self, user: str) -> None` / `ensure(self) -> None`
- **処理**: `<ユーザディレクトリ>/store/` 配下を用意する。複製ディレクトリは作らない

### 6.2 `notebook_held` / `source_held`

- **シグネチャ**: `notebook_held(self, notebook_id: str) -> bool` / `source_held(self, source_id: str) -> bool`
- **戻り値**: 当該 ID の成果物 2 ファイルが通常ファイルとして存在するとき `True`

### 6.3 `write_notebook`

- **シグネチャ**: `write_notebook(self, notebook_id: str, metadata: dict \| list, summary: dict \| list) -> None`
- **処理**: `store/notebooks/<notebook_id>/` を `mkdir` し、各 1 ファイルを UTF-8 YAML で上書きする。同一 ID の場所を上書きし、複製ディレクトリは作らない
- **例外・エラー**: `OSError`

### 6.4 `write_source`

- **シグネチャ**: `write_source(self, source_id: str, fulltext: dict \| list, content: dict \| list) -> None`
- **処理**: `store/sources/<source_id>/` へ同様に書く。手順 11 でも正本は消さない

## 7. 入出力・永続化

- 正本: `store/notebooks/<notebook_id>/`、`store/sources/<source_id>/`
- Workspace へはコピーしない

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 正本管理 | `notebooklmclix.originalstore.OriginalStore` |
