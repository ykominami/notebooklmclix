# ディレクトリ/ファイル定義

本書は [req_arch.md](../consideration_9/req_arch.md) に基づく。用語は [req_of_terms.md](req_of_terms.md) に従う。成果物は正本ストアに ID 単位・成果物種別単位で 1 箇所だけ置く。個別Workspaceは観察と計画のみとし、メタデータ・要約・フルテキスト・内容の実体は置かない。観察ファイル・正本ファイルの拡張子は `.yml`（YAML）とする。

## 論理構成と実名

論理名は `<>` で示し、`—` の右に実ディレクトリ名・実ファイル名を示す。

```
<コンフィグディレクトリ>              — Windows: %APPDATA%/notebooklmclix/  Unix 系: ~/.config/notebooklmclix/
  <コンフィグファイル>                — config.yaml（キー: user）

<ユーザディレクトリ>                 — Windows: %LOCALAPPDATA%/notebooklmclix/<user>/  Unix 系: ~/.local/share/notebooklmclix/<user>/
  <正本ストアディレクトリ>            — store/
    <正本Notebookトップディレクトリ>   — store/notebooks/
      <正本個別Notebookディレクトリ>   — <notebook_id>/
        <Notebookメタデータディレクトリ> — notebook_metadata/
          <Notebookメタデータ世代ファイル> — <WorkspaceID>.yml
        <Notebook要約ディレクトリ>     — notebook_summary/
          <Notebook要約世代ファイル>   — <WorkspaceID>.yml
    <正本Sourceトップディレクトリ>     — store/sources/
      <正本個別Sourceディレクトリ>     — <source_id>/
        <Sourceフルテキストディレクトリ> — source_fulltext/
          <Sourceフルテキスト世代ファイル> — <WorkspaceID>.yml
        <Source内容ディレクトリ>       — source_content/
          <Source内容世代ファイル>     — <WorkspaceID>.yml

  <Workspace記録>                     — workspaces.yml
  <Workspaceトップディレクトリ>       — workspaces/
    <個別Workspaceディレクトリ>       — <WorkspaceID>/
      <取得計画>                      — plans/
        <Notebook取得候補>            — notebook_candidates.yml
        <Notebook取得候補更新済>      — notebook_candidates_updated.yml
        <Notebook取得計画>            — notebook_plan.yml
        <Notebook取得実行結果>        — notebook_progress.yml
        <Source取得候補>              — source_candidates.yml
        <Source取得候補更新済>        — source_candidates_updated.yml
        <Source取得計画>              — source_plan.yml
        <Source取得実行結果>          — source_progress.yml
      <Notebookトップディレクトリ>    — notebooks/
        <Notebook一覧ファイル>        — notebook_list.yml
        <Notebook一覧一時ファイル>    — notebook_list_temp.yml
        <個別Notebookディレクトリ>    — <notebook_id>/
          <Notebookリレーションファイル> — notebook_relation.yml
      <Sourceトップディレクトリ>      — sources/
        <Source一覧ファイル>          — source_list.yml
        <Source一覧一時ファイル>      — source_list_temp.yml
```

- `<user>` は `config.yaml` の `user` の値。
- `<WorkspaceID>` は 1 から始まる整数を、ゼロ埋めしない十進文字列にしたもの（`1`, `2`, …）。観察側では個別Workspaceのディレクトリ名、正本側では世代ファイル名に使う。
- `<notebook_id>` / `<source_id>` はリモートの `id` をディレクトリ名にする。
- 正本: Notebook は `<notebook_id>` 単位、Source は `<source_id>` 単位に 1 箇所だけ置く。成果物種別ディレクトリは成果物ファイルと 1 対 1 に対応する。
- 世代ファイルは追加のみで、上書きも削除もしない。最新は成果物種別ディレクトリ内で WorkspaceID が最大のファイル。
- Workspace: 一覧・リレーション・計画・進捗のみ。成果物をコピーしない。
