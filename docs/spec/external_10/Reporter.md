# 外部仕様書 — `Reporter` クラス

**完全修飾名**: notebooklmclix.reporter.Reporter
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

報告の計算と出力。リモートは呼ばない。`--json` 時の標準出力は報告本体のみ。

## 2. フレームワーク上の位置付け

追加ドメインクラス。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `PlanReport` / `ExecutionReport` | 参照 | 報告 File |
| `Reports` | 参照 | 報告 Dir |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `write_plan_report` | クラスメソッド | 計画報告（stdout と YAML） |
| `write_execution_report` | クラスメソッド | 実行報告（予定 0 のとき比は無し） |
| `write_zero_plan_to_latest` | クラスメソッド | 変化なし早期終了時、最新確定 Workspace へ取得予定 0 の計画報告 |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 報告 | `src/notebooklmclix/reporter.py` |
