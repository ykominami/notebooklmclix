# 外部仕様書 — `Orchestrator` クラス

**完全修飾名**: `notebooklmclix.orchestrator.Orchestrator`
**種別**: 通常クラス

本書は `docs/req/detail_3` の [req_of_sub_command.md](../../req/detail_3/req_of_sub_command.md) と [req_inner_arch.md](../../req/detail_3/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| 入口 | `run(limit)` | `execute` |

## 1. 概要

`fetch` の手順 1–12 を順序どおり進め、他クラスへ処理を移譲する。責務外: NLM_PY の直接実行、正本ファイルの直接書込、CLI 解析。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_3/req_inner_arch.md)
- **必須責務**: ほかのクラスのメソッドを呼び出して処理を移譲する
- **基底クラス**: なし
- **依存クラス**: `WorkspaceManager`、`Planner`、`Fetcher`、`OriginalStore`、`Notebooklmclix`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `WorkspaceManager` | 合成 | Workspace 採番・作成・観察書込 |
| `Planner` | 合成 | 候補と比較、`--limit` |
| `Fetcher` | 合成 | リモート取得 |
| `OriginalStore` | 合成 | 正本の未所持判定と書込 |
| `Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値 / 値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `user` | インスタンス属性 | `str` | コンストラクタ引数 | `<ユーザ>` | 生成後は不可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | 委譲先を組み立てる |
| `run` | インスタンス | 手順 1–12 を実行する |

## 6. 公開メソッド仕様

### 6.1 `__init__`

- **シグネチャ**: `__init__(self, user: str) -> None`
- **前提条件**: `user` が空でないこと
- **処理**: `OriginalStore`、`Fetcher`、`WorkspaceManager`、`Planner` をこの `user` で構築する

### 6.2 `run`

- **シグネチャ**: `run(self, limit: int \| None) -> int`
- **引数**: `limit` — 1 以上、または省略（`None` は対象全件）
- **戻り値**: `0` / `10` / `20`
- **処理**:
  1. `WorkspaceManager.next_id()` で次の WorkspaceID を採番する
  2. `Fetcher.list_notebooks()` で現在の Notebook 集合を取る
  3. `Planner.make_candidates()` で直前スナップショットと比較する（新規、`modified_at` 変化、正本未所持、所属の変化）
  4. WorkspaceID が 1 より大きく、取得候補 0 かつ削除 0 なら個別Workspaceを作らず `0`
  5. `WorkspaceManager.create()` で観察用ディレクトリと計画置き場を作る。作ったときは Workspace記録に残す。取得前の `list` は一時一覧に書く
  6. 計画中の Notebook を一覧順に `Fetcher.source_list()` する。失敗は空扱いにせず `warning` として継続する。所属の正は `source list`
  7. `Planner.apply_limit()` で未所持または変更検知済み Source を先頭 N 件にする。残りは次実行へ残す
  8. 残した Notebook について、正本が無いか変更キーが変わっているときだけ `Fetcher.metadata` / `Fetcher.summary` と `OriginalStore.write_notebook` を行う。未変化なら呼ばない
  9. 対象 Source について、正本が無いか変化しているときだけ `Fetcher.fulltext` / `Fetcher.get` と `OriginalStore.write_source` を行う。未変化なら呼ばない
  10. `WorkspaceManager.write_snapshot()` に一覧・所属・計画・進捗だけを書く。成果物を Workspace へコピーしない
  11. 消えた Notebook / Source は観察の所属から外す。正本は消さない
  12. 再 `list` して観察の Notebook 一覧を確定する。失敗時は取得前の `list` を書く
- **例外・エラー**: 取得中の失敗は `error` し `20`。`source list` 個別失敗は `warning` で継続し、それだけでは `20` にしない

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| エラーなし、残候補なし | INFO | `0` |
| エラーなし、`--limit` 等で候補残 | INFO | `10` |
| 取得中の失敗 | ERROR | `20` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| fetch 順序 | `notebooklmclix.orchestrator.Orchestrator` |
