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
- 成果物ファイルに 1 対 1 に対応するディレクトリ（成果物種別ディレクトリ）を作り、その下に保存する。上書き保存はしない。変化があったときは新しい世代ファイルを追加する。
- Notebook の `last_viewed_at` と `modified_at` が同一値のときは、変更されたと見なさない。
- 同じ内容は重複して取得しない。同一実体の成果物を複数箇所へコピーしない。
- Notebook に含まれる Source の個数や `source_id` が変わったときは、その変化に対応するフルテキストと内容を取る。

## 2. 全体像

ローカル配置を 2 層に分ける。

| 層 | 役割 | 置くもの | 置かないもの |
|---|---|---|---|
| 正本ストア | 成果物の唯一の置き場 | ID 単位・成果物種別単位のディレクトリと、その中の世代ファイル | 取得計画、観察スナップショット |
| 観察 Workspace | ある時点のリモート状態の観察 | 一覧、所属、計画、進捗 | メタデータ・要約・フルテキスト・内容の実体 |

同一性は `notebook_id` / `source_id` で判定する。同じ ID で変更キーが変わっていなければ、リモート取得もローカル追加もしない。

正本ストアは追記型とする。成果物種別ディレクトリの中に、取得時の WorkspaceID を名前にした世代ファイル `<WorkspaceID>.yml` を置く。既存の世代ファイルは変更も削除もしない。最新の成果物は、その成果物種別ディレクトリ内で WorkspaceID が最大のファイルである。

```mermaid
flowchart LR
  nlm[NLM_PY] --> observe[Workspace観察]
  nlm --> store[正本ストア]
  observe -->|"idと変更キー"| decide{未所持または変化}
  decide -->|はい| append["新世代ファイルを追加"]
  append --> store
  decide -->|いいえ| skip[取得しない]
```

観察上 Notebook / Source が消えても正本は消さない。他 Notebook と Source を共有し得る。

## 3. リモート操作とローカル成果物

NLM_PY コマンドは `uv tool run --from notebooklm-py notebooklm` とする。JSON 出力を用いる。`<WID>` は取得を実行した Workspace の WorkspaceID。

| 操作 | コマンド | ローカルの行き先 |
|---|---|---|
| Notebook 集合 | `list --json --no-truncate` | `workspaces/<WorkspaceID>/notebooks/notebook_list.yml`。再 `list` 失敗時は取得前の結果を同ファイルへ書く。取得前は `notebook_list_temp.yml` に書く |
| Notebook メタデータ | `metadata --notebook <notebook_id> --json` | `store/notebooks/<notebook_id>/notebook_metadata/<WID>.yml` |
| Notebook 要約 | `summary --notebook <notebook_id> --json` の `summary` | `store/notebooks/<notebook_id>/notebook_summary/<WID>.yml` |
| Source 所属 | `source list --notebook <notebook_id> --json` | `workspaces/<WorkspaceID>/sources/source_list.yml` と `workspaces/<WorkspaceID>/notebooks/<notebook_id>/notebook_relation.yml`。所属の正はこの操作 |
| Source フルテキスト | `source fulltext <source_id> --notebook <notebook_id> --json` | `store/sources/<source_id>/source_fulltext/<WID>.yml` |
| Source 内容 | `source get <source_id> --notebook <notebook_id> --json` | `store/sources/<source_id>/source_content/<WID>.yml` |

`metadata` 内の `sources` 配列は `type` / `title` / `url` のみで `id` を持たないため、所属の最終根拠にしない。メタデータ本体は `req_first` の成果物なので正本として保存する。

## 4. 重複防止と変更検知

- Notebook の変更キーは `list` 上の `id` と `modified_at`。ただし `last_viewed_at` と `modified_at` が同一値のときは、変更されたと見なさない。
- `last_viewed_at` のみが更新された場合も `modified_at` が更新され、このとき両者は同一値になる。したがって閲覧だけの更新は上記の除外により変更と見なさず、`metadata` / `summary` を呼ばない。`list` と `metadata` は同じ 2 属性を持つため、この判定は `list` の値で行える。
- Source の変更キーは `source list` 上の出現と、得られる属性（`id` / `title` / `type` / `url` 等）。
- 正本があり変更キーが未変化なら、`metadata` / `summary` / `fulltext` / `get` を呼ばない。ファイルも増やさない。
- 正本が無いか変更キーが変わっているときだけ呼び、当該成果物種別ディレクトリへ新しい世代ファイル `<WID>.yml` を追加する。既存の世代ファイルは上書きも削除もしない。複製ディレクトリは作らない。
- `source list` で新たに現れた `source_id`、個数の増減、属性の変化は、未所持または変化としてフルテキストと内容の対象にする。
- 正本の有無・最新世代の判定は、成果物種別ディレクトリ内の WorkspaceID 最大のファイルで行う。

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

`<user>` は `config.yaml` の `user` の値。`<WorkspaceID>` は 1 から始まる整数を、ゼロ埋めしない十進文字列にしたもの（`1`, `2`, …）。観察側ではディレクトリ名、正本側では世代ファイル名に使う。`<notebook_id>` / `<source_id>` はリモートの `id` をディレクトリ名にする。

### 6.2 正本ストア

| 論理名 | 実ディレクトリ / 実ファイル |
|---|---|
| 正本Notebookトップ | `store/notebooks/` |
| 正本個別Notebook | `store/notebooks/<notebook_id>/` |
| Notebookメタデータディレクトリ | `store/notebooks/<notebook_id>/notebook_metadata/` |
| Notebookメタデータ世代ファイル | `store/notebooks/<notebook_id>/notebook_metadata/<WorkspaceID>.yml` |
| Notebook要約ディレクトリ | `store/notebooks/<notebook_id>/notebook_summary/` |
| Notebook要約世代ファイル | `store/notebooks/<notebook_id>/notebook_summary/<WorkspaceID>.yml` |
| 正本Sourceトップ | `store/sources/` |
| 正本個別Source | `store/sources/<source_id>/` |
| Sourceフルテキストディレクトリ | `store/sources/<source_id>/source_fulltext/` |
| Sourceフルテキスト世代ファイル | `store/sources/<source_id>/source_fulltext/<WorkspaceID>.yml` |
| Source内容ディレクトリ | `store/sources/<source_id>/source_content/` |
| Source内容世代ファイル | `store/sources/<source_id>/source_content/<WorkspaceID>.yml` |

正本: Notebook は `<notebook_id>` 単位、Source は `<source_id>` 単位に 1 箇所だけ置く。成果物種別ディレクトリは成果物ファイルと 1 対 1 に対応し、世代ファイルは追加のみで上書きしない。最新は WorkspaceID 最大のファイル。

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
        notebook_metadata/
          <WorkspaceID>.yml
        notebook_summary/
          <WorkspaceID>.yml
    sources/
      <source_id>/
        source_fulltext/
          <WorkspaceID>.yml
        source_content/
          <WorkspaceID>.yml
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
- 古い世代ファイルの保持期間・削除方針（現行要求では削除しない）
