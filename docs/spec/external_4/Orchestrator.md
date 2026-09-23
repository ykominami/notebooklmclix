# 外部仕様書 — `Orchestrator` クラス

**完全修飾名**: `notebooklmclix.orchestrator.Orchestrator`
**種別**: 通常クラス

本書は `docs/req/detail_4` の [req_of_sub_command.md](../../req/detail_4/req_of_sub_command.md) と [req_inner_arch.md](../../req/detail_4/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| 入口 | `run(limit)` | `execute` |

## 1. 概要

`fetch` の手順 1–12 の順序を制御し、他クラスへ移譲する。終了コード `0` / `10` / `20` を決める。責務外: NLM 呼び出し、正本・観察の直接 I/O、CLI 解析。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_4/req_inner_arch.md)
- **必須責務**: 手順 1–12 の順序制御と終了コード決定
- **基底クラス**: なし
- **依存クラス**: `WorkspaceManager`、`Planner`、`Fetcher`、`OriginalStore`、`Notebooklmclix`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `WorkspaceManager` | 合成 | 手順 1, 2（一時一覧書込）, 5, 10, 11, 12（確定一覧） |
| `Planner` | 合成 | 手順 3, 7、計画 YAML |
| `Fetcher` | 合成 | 手順 2（`list`）, 6, 8, 9, 12（再 `list`） |
| `OriginalStore` | 合成 | 手順 3 の未所持判定、手順 8–9 の正本書込、手順 11 で正本は消さない |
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
  2. `Fetcher.list_notebooks()` で現在の Notebook 集合を取る。個別 Workspace を作ったあとに `WorkspaceManager.write_list_temp()` で取得前結果を観察の一時一覧へ書く
  3. `Planner.make_candidates()` で直前スナップショットと比較する（新規、`modified_at` 変化、正本未所持、所属の変化）。正本未所持は `OriginalStore` の結果を使う
  4. WorkspaceID が 1 より大きく、取得候補 0 かつ削除 0 なら個別Workspaceを作らず `0`
  5. `WorkspaceManager.create()` で観察用ディレクトリと計画置き場を作る。作ったときは Workspace記録に残す
  6. 計画中の Notebook を一覧順に `Fetcher.source_list()` する。失敗は空扱いにせず `warning` として継続する。所属の正は `source list`
  7. `Planner.apply_limit()` で未所持または変更検知済み Source を先頭 N 件にする。残りは次実行へ残す。`Planner.write_plans()` で計画 YAML を書く
  8. 残した Notebook について、`OriginalStore` と `Planner` の結果を見て、正本が無いか変更キーが変わっているときだけ `Fetcher.metadata` / `Fetcher.summary` と `OriginalStore.write_notebook` を行う。未変化なら呼ばない
  9. 対象 Source について、同様に未変化なら呼ばない。変化時だけ `Fetcher.fulltext` / `Fetcher.get` と `OriginalStore.write_source` を行う
  10. `WorkspaceManager.write_snapshot()` に一覧・所属・計画・進捗だけを書く。成果物を Workspace へコピーしない
  11. `WorkspaceManager` が消えた Notebook / Source を観察の所属・リレーションから外す。`OriginalStore` は正本を消さない
  12. `Fetcher.list_notebooks()` で再 `list` し、`WorkspaceManager.write_notebook_list()` で観察の Notebook 一覧を確定する。失敗時は取得前の `list` を書く
- **例外・エラー**: 取得中の失敗は `error` し `20`。`source list` 個別失敗は `warning` で継続し、それだけでは `20` にしない。NLM と正本・観察の直接 I/O は持たない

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
