# ディレクトリ・ファイル定義

本書は [req_arch.md](../consideration/req_arch.md) に基づく。成果物は正本ストアに ID 単位で 1 箇所だけ置く。個別Workspaceは観察と計画のみとし、要約・メタデータ・フルテキスト・内容の実体は置かない。ファイル名の拡張子は YAML を用いる。

<コンフィグディレクトリ>
  <コンフィグファイル>

<ユーザディレクトリ>
  <正本ストアディレクトリ>
    <正本Notebookトップディレクトリ>
      <正本個別Notebookディレクトリ>
        <Notebookメタデータファイル>
        <Notebook要約ファイル>
    <正本Sourceトップディレクトリ>
      <正本個別Sourceディレクトリ>
        <Sourceフルテキストファイル>
        <Source内容ファイル>

  <Workspace記録>
  <Workspaceトップディレクトリ>
    <個別Workspaceディレクトリ>
      <取得計画>
        候補・更新済・計画・進捗
      <Notebookトップディレクトリ>
        <Notebook一覧ファイル>
        <Notebook一覧一時ファイル>
        <個別Notebookディレクトリ>
          <Notebookリレーションファイル>
      <Sourceトップディレクトリ>
        <Source一覧ファイル>
        <Source一覧一時ファイル>
