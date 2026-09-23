# 内部アーキテクチャ

本書は [req_of_sub_command.md](req_of_sub_command.md) の処理内容をクラスへ振り分け、境界を定める。ディレクトリ・ファイルは [req_of_file_and_dir.md](req_of_file_and_dir.md)、用語は [req_of_terms.md](req_of_terms.md) に従う。

## サブコマンド setup

処理内容が単純（<コンフィグファイル> への出力のみ）のため、1 クラスで処理する。進行管理クラスは設けない。

### クラスCommandSetup

- [req_of_sub_command.md](req_of_sub_command.md) の処理内容: `<コンフィグファイル>` に `user: <username>` を出力する

## サブコマンド fetch

### 以下のクラスに処理を割り振る

手順番号は [req_of_sub_command.md](req_of_sub_command.md) の fetch 処理内容に対応する。

### クラスCommandFetch

- `--limit` を受け取り `Orchestrator` へ渡す
- 手順 1–12 の本体は持たない

### クラスOrchestrator

進行管理のみを行い、具体的な処理は行わない。

- 手順 1–12 の順序を制御し、他クラスへ移譲する
- 手順 4: WorkspaceID が 1 より大きく、取得候補 0 かつ削除 0 なら個別Workspaceを作らず終了する（終了コード `0`）
- 終了コード `0` / `10` / `20` を決める
- NLM 呼び出しと正本・観察の直接 I/O は持たない
- 手順 8–9 で未変化なら呼ばない判定は、`OriginalStore` と `Planner` の結果を見て行う

### クラスWorkspaceManager

- 手順 1: 次の WorkspaceID を採番する
- 手順 2: 取得前の `list` 結果を観察の一時一覧に書く
- 手順 5: 観察用ディレクトリと計画置き場を作る。個別Workspaceを作ったときは Workspace記録に残す
- 手順 10: スナップショットに一覧・所属・計画・進捗だけを書く。成果物を Workspace へコピーしない
- 手順 11: 消えた Notebook / Source を観察の所属・リレーションから外す
- 手順 12: 確定した Notebook 一覧を観察へ書く（再 `list` 失敗時は取得前の結果）

### クラスPlanner

- 手順 3: 直前スナップショットと比較し、候補を作る（新規、`modified_at` 変化、正本未所持、所属の変化）。ただし `last_viewed_at` と `modified_at` が同一値の Notebook は変更と見なさない（正本未所持なら候補にする）
- 手順 7: 未所持または変更検知済みの Source を `--limit` の先頭 N 件にする。取り切れなかった候補は残す。制限があるときの Notebook 対象はその N 件に 1 件以上寄与したもの、または `source list` が成功して空だったもの
- 計画 YAML を書く

### クラスFetcher

- 手順 2: `list --json --no-truncate`
- 手順 6: 計画中の Notebook を一覧順に `source list` する。失敗は空扱いにせず WARNING として継続する。所属の正はこの操作
- 手順 8: `metadata` と `summary`（未変化なら Orchestrator が呼ばない）
- 手順 9: `source fulltext` と `source get`（未変化なら Orchestrator が呼ばない）
- 手順 12: 再 `list`

### クラスOriginalStore

- 手順 3: 正本未所持の判定。正本の有無・変更判定は成果物種別ディレクトリ内の最新世代（WorkspaceID 最大の世代ファイル）で行う
- 手順 8: Notebook のメタデータ・要約を、それぞれの成果物種別ディレクトリへ世代ファイル `<WorkspaceID>.yml` として追加する。既存の世代ファイルは上書きも削除もしない。複製ディレクトリは作らない
- 手順 9: Source のフルテキスト・内容を、それぞれの成果物種別ディレクトリへ世代ファイル `<WorkspaceID>.yml` として追加する。既存の世代ファイルは上書きも削除もしない
- 手順 11: 正本（既存の世代ファイル）は消さない
