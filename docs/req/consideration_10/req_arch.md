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
- ログインが必要と判断したらログインする。
- 取得前に取得計画を立て、計画に載った Notebook / Source だけを取得する。
- 計画作成後と計画実行後に件数を報告する。統計情報と、取得済／未取得の Notebook・Source のメタデータを報告する。

## 2. 全体像

ローカル配置を 2 層に分ける。

| 層 | 役割 | 置くもの | 置かないもの |
|---|---|---|---|
| 正本ストア | 成果物の唯一の置き場 | ID 単位・成果物種別単位のディレクトリと、その中の世代ファイル | 取得計画、観察スナップショット、報告 |
| 観察 Workspace | ある時点のリモート状態の観察 | 一覧、所属、計画、進捗、報告 | メタデータ・要約・フルテキスト・内容の実体 |

同一性は `notebook_id` / `source_id` で判定する。同じ ID で変更キーが変わっていなければ、リモート取得もローカル追加もしない。

正本ストアは追記型とする。成果物種別ディレクトリの中に、取得時の WorkspaceID を名前にした世代ファイル `<WorkspaceID>.yml` を置く。既存の世代ファイルは変更も削除もしない。最新の成果物は、その成果物種別ディレクトリ内で WorkspaceID が最大のファイルである。

```mermaid
flowchart LR
  login[ログイン確認] --> nlm[NLM_PY]
  nlm --> observe[Workspace観察]
  observe --> plan[取得計画]
  plan --> report1[計画報告]
  plan --> decide{未所持または変化}
  decide -->|はい| append["新世代ファイルを追加"]
  append --> store[正本ストア]
  decide -->|いいえ| skip[取得しない]
  append --> report2[実行報告]
```

観察上 Notebook / Source が消えても正本は消さない。他 Notebook と Source を共有し得る。

## 3. ログイン

- 認証情報は NLM_PY が持つ（`storage_state.json`）。本ツールは資格情報を保存も複製もしない。
- Workspace 観察の最初のリモート操作より前に、ログイン確認を 1 回だけ行う。確認には `login` を用いる。出力が `Already logged in.` を含むときは既ログインとし、追加の操作をしない。含まないときはログインが行われたものとして続行する。
- 上記以降のリモート操作が認証起因で失敗したときは、ログインが必要と判断して `login` を 1 回だけ実行し、その操作を 1 回だけ再試行する。再び失敗したら取得中の失敗として扱う。
- ログインは観察・計画・取得のいずれも兼ねない。ログインだけで Workspace を作らない。
- プロファイル指定（`-p/--profile`）を使うかどうかは詳細要求で決める。

## 4. リモート操作とローカル成果物

NLM_PY コマンドは `uv tool run --from notebooklm-py notebooklm` とする。JSON 出力を用いる。`<WID>` は取得を実行した Workspace の WorkspaceID。

| 操作 | コマンド | ローカルの行き先 |
|---|---|---|
| ログイン確認 | `login` | 保存しない |
| Notebook 集合 | `list --json --no-truncate` | `workspaces/<WorkspaceID>/notebooks/notebook_list.yml`。再 `list` 失敗時は取得前の結果を同ファイルへ書く。取得前は `notebook_list_temp.yml` に書く |
| Notebook メタデータ | `metadata --notebook <notebook_id> --json` | `store/notebooks/<notebook_id>/notebook_metadata/<WID>.yml` |
| Notebook 要約 | `summary --notebook <notebook_id> --json` の `summary` | `store/notebooks/<notebook_id>/notebook_summary/<WID>.yml` |
| Source 所属 | `source list --notebook <notebook_id> --json` | `workspaces/<WorkspaceID>/sources/source_list.yml` と `workspaces/<WorkspaceID>/notebooks/<notebook_id>/notebook_relation.yml`。所属の正はこの操作 |
| Source フルテキスト | `source fulltext <source_id> --notebook <notebook_id> --json` | `store/sources/<source_id>/source_fulltext/<WID>.yml` |
| Source 内容 | `source get <source_id> --notebook <notebook_id> --json` | `store/sources/<source_id>/source_content/<WID>.yml` |

`metadata` 内の `sources` 配列は `type` / `title` / `url` のみで `id` を持たないため、所属の最終根拠にしない。メタデータ本体は `req_first` の成果物なので正本として保存する。

報告（第 7 章）は上表のファイルと正本から計算し、新たなリモート操作を発生させない。

## 5. 重複防止と変更検知

- Notebook の変更キーは `list` 上の `id` と `modified_at`。ただし `last_viewed_at` と `modified_at` が同一値のときは、変更されたと見なさない。
- `last_viewed_at` のみが更新された場合も `modified_at` が更新され、このとき両者は同一値になる。したがって閲覧だけの更新は上記の除外により変更と見なさず、`metadata` / `summary` を呼ばない。`list` と `metadata` は同じ 2 属性を持つため、この判定は `list` の値で行える。
- Source の変更キーは `source list` 上の出現と、得られる属性（`id` / `title` / `type` / `url` 等）。
- 正本があり変更キーが未変化なら、`metadata` / `summary` / `fulltext` / `get` を呼ばない。ファイルも増やさない。
- 正本が無いか変更キーが変わっているときだけ呼び、当該成果物種別ディレクトリへ新しい世代ファイル `<WID>.yml` を追加する。既存の世代ファイルは上書きも削除もしない。複製ディレクトリは作らない。
- `source list` で新たに現れた `source_id`、個数の増減、属性の変化は、未所持または変化としてフルテキストと内容の対象にする。
- 正本の有無・最新世代の判定は、成果物種別ディレクトリ内の WorkspaceID 最大のファイルで行う。

## 6. 取得計画と制限付き取得

観察 → 候補 → 計画 → 実行 の順に進む。実行は計画ファイルに載った Notebook / Source だけを対象にし、計画外のものは取得しない。

1. 観察: `list` と `source list` の結果を Workspace に書く。
2. 候補: 第 5 章の判定で未所持または変化したものを `notebook_candidates.yml` / `source_candidates.yml` に書く。
3. 計画: 制限を適用して `notebook_plan.yml` / `source_plan.yml` を確定する。計画確定後は候補を参照しない。
4. 計画報告: 取得予定の Notebook 数と Source 数を報告する（第 7 章）。
5. 実行: 計画の各項目を取得し、結果を `notebook_progress.yml` / `source_progress.yml` に書く。
6. 実行報告: 取得済み数・取得予定数・比を報告する（第 7 章）。

制限の適用:

- 制限は未所持または変更検知済みの Source に対する先頭 N 件とする。省略時は当該対象の全件。
- 取り切れなかった候補は計画に載せず、次の実行で続ける。
- 制限があるときの Notebook 対象は、その N 件に 1 件以上寄与したもの、または `source list` が成功して空だったものとする。
- 候補も削除も無いとき（初回以外）は、新しい観察 Workspace を作らない。

終了の意味（詳細なコード値は詳細要求で定める）:

- エラーなし、残候補なし
- エラーなし、制限により候補が残る
- 取得中の失敗

## 7. 報告と統計情報

報告は標準出力へ出す。同じ内容を Workspace の報告ディレクトリへ 1 ファイルずつ残し、後から同じ報告を再現できるようにする。報告は既存ファイルからの計算だけで作り、リモート操作をしない。

### 7.1 取得済・未取得の判定

- Notebook が取得済とは、最新観察の `notebook_list.yml` に存在し、その変更キーに対応する `notebook_metadata` と `notebook_summary` の世代ファイルが両方そろっていることをいう。
- Source が取得済とは、最新観察の `source_list.yml` に存在し、その変更キーに対応する `source_fulltext` と `source_content` の世代ファイルが両方そろっていることをいう。
- 上記以外（正本が無い、片方だけ、変更キーが変化している）を未取得とする。
- 観察に現れないが正本にだけある実体は、取得済にも未取得にも数えない。正本は残す。

### 7.2 報告の種類

| 報告 | 内容 | 出力先ファイル |
|---|---|---|
| 計画報告 | 取得予定 Notebook 数、取得予定 Source 数 | `workspaces/<WorkspaceID>/reports/plan_report.yml` |
| 実行報告 | 取得済 Notebook 数・取得予定 Notebook 数・その比、取得済 Source 数・取得予定 Source 数・その比 | `workspaces/<WorkspaceID>/reports/execution_report.yml` |
| 統計情報 | 取得済 Notebook 数、未取得 Notebook 数、取得済 Source 数、未取得 Source 数 | `workspaces/<WorkspaceID>/reports/statistics.yml` |
| 取得済 Notebook メタデータ | 取得済 Notebook の一覧 | `workspaces/<WorkspaceID>/reports/notebook_fetched.yml` |
| 未取得 Notebook メタデータ | 未取得 Notebook の一覧 | `workspaces/<WorkspaceID>/reports/notebook_unfetched.yml` |
| 取得済 Source メタデータ | 取得済 Source の一覧 | `workspaces/<WorkspaceID>/reports/source_fetched.yml` |
| 未取得 Source メタデータ | 未取得 Source の一覧 | `workspaces/<WorkspaceID>/reports/source_unfetched.yml` |

- 実行報告の比は「取得済 ÷ 取得予定」。取得予定が 0 件のときの比は未定義とし、値を持たせない。
- 統計情報とメタデータ報告は取得を伴わず単独でも出せる。そのときは最新の Workspace の観察結果と正本を使い、新しい Workspace を作らない。報告ファイルは対象とした Workspace の `reports/` へ書く。

### 7.3 メタデータ報告の出どころ

未取得の実体は正本を持たないため、報告のためにリモートを呼ぶことはしない。観察結果の属性を報告する。

| 報告 | 出どころ |
|---|---|
| 取得済 Notebook メタデータ | `store/notebooks/<notebook_id>/notebook_metadata/` の最新世代ファイル |
| 未取得 Notebook メタデータ | `notebook_list.yml` の該当エントリ（`id` / `title` / `created_at` / `last_viewed_at` / `modified_at` / `is_owner` / `role`） |
| 取得済 Source メタデータ | `store/sources/<source_id>/source_content/` の最新世代ファイルの `source` |
| 未取得 Source メタデータ | `source_list.yml` の該当エントリ（`id` / `title` / `type` / `url` / `status` / `created_at` 等） |

## 8. ディレクトリとファイル（論理名と実名）

プロジェクト名は `notebooklmclix`。観察ファイル・正本ファイル・報告ファイルの拡張子は `.yml`（YAML）とする。

### 8.1 ルート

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

### 8.2 正本ストア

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

### 8.3 観察 Workspace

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
| 報告 | `workspaces/<WorkspaceID>/reports/` |
| 計画報告 | `workspaces/<WorkspaceID>/reports/plan_report.yml` |
| 実行報告 | `workspaces/<WorkspaceID>/reports/execution_report.yml` |
| 統計情報 | `workspaces/<WorkspaceID>/reports/statistics.yml` |
| 取得済Notebookメタデータ報告 | `workspaces/<WorkspaceID>/reports/notebook_fetched.yml` |
| 未取得Notebookメタデータ報告 | `workspaces/<WorkspaceID>/reports/notebook_unfetched.yml` |
| 取得済Sourceメタデータ報告 | `workspaces/<WorkspaceID>/reports/source_fetched.yml` |
| 未取得Sourceメタデータ報告 | `workspaces/<WorkspaceID>/reports/source_unfetched.yml` |

Workspace: 一覧・リレーション・計画・進捗・報告のみ。成果物をコピーしない。報告ファイルは同じ Workspace で再計算したとき上書きしてよい（成果物ではないため）。

### 8.4 配置図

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
      reports/
        plan_report.yml
        execution_report.yml
        statistics.yml
        notebook_fetched.yml
        notebook_unfetched.yml
        source_fetched.yml
        source_unfetched.yml

%APPDATA%/notebooklmclix/                 (Unix: ~/.config/notebooklmclix/)
  config.yaml
```

## 9. 未確定事項

`req_first` / `req_base` に無いため、本書では決めない。

- CLI のサブコマンド分割とオプション名
- 各 `.yml` の内部キー構造
- 標準出力の書式（人間向け表示と機械可読出力の切り替え）
- 終了コードの数値
- ロギングの実装方法
- NLM_PY のプロファイル指定を使うかどうか
- 古い世代ファイルの保持期間・削除方針（現行要求では削除しない）
