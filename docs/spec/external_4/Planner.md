# 外部仕様書 — `Planner` クラス

**完全修飾名**: `notebooklmclix.planner.Planner`
**種別**: 通常クラス

本書は `docs/req/detail_4` の領域別定義と [req_inner_arch.md](../../req/detail_4/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| 計画ファイル | `notebook_candidates.yml` 等を [[Plans]] 直下に置く | 計画ごとのサブディレクトリ |

## 1. 概要

取得すべき個別 Notebook / Source の候補を直前スナップショットと正本の有無から立て、`--limit` を適用し、計画 YAML を書く。責務外: リモート呼び出し、正本への成果物書込。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_4/req_inner_arch.md)
- **必須責務**: 手順 3, 7、計画 YAML 書込
- **基底クラス**: なし
- **依存クラス**: `OriginalStore`、計画 File クラス

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `OriginalStore` | 参照 | 正本未所持の判定 |
| 計画 File クラス | 参照 | 候補・更新済・計画の書込 |
| `Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

なし（`OriginalStore` をコンストラクタで受け取る）。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | `OriginalStore` を保持する |
| `make_candidates` | インスタンス | 手順 3。一覧比較から Notebook 候補と削除を返す |
| `expand_membership` | インスタンス | `source list` 結果から所属変化と Source 候補を足す |
| `apply_limit` | インスタンス | 手順 7。未所持・変化 Source の先頭 N 件と残 Notebook を決める |
| `write_plans` | インスタンス | 計画 YAML を書く |

## 6. 公開メソッド仕様

### 6.1 `make_candidates`

- **シグネチャ**: `make_candidates(self, listed: dict \| list, prev_list: dict \| list \| None) -> tuple[list[str], list[str]]`
- **戻り値**: `(notebook_candidate_ids, deleted_notebook_ids)`
- **処理**: 現行 `list` と直前一覧を `id` / `modified_at` で比較する。新規、`modified_at` 変化、正本未所持（`OriginalStore.notebook_held` が偽）、所属の変化を候補にする。直前にあって現行に無い ID は削除

### 6.2 `expand_membership`

- **シグネチャ**: `expand_membership(self, *, membership: dict[str, list[dict]], prev_path: Path \| None, prev_sources: dict \| list \| None, notebook_candidates: list[str]) -> list[dict]`
- **戻り値**: 未所持または属性変化した Source 行（`id` / `title` / `type` / `url` / `notebook_id`）
- **処理**: 所属の正は `source list`。`metadata.sources` は使わない。所属が変わった Notebook は候補へ足す。正本未所持は `OriginalStore.source_held` を使う

### 6.3 `apply_limit`

- **シグネチャ**: `apply_limit(self, source_candidates: list[dict], membership: dict[str, list[dict]], source_list_ok: dict[str, bool], limit: int \| None) -> tuple[list[dict], list[dict], set[str]]`
- **戻り値**: `(fetch_sources, remaining_sources, fetch_notebook_ids)`
- **処理**: `limit` が `None` なら Source 候補全件。制限時は先頭 N 件。取り切れなかった候補は残す。Notebook 対象はその N 件に 1 件以上寄与したもの、または `source list` が成功して空だったもの

### 6.4 `write_plans`

- **シグネチャ**: `write_plans(self, plans_path: Path, **payloads) -> None`
- **処理**: 候補・更新済・計画 YAML を `plans/` 直下へ書く

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 計画 | `notebooklmclix.planner.Planner` |
