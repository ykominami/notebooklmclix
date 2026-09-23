# 外部仕様書一覧

`docs/req/detail_9` を正とし、クラス別外部仕様を置く。ソースコードは根拠にしない。`config.yaml` は `excl_file` のため `Config` クラスは対象外。`fetch` の内部処理は [req_inner_arch.md](../../req/detail_9/req_inner_arch.md) のクラスへ割り振る。正本の Notebook メタデータ・Notebook 要約・Source フルテキスト・Source 内容は成果物種別ディレクトリに `<WorkspaceID>.yml` の世代ファイルとして追加する。

| 対象 | 種別 | 仕様書 |
|---|---|---|
| `AppConfigx` | 枠 | [[AppConfigx]] |
| `Clix` | 枠 | [[Clix]] |
| `Notebooklmclix` | アプリ調停 | [[Notebooklmclix]] |
| `CommandSetup` | サブコマンド | [[CommandSetup]] |
| `CommandFetch` | サブコマンド | [[CommandFetch]] |
| `Orchestrator` | fetch 内部 | [[Orchestrator]] |
| `WorkspaceManager` | fetch 内部 | [[WorkspaceManager]] |
| `Planner` | fetch 内部 | [[Planner]] |
| `Fetcher` | fetch 内部 | [[Fetcher]] |
| `OriginalStore` | fetch 内部 | [[OriginalStore]] |
| `ConfigDir` | ディレクトリ | [[ConfigDir]] |
| `UserDir` | ディレクトリ | [[UserDir]] |
| `Store` | ディレクトリ | [[Store]] |
| `StoreNotebooks` | ディレクトリ | [[StoreNotebooks]] |
| `StoreNotebook` | ディレクトリ | [[StoreNotebook]] |
| `StoreSources` | ディレクトリ | [[StoreSources]] |
| `StoreSource` | ディレクトリ | [[StoreSource]] |
| `Workspaces` | ディレクトリ | [[Workspaces]] |
| `Workspace` | ディレクトリ | [[Workspace]] |
| `Plans` | ディレクトリ | [[Plans]] |
| `Notebooks` | ディレクトリ | [[Notebooks]] |
| `Notebook` | ディレクトリ | [[Notebook]] |
| `Sources` | ディレクトリ | [[Sources]] |
| `WorkspacesFile` | ファイル | [[WorkspacesFile]] |
| `NotebookMetadata` | ディレクトリ | [[NotebookMetadata]] |
| `NotebookSummary` | ディレクトリ | [[NotebookSummary]] |
| `SourceFulltext` | ディレクトリ | [[SourceFulltext]] |
| `SourceContent` | ディレクトリ | [[SourceContent]] |
| `NotebookList` | ファイル | [[NotebookList]] |
| `NotebookListTemp` | ファイル | [[NotebookListTemp]] |
| `NotebookRelation` | ファイル | [[NotebookRelation]] |
| `SourceList` | ファイル | [[SourceList]] |
| `SourceListTemp` | ファイル | [[SourceListTemp]] |
| `NotebookCandidates` | ファイル | [[NotebookCandidates]] |
| `NotebookCandidatesUpdated` | ファイル | [[NotebookCandidatesUpdated]] |
| `NotebookPlan` | ファイル | [[NotebookPlan]] |
| `NotebookProgress` | ファイル | [[NotebookProgress]] |
| `SourceCandidates` | ファイル | [[SourceCandidates]] |
| `SourceCandidatesUpdated` | ファイル | [[SourceCandidatesUpdated]] |
| `SourcePlan` | ファイル | [[SourcePlan]] |
| `SourceProgress` | ファイル | [[SourceProgress]] |
