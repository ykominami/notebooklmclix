# 外部仕様書 — インデックス

`docs/req/detail_10` の要求定義と Python CLI クラスフレームワークから生成したクラス別外部仕様の一覧。

| ファイル | クラス | 概要 |
|---------|--------|------|
| [[AppConfigx]] | `AppConfigx` | プロジェクト固有定数とファイル／ディレクトリ関連付け |
| [[Clix]] | `Clix` | サブコマンド構文と引数解析 |
| [[Notebooklmclix]] | `Notebooklmclix` | `AppStore` 初期化と `Clix` / `Command*` の調停 |
| [[CommandSetup]] | `CommandSetup` | サブコマンド `setup` |
| [[CommandFetch]] | `CommandFetch` | サブコマンド `fetch` |
| [[CommandReport]] | `CommandReport` | サブコマンド `report` |
| [[ConfigNotebooklmclix]] | `ConfigNotebooklmclix` | コンフィグディレクトリ |
| [[User]] | `User` | ユーザディレクトリ |
| [[Store]] | `Store` | 正本ストア |
| [[Workspaces]] | `Workspaces` | Workspaceトップ |
| [[WorkspacesFile]] | `WorkspacesFile` | Workspace記録 |
| [[StoreNotebooks]] | `StoreNotebooks` | 正本Notebookトップ |
| [[StoreNotebook]] | `StoreNotebook` | 正本個別Notebook |
| [[NotebookMetadata]] | `NotebookMetadata` | Notebookメタデータディレクトリ |
| [[NotebookMetadataGeneration]] | `NotebookMetadataGeneration` | Notebookメタデータ世代ファイル |
| [[NotebookSummary]] | `NotebookSummary` | Notebook要約ディレクトリ |
| [[NotebookSummaryGeneration]] | `NotebookSummaryGeneration` | Notebook要約世代ファイル |
| [[StoreSources]] | `StoreSources` | 正本Sourceトップ |
| [[StoreSource]] | `StoreSource` | 正本個別Source |
| [[SourceFulltext]] | `SourceFulltext` | Sourceフルテキストディレクトリ |
| [[SourceFulltextGeneration]] | `SourceFulltextGeneration` | Sourceフルテキスト世代ファイル |
| [[SourceContent]] | `SourceContent` | Source内容ディレクトリ |
| [[SourceContentGeneration]] | `SourceContentGeneration` | Source内容世代ファイル |
| [[Workspace]] | `Workspace` | 個別Workspace |
| [[Plans]] | `Plans` | 計画ディレクトリ |
| [[NotebookCandidates]] | `NotebookCandidates` | Notebook取得候補 |
| [[NotebookCandidatesUpdated]] | `NotebookCandidatesUpdated` | Notebook取得候補更新済 |
| [[NotebookPlan]] | `NotebookPlan` | Notebook取得計画 |
| [[NotebookProgress]] | `NotebookProgress` | Notebook取得実行結果 |
| [[SourceCandidates]] | `SourceCandidates` | Source取得候補 |
| [[SourceCandidatesUpdated]] | `SourceCandidatesUpdated` | Source取得候補更新済 |
| [[SourcePlan]] | `SourcePlan` | Source取得計画 |
| [[SourceProgress]] | `SourceProgress` | Source取得実行結果 |
| [[WorkspaceNotebooks]] | `WorkspaceNotebooks` | 観察Notebookトップ |
| [[NotebookList]] | `NotebookList` | Notebook一覧 |
| [[NotebookListTemp]] | `NotebookListTemp` | Notebook一覧一時 |
| [[WorkspaceNotebook]] | `WorkspaceNotebook` | 観察個別Notebook |
| [[NotebookRelation]] | `NotebookRelation` | Notebookリレーション |
| [[WorkspaceSources]] | `WorkspaceSources` | 観察Sourceトップ |
| [[SourceList]] | `SourceList` | Source一覧 |
| [[SourceListTemp]] | `SourceListTemp` | Source一覧一時 |
| [[Reports]] | `Reports` | 報告ディレクトリ |
| [[PlanReport]] | `PlanReport` | 計画報告 |
| [[ExecutionReport]] | `ExecutionReport` | 実行報告 |
| [[Statistics]] | `Statistics` | 統計情報 |
| [[NotebookFetched]] | `NotebookFetched` | 取得済Notebookメタデータ報告 |
| [[NotebookUnfetched]] | `NotebookUnfetched` | 未取得Notebookメタデータ報告 |
| [[SourceFetched]] | `SourceFetched` | 取得済Sourceメタデータ報告 |
| [[SourceUnfetched]] | `SourceUnfetched` | 未取得Sourceメタデータ報告 |
