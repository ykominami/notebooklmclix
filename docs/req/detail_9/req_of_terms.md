# 用語の定義

本書は [req_arch.md](../consideration_9/req_arch.md) に基づく。内容の同一性は `notebook_id` / `source_id` で判定する。

- **プロジェクト名**: `notebooklmclix`
- **ユーザ**: 設定の `user` で識別されるアカウント。
- **コンフィグディレクトリ**:
  - Windows: `%APPDATA%/<プロジェクト名>/`
  - Unix 系: `~/.config/<プロジェクト名>/`
- **コンフィグファイル**: `config.yaml`（キー: `user`）
- **ユーザディレクトリ**:
  - Windows: `%LOCALAPPDATA%/<プロジェクト名>/<user>/`
  - Unix 系: `~/.local/share/<プロジェクト名>/<user>/`
- **NLM_PYコマンド**: `uv tool run --from notebooklm-py notebooklm`
- **成果物**: Notebook メタデータ・Notebook 要約・Source フルテキスト・Source 内容の 4 種。実体ごとに 1 ファイル。
- **成果物種別ディレクトリ**: 成果物ファイルに 1 対 1 に対応するディレクトリ。`notebook_metadata/`・`notebook_summary/`（正本個別Notebookディレクトリ配下）、`source_fulltext/`・`source_content/`（正本個別Sourceディレクトリ配下）。
- **世代ファイル**: 成果物種別ディレクトリの中に置く成果物の実体 `<WorkspaceID>.yml`。追加のみで、上書きも削除もしない。
- **最新世代**: 成果物種別ディレクトリ内で WorkspaceID が最大の世代ファイル。正本の有無・変更判定はこのファイルで行う。
- **同じ内容**: 同じ `notebook_id` または `source_id` であり、変更キーが前回観察から変わっていないもの。正本があるときはリモート取得もローカル追加もしない。
- **変更キー（Notebook）**: `list` 上の `id` と `modified_at`。ただし `last_viewed_at` と `modified_at` が同一値のときは、変更されたと見なさない（`last_viewed_at` のみの更新でも `modified_at` が更新され、そのとき両者は同一値になるため、閲覧のみの更新はこの除外に該当する）。
- **変更キー（Source）**: `source list` 上の出現と、得られる属性（`id` / `title` / `type` / `url` 等）
- **正本ストア**: 成果物（メタデータ・要約・フルテキスト・内容）を ID ごと・成果物種別ごとに 1 箇所だけ置く場所。<ユーザディレクトリ> 直下。<個別Workspace> の外。
- **正本ストアディレクトリ**: `store/`
- **正本Notebookトップディレクトリ**: `store/notebooks/`
- **正本個別Notebookディレクトリ**: `<notebook_id>`
- **Notebookメタデータディレクトリ**: `notebook_metadata/`
- **Notebook要約ディレクトリ**: `notebook_summary/`
- **正本Sourceトップディレクトリ**: `store/sources/`
- **正本個別Sourceディレクトリ**: `<source_id>`
- **Sourceフルテキストディレクトリ**: `source_fulltext/`
- **Source内容ディレクトリ**: `source_content/`
- **notebook_id**: `list` の各要素の `id`。正本個別Notebookディレクトリ名。
- **source_id**: `source list` の各要素の `id`。正本個別Sourceディレクトリ名。
- **Workspace**: ある時点のリモート状態の観察スナップショット。一覧・所属・計画・進捗のみを置く。成果物の実体は置かない。
- **個別Workspace**: ファイルシステム上の 1 ディレクトリ。<WorkspaceID> で識別する。
- **WorkspaceID**: Workspace を作成する回数。1 から始まる整数を、ゼロ埋めしない十進文字列にしたもの（`1`, `2`, …）。観察側では個別Workspaceのディレクトリ名、正本側では世代ファイル名に使う。
- **Workspace記録**: 作成した Workspace の記録。`workspaces.yml`。
- **Workspaceトップディレクトリ**: `workspaces/`
- **所属の正**: `source list`。`metadata` 内の `sources` 配列は `id` を持たないため最終根拠にしない。
- **未所持または変化**: 正本（最新世代）が無い、または変更キーが変わっている。
