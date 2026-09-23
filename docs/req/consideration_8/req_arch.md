# アーキテクチャ

本書は [req_first.md](req_first.md) のやりたいこと・制約・考慮事項と、[req_base.md](req_base.md) のリモート操作を正とする。ディレクトリ名とファイル名は論理名と実名の両方を定める。詳細な CLI 構文、終了コードの数値、ロギングは本書では決めない。

## 1. 目的と制約

- Google NotebookLM から全ての Notebook と、各 Notebook に属する Source をローカルへ取る。
- 一度に取る Source の個数は制限できる。取り切れない分は次回へ残す。
- 成果物は次の 4 種を、実体ごとに 1 ファイルとする。
  - Notebook メタデータ
  - Notebook 要約
  - Source フルテキスト
  - Source 内容
- 同じ内容は重複して取得しない。同一実体の成果物を複数箇所へコピーしない。
- Notebook に含まれる Source の個数や `source_id` が変わったときは、その変化に対応するフルテキストと内容を取る。

## 2. 全体像

ローカル配置を 2 層に分ける。

| 層 | 役割 | 置くもの | 置かないもの |
|---|---|---|---|
| 正本ストア | 成果物の唯一の置き場 | ID 単位のメタデータ、要約、フルテキスト、内容 | 取得計画、観察スナップショット |
| 観察 Workspace | ある時点のリモート状態の観察 | 一覧、所属、計画、進捗 | メタデータ・要約・フルテキスト・内容の実体 |

同一性は `notebook_id` / `source_id` で判定する。同じ ID で変更キーが変わっていなければ、リモート取得もローカル複製もしない。

```mermaid
flowchart LR
  nlm[NLM_PY] --> observe[Workspace観察]
  nlm --> store[正本ストア]
  observe -->|"idと変更キー"| decide{未所持または変化}
  decide -->|はい| store
  decide -->|いいえ| skip[取得しない]
```

観察上 Notebook / Source が消えても正本は消さない。他 Notebook と Source を共有し得る。

## 3. リモート操作とローカル成果物

NLM_PY コマンドは `uv tool run --from notebooklm-py notebooklm` とする。JSON 出力を用いる。

| 操作 | コマンド | ローカルの行き先 |
|---|---|---|
| Notebook 集合 | `list --json --no-truncate` | `workspaces/<WorkspaceID>/notebooks/notebook_list.yml`。再 `list` 失敗時は取得前の結果を同ファイルへ書く。取得前は `notebook_list_temp.yml` に書く |
| Notebook メタデータ | `metadata --notebook <notebook_id> --json` | `store/notebooks/<notebook_id>/notebook_metadata.yml` |
| Notebook 要約 | `summary --notebook <notebook_id> --json` の `summary` | `store/notebooks/<notebook_id>/notebook_summary.yml` |
| Source 所属 | `source list --notebook <notebook_id> --json` | `workspaces/<WorkspaceID>/sources/source_list.yml` と `workspaces/<WorkspaceID>/notebooks/<notebook_id>/notebook_relation.yml`。所属の正はこの操作 |
| Source フルテキスト | `source fulltext <source_id> --notebook <notebook_id> --json` | `store/sources/<source_id>/source_fulltext.yml` |
| Source 内容 | `source get <source_id> --notebook <notebook_id> --json` | `store/sources/<source_id>/source_content.yml` |

`metadata` 内の `sources` 配列は `type` / `title` / `url` のみで `id` を持たないため、所属の最終根拠にしない。メタデータ本体は `req_first` の成果物なので正本として保存する。

## 4. 重複防止と変更検知

- Notebook の変更キーは `list` 上の `id` と `modified_at`。
- `metadata` は `last_viewed_at` のみが変わったときも `modified_at` が更新される。閲覧だけでも変更キーは変化する。
- Source の変更キーは `source list` 上の出現と、得られる属性（`id` / `title` / `type` / `url` 等）。
- 正本があり変更キーが未変化なら、`metadata` / `summary` / `fulltext` / `get` を呼ばない。ファイルも増やさない。
- 正本が無いか変更キーが変わっているときだけ呼び、同一 ID の正本を上書きする。複製ディレクトリは作らない。
- `source list` で新たに現れた `source_id`、個数の増減、属性の変化は、未所持または変化としてフルテキストと内容の対象にする。

## 5. 制限付き取得

- 制限は未所持または変更検知済みの Source に対する先頭 N 件とする。省略時は当該対象の全件。
- 取り切れなかった候補は残し、次の実行で続ける。
- 制限があるときの Notebook 対象は、その N 件に 1 件以上寄与したもの、または `source list` が成功して空だったものとする。
- 候補も削除も無いとき（初回以外）は、新しい観察 Workspace を作らない。

終了の意味（詳細なコード値は詳細要求で定める）:

- エラーなし、残候補なし
- エラーなし、制限により候補が残る
- 取得中の失敗

## 6. ディレクトリとファイル（論理名と実名）

プロジェクト名は `notebooklmclix`。観察ファイル・正本ファイルの拡張子は `.yml`（YAML）とする。

### 6.1 ルート

| 論理名 | 実ディレクトリ / 実ファイル |
|---|---|
| プロジェクト名 | `notebooklmclix` |
| コンフィグディレクトリ | Windows: `%APPDATA%/notebooklmclix/`。Unix 系: `~/.config/notebooklmclix/` |
| コンフィグファイル | `config.yaml`（キー: `user`） |
| ユーザディレクトリ | Windows: `%LOCALAPPDATA%/notebooklmclix/<user>/`。Unix 系: `~/.local/share/notebooklmclix/<user>/` |
| 正本ストア | `<ユーザディレクトリ>/store/` |
| Workspace記録 | `<ユーザディレクトリ>/workspaces.yml` |
| Workspaceトップ | `<ユーザディレクトリ>/workspaces/` |

`<user>` は `config.yaml` の `user` の値。`<WorkspaceID>` は 1 から始まる整数を、ゼロ埋めしない十進文字列にしたディレクトリ名（`1`, `2`, …）。`<notebook_id>` / `<source_id>` はリモートの `id` をディレクトリ名にする。

### 6.2 正本ストア

| 論理名 | 実ディレクトリ / 実ファイル |
|---|---|
| 正本Notebookトップ | `store/notebooks/` |
| 正本個別Notebook | `store/notebooks/<notebook_id>/` |
| Notebookメタデータ | `store/notebooks/<notebook_id>/notebook_metadata.yml` |
| Notebook要約 | `store/notebooks/<notebook_id>/notebook_summary.yml` |
| 正本Sourceトップ | `store/sources/` |
| 正本個別Source | `store/sources/<source_id>/` |
| Sourceフルテキスト | `store/sources/<source_id>/source_fulltext.yml` |
| Source内容 | `store/sources/<source_id>/source_content.yml` |

正本: Notebook は `<notebook_id>` 単位、Source は `<source_id>` 単位に 1 箇所だけ置く。

### 6.3 観察 Workspace

| 論理名 | 実ディレクトリ / 実ファイル |
|---|---|
| 個別Workspace | `workspaces/<WorkspaceID>/` |
| 計画 | `workspaces/<WorkspaceID>/plans/` |
| Notebook取得候補 | `workspaces/<WorkspaceID>/plans/notebook_candidates.yml` |
| Notebook取得候補更新済 | `workspaces/<WorkspaceID>/plans/notebook_candidates_updated.yml` |
| Notebook取得計画 | `workspaces/<WorkspaceID>/plans/notebook_plan.yml` |
| Notebook取得実行結果 | `workspaces/<WorkspaceID>/plans/notebook_progress.yml` |
| Source取得候補 | `workspaces/<WorkspaceID>/plans/source_candidates.yml` |
| Source取得候補更新済 | `workspaces/<WorkspaceID>/plans/source_candidates_updated.yml` |
| Source取得計画 | `workspaces/<WorkspaceID>/plans/source_plan.yml` |
| Source取得実行結果 | `workspaces/<WorkspaceID>/plans/source_progress.yml` |
| 観察Notebookトップ | `workspaces/<WorkspaceID>/notebooks/` |
| Notebook一覧 | `workspaces/<WorkspaceID>/notebooks/notebook_list.yml` |
| Notebook一覧一時 | `workspaces/<WorkspaceID>/notebooks/notebook_list_temp.yml` |
| 観察個別Notebook | `workspaces/<WorkspaceID>/notebooks/<notebook_id>/` |
| Notebookリレーション | `workspaces/<WorkspaceID>/notebooks/<notebook_id>/notebook_relation.yml` |
| 観察Sourceトップ | `workspaces/<WorkspaceID>/sources/` |
| Source一覧 | `workspaces/<WorkspaceID>/sources/source_list.yml` |
| Source一覧一時 | `workspaces/<WorkspaceID>/sources/source_list_temp.yml` |

Workspace: 一覧・リレーション・計画・進捗のみ。成果物をコピーしない。

### 6.4 配置図

```
%LOCALAPPDATA%/notebooklmclix/<user>/     (Unix: ~/.local/share/notebooklmclix/<user>/)
  store/
    notebooks/
      <notebook_id>/
        notebook_metadata.yml
        notebook_summary.yml
    sources/
      <source_id>/
        source_fulltext.yml
        source_content.yml
  workspaces.yml
  workspaces/
    <WorkspaceID>/
      plans/
        notebook_candidates.yml
        notebook_candidates_updated.yml
        notebook_plan.yml
        notebook_progress.yml
        source_candidates.yml
        source_candidates_updated.yml
        source_plan.yml
        source_progress.yml
      notebooks/
        notebook_list.yml
        notebook_list_temp.yml
        <notebook_id>/
          notebook_relation.yml
      sources/
        source_list.yml
        source_list_temp.yml

%APPDATA%/notebooklmclix/                 (Unix: ~/.config/notebooklmclix/)
  config.yaml
```

## 7. 未確定事項

`req_first` / `req_base` に無いため、本書では決めない。

- CLI のサブコマンド分割とオプション名
- 各 `.yml` の内部キー構造
- 終了コードの数値
- ロギングの実装方法
