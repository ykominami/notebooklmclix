# 内部アーキテクチャ

本書は [req_of_sub_command.md](req_of_sub_command.md) の処理内容をクラスへ振り分け、境界を定める。ディレクトリ・ファイルは [req_of_file_and_dir.md](req_of_file_and_dir.md)、用語は [req_of_terms.md](req_of_terms.md) に従う。

## サブコマンド setup

処理内容が単純（コンフィグとローカル配置の初期化のみ）のため、1 クラスで処理する。進行管理クラスは設けない。

### クラスCommandSetup

- [req_of_sub_command.md](req_of_sub_command.md) の処理内容: コンフィグディレクトリと `config.yaml`（`user`）を作成／更新する。ユーザディレクトリ、正本ストア、Workspaceトップを作る。既存のユーザディレクトリの内容は変更しない。リモート操作と Workspace 作成はしない

## サブコマンド fetch

### 以下のクラスに処理を割り振る

手順番号は [req_of_sub_command.md](req_of_sub_command.md) の fetch 処理内容に対応する。

### クラスCommandFetch

- `--limit` / `--json` を受け取り `Orchestrator` へ渡す
- 手順 1–8 の本体は持たない
- `Orchestrator` の結果を終了コードへ写す

### クラスOrchestrator

進行管理のみを行い、具体的な処理は行わない。

- 手順 1–8 の順序を制御し、他クラスへ移譲する
- 手順 2 の後: 候補または観察上の削除が無ければ（初回以外）Workspace を確定せず、WorkspaceID も消費しない。最新確定 Workspace へ計画報告（取得予定 0）を書いて実行しない
- 終了コード `0` / `1` / `3` / `4` を決める。失敗と残候補が同時なら `1`
- NLM 呼び出しと正本・観察の直接 I/O は持たない
- 手順 6 で未変化なら呼ばない判定は、`OriginalStore` と `Planner` の結果を見て行う

### クラスFetcher

NLM_PY のみを扱い、ファイルへ書かない。

- 手順 1: `login`。出力が `Already logged in.` を含むときは既ログインとし、追加の操作をしない
- 手順 2: `list --json --no-truncate`。処理対象 Notebook ごとの `source list --notebook <notebook_id> --json`
- 手順 6: 計画項目の `metadata` / `summary` / `source fulltext` / `source get`（未変化なら Orchestrator が呼ばない）
- 手順 7: 再 `list`
- ログイン確認以降の認証失敗は、当該操作について `login` 1 回と再試行 1 回まで。再び失敗したら呼び出し元へ失敗を返す

### クラスWorkspaceManager

観察 Workspace と Workspace記録の I/O を扱う。成果物は扱わない。

- 手順 2: 次の WorkspaceID を採番する。観察時点の一覧・リレーション・一時ファイルを書く
- 確定: 候補または観察上の削除が 1 件以上あるときだけ Workspace記録へ登録する
- 破棄: 初回以外で候補も削除も無いとき、作ったディレクトリを残さず WorkspaceID を消費しない
- 手順 4: 計画置き場を含む観察用ディレクトリを作る。計画ファイル本体は `Planner` が書く
- 手順 6: `notebook_progress.yml` / `source_progress.yml` を書く
- 手順 7: 取得後時点の `notebook_list.yml` を書く。再 `list` 失敗時は観察時点の内容を採用する
- 正本を消さない。成果物を Workspace へコピーしない

### クラスOriginalStore

正本の有無・最新世代・追記を扱う。観察ファイルは書かない。

- 手順 3: 正本未所持／最新世代の変更キーを返す。判定は成果物種別ディレクトリ内の最新世代（WorkspaceID 最大の世代ファイル）で行う
- 手順 6: 4 種の成果物を、それぞれの成果物種別ディレクトリへ世代ファイル `<WorkspaceID>.yml` として追加する。既存の世代ファイルは上書きも削除もしない。複製ディレクトリは作らない
- 観察から消えた実体の正本（既存の世代ファイル）は消さない

### クラスPlanner

候補と計画を扱う。リモートは呼ばない。

- 手順 3: 観察と `OriginalStore` の結果から未所持と変化を分け、`*_candidates.yml` / `*_candidates_updated.yml` を書く。`last_viewed_at` と `modified_at` が同一値の Notebook は変更と見なさない（正本未所持なら候補にする）
- 手順 4: 未所持または変化の Source を `--limit` の先頭 N 件にする。取り切れなかった候補は計画に載せない。制限があるときの Notebook 対象はその N 件に 1 件以上寄与したもの、または `source list` が成功して空だったもの。計画確定後は候補を参照しない
- `notebook_plan.yml` / `source_plan.yml` を書く

### クラスReporter

報告の計算と出力を扱う。リモートは呼ばない。

- 手順 5: 計画報告（取得予定 Notebook 数、取得予定 Source 数）を標準出力と `plan_report.yml` へ書く
- 手順 8: 実行報告（取得済数・取得予定数・その比。取得予定が 0 件のときの比は値を持たせない）を標準出力と `execution_report.yml` へ書く
- 変化なし早期終了時は、最新確定 Workspace の `reports/` へ取得予定 0 の計画報告を書く
- `--json` 指定時の標準出力は報告本体のみとし、進捗メッセージは持たない

## サブコマンド report

処理内容が単純（対象 Workspace の観察と正本からのローカル計算のみ）のため、1 クラスで処理する。進行管理クラスは設けない。

### クラスCommandReport

- `--workspace` 省略時は Workspace記録上の最大 WorkspaceID を対象とする
- 対象 Workspace の観察結果と正本から、統計情報と取得済／未取得の Notebook・Source メタデータ報告を作り、標準出力と対象 Workspace の `reports/` へ書く
- リモート操作、新しい Workspace の作成、正本の変更はしない
- 確定した Workspace が無いとき、または指定 WorkspaceID が Workspace記録に無いときは終了コード `4`
