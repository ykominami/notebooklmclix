# 内部アーキテクチャ
## サブコマンド fetch
### 以下のクラスに適切に処理を割り振る
### クラスOrchestrator
- ほかのクラスのインスタンスメソッド・クラスメソッドを呼び出して、処理を移譲する
### クラスWorkspaceManager
- 個別ワークスペースの管理
### クラスPlanner
- 取得すべき個別Notebook、個別Sourceの計画立案
### クラスFetcher
- 個別Notebook、個別Sourceの取得
### クラスOriginalStore
- 正本ディレクトリの管理