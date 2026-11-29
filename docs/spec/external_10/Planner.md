# 外部仕様書 — `Planner` クラス

**完全修飾名**: notebooklmclix.planner.Planner
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

候補と計画を扱う。リモートは呼ばない。計画確定後は候補を参照しない。

## 2. フレームワーク上の位置付け

追加ドメインクラス。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `OriginalStore` | 参照 | 未所持／変化 |
| `NotebookCandidates` / `NotebookCandidatesUpdated` / `SourceCandidates` / `SourceCandidatesUpdated` | 参照 | 候補 File |
| `NotebookPlan` / `SourcePlan` | 参照 | 計画 File |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `write_candidates` | クラスメソッド | 未所持と変化を分けて候補 YAML を書く |
| `write_plans` | クラスメソッド | `--limit` を適用し計画 YAML を書く |

## 6. 公開メソッド仕様

### 6.1 `write_candidates`

`last_viewed_at` と `modified_at` が同一値の Notebook は変更と見なさない（正本未所持なら候補にする）。

### 6.2 `write_plans`

未所持または変化の Source を先頭 N 件。取り切れなかった候補は計画に載せない。制限下の Notebook 対象は、その N 件に 1 件以上寄与したもの、または `source list` 成功で空だったもの。

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 計画 | `src/notebooklmclix/planner.py` |
