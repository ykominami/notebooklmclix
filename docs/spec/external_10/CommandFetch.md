# 外部仕様書 — `CommandFetch` クラス

**完全修飾名**: notebooklmclix.command_fetch.CommandFetch
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

`fetch` サブコマンドの入口。`--limit` / `--json` を受け取り `Orchestrator` へ渡し、結果を終了コードへ写す。手順 1–8 の本体は持たない。

## 2. フレームワーク上の位置付け

`CommandFetch`。`yklibpy.Command` のサブクラス。メソッドはクラス／静的のみ。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.Command` | 継承 | Command 枠 |
| `Orchestrator` | 委譲 | 手順 1–8 |
| `Notebooklmclix` / `AppStore` | 参照 | 前提（コンフィグ・user） |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `run` | クラスメソッド | オプションを受け Orchestrator を実行し終了コードを返す |

## 6. 公開メソッド仕様

### 6.1 `run`

**シグネチャ**: `run(limit: int | None, json_out: bool) -> int`（クラスメソッド）

前提: コンフィグが存在し `user` が設定済。不備なら処理せず `4`。

処理:

1. `--limit` が 1 未満または整数でない場合は用法エラー `2`（解析器側で検出済みなら再判定不要）。
2. `Orchestrator.run(limit, json_out)` を呼び、戻り終了コードを返す。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 前提不備 | 処理せず | `4` |
| 用法エラー | 解析／値不正 | `2` |
| Orchestrator 結果 | そのまま | `0` / `1` / `3` / `4` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| fetch 入口 | `src/notebooklmclix/command_fetch.py` |
