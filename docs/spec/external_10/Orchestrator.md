# 外部仕様書 — `Orchestrator` クラス

**完全修飾名**: notebooklmclix.orchestrator.Orchestrator
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

`fetch` の進行管理のみを行う。手順 1–8 の順序を制御し他クラスへ移譲する。NLM 呼び出しと正本・観察の直接 I/O は持たない。

## 2. フレームワーク上の位置付け

`<inner_arch>` 追加ドメインクラス。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `Fetcher` | 委譲 | NLM_PY |
| `WorkspaceManager` | 委譲 | Workspace I/O |
| `OriginalStore` | 委譲 | 正本判定・追記 |
| `Planner` | 委譲 | 候補・計画 |
| `Reporter` | 委譲 | 計画／実行報告 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `run` | クラスメソッド | 手順 1–8 を実行し終了コードを返す |

## 6. 公開メソッド仕様

### 6.1 `run`

**シグネチャ**: `run(limit: int | None, json_out: bool) -> int`（クラスメソッド）

処理（順序固定）:

1. `Fetcher` でログイン確認。
2. `WorkspaceManager` で採番・観察書込み、`Fetcher` で `list` / `source list`。
3. `OriginalStore` と `Planner` で候補抽出。
4. 候補または観察上の削除が無い（初回以外）場合: Workspace を確定せず ID も消費せず、最新確定 Workspace へ計画報告（取得予定 0）を書いて実行せず終了（終了コードは要求に従う）。
5. それ以外: `Planner` で計画、`Reporter` で計画報告、未変化でない項目のみ `Fetcher`＋`OriginalStore`＋進捗書込み、再 `list`、実行報告。
6. 終了コード: `0`（残候補なし）／`3`（残候補あり）／`1`（失敗。残候補同時なら `1`）／`4`（前提・NLM 実行不可等）。

## 10. エラー処理・終了コード

[[CommandFetch]] および `req_of_sub_command` 5 章に従う。

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 進行管理 | `src/notebooklmclix/orchestrator.py` |
