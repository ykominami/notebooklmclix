# 外部仕様書 — `Planner` クラス

**完全修飾名**: `notebooklmclix.planner.Planner`  
**種別**: 通常クラス

本書は `docs/req/detail_9` の [req_of_sub_command.md](../../req/detail_9/req_of_sub_command.md)、[req_of_terms.md](../../req/detail_9/req_of_terms.md)、[req_inner_arch.md](../../req/detail_9/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| 計画ファイル | `plans/` 直下の既定 YAML | 計画種別ごとのサブディレクトリ |
| 閲覧のみ更新 | `last_viewed_at == modified_at` は変更扱いしない | 常に `modified_at` 変化として扱う |

## 1. 概要

取得候補と取得計画を作る。直前スナップショット、正本の最新世代の有無、Notebook / Source の変更キー、所属変化から候補を決め、`--limit` を適用する。責務外: NLM 呼び出し、正本への成果物書込、Workspace ディレクトリ作成。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_9/req_inner_arch.md)
- **必須責務**: 手順 3 の候補作成、手順 7 の `--limit` 適用、計画 YAML 書込
- **基底クラス**: なし
- **依存クラス**: `OriginalStore`、`NotebookCandidates`、`NotebookCandidatesUpdated`、`NotebookPlan`、`SourceCandidates`、`SourceCandidatesUpdated`、`SourcePlan`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `OriginalStore` | 参照 | 正本最新世代の有無を調べる |
| 計画 File クラス | 参照 | 候補・更新済・計画 YAML を書く |
| `Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 意味 | 変更可否 |
|---|---|---|---|---|
| `store` | インスタンス属性 | `OriginalStore` | 正本未所持判定の参照先 | 生成後は不可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | `OriginalStore` を保持する |
| `make_candidates` | インスタンス | 手順 3。Notebook 候補と削除 ID を返す |
| `expand_membership` | インスタンス | `source list` 結果から所属変化と Source 候補を作る |
| `apply_limit` | インスタンス | 手順 7。Source 候補に `--limit` を適用する |
| `write_plans` | インスタンス | 候補・更新済・計画 YAML を書く |

## 6. 公開メソッド仕様

### 6.1 `__init__`

- **シグネチャ**: `__init__(self, store: OriginalStore) -> None`
- **前提条件**: `store` が `None` でないこと
- **処理**: 正本未所持判定に使う `OriginalStore` を保持する

### 6.2 `make_candidates`

- **シグネチャ**: `make_candidates(self, listed: dict | list, prev_list: dict | list | None) -> tuple[list[dict], list[str]]`
- **戻り値**: `(notebook_candidates, deleted_notebook_ids)`
- **処理**: 現行 `list` と直前一覧を `id` / `modified_at` で比較する。新規、`modified_at` 変化、正本未所持、所属の変化を候補にする。直前にあって現行に無い ID は削除とする
- **閲覧のみ更新の扱い**: `last_viewed_at == modified_at` の Notebook は変更されたと見なさない。つまり `modified_at` が直前から変わっていても、この条件に該当すれば変更候補にはしない。ただし `OriginalStore.notebook_held(notebook_id)` が偽なら、正本未所持として候補にする
- **候補要素**: `id`、`reason`、必要に応じて `modified_at`、`last_viewed_at`、`held` を含める

### 6.3 `expand_membership`

- **シグネチャ**: `expand_membership(self, *, membership: dict[str, list[dict]], prev_membership: dict[str, list[dict]] | None, prev_sources: dict | list | None, notebook_candidates: list[dict]) -> list[dict]`
- **戻り値**: 未所持または属性変化した Source 候補のリスト
- **処理**: 所属の正は `source list` とする。`metadata.sources` は ID を持たないため根拠にしない。所属が変わった Notebook は Notebook 候補へ足す。Source は `id` / `title` / `type` / `url` 等の属性を直前スナップショットと比較し、未所持または変化したものを候補にする
- **正本未所持判定**: `OriginalStore.source_held(source_id)` が偽なら候補にする。これは `source_fulltext/` と `source_content/` の最新世代があるかを見る

### 6.4 `apply_limit`

- **シグネチャ**: `apply_limit(self, source_candidates: list[dict], membership: dict[str, list[dict]], source_list_ok: dict[str, bool], limit: int | None) -> tuple[list[dict], list[dict], set[str]]`
- **戻り値**: `(fetch_sources, remaining_sources, fetch_notebook_ids)`
- **処理**: `limit` が `None` なら Source 候補全件を対象にする。制限時は候補順の先頭 N 件を対象にし、取り切れなかった候補は `remaining_sources` に残す。Notebook 対象は、その N 件に 1 件以上寄与したもの、または `source list` が成功して空だったもの
- **終了コードへの影響**: `remaining_sources` が空でなければ、Orchestrator は残候補ありとして終了コード `10` を選べる

### 6.5 `write_plans`

- **シグネチャ**: `write_plans(self, plans_path: Path, *, notebook_candidates: list[dict], notebook_plan: list[dict], source_candidates: list[dict], source_plan: list[dict], remaining_sources: list[dict]) -> None`
- **処理**: `plans/` 直下に候補・更新済・計画 YAML を書く。Workspace には成果物の実体を書かない
- **例外・エラー**: 書込失敗は `OSError`

## 7. 入出力・永続化

- 入力: 現行 Notebook 一覧、直前スナップショット、`source list` 結果、正本の最新世代有無
- 出力: `notebook_candidates.yml`、`notebook_candidates_updated.yml`、`notebook_plan.yml`、`source_candidates.yml`、`source_candidates_updated.yml`、`source_plan.yml`
- 正本成果物の世代ファイルは書かない

## 9. 不変条件・状態遷移

- `last_viewed_at == modified_at` は変更候補にしない
- 正本未所持なら、閲覧のみ更新の除外に該当しても候補にする
- Source の所属判定は `source list` を正とする
- `--limit` で残った候補は削除せず、次回実行で続けられるよう計画に残す

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| 計画 | `notebooklmclix.planner.Planner` |
