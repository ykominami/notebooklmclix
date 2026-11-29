# ディレクトリ/ファイル定義

**文書 ID**: `req_of_file_and_dir`

本書は 〈コマンド〉 が読み書きするディレクトリとファイルを、論理名・実名・記録内容の三点で定義する。用語は [req_of_terms.md](req_of_terms.md) に従い、上位要求は [../consideration_10/req_arch.md](../consideration_10/req_arch.md) とする。サブコマンドの処理順序は [req_of_sub_command.md](req_of_sub_command.md) に従う。

---

## 1. 共通規則

| 項目 | 要求 |
|------|------|
| 形式 | 観察ファイル・正本ファイル・報告ファイルは YAML とし、拡張子は `.yml` |
| 例外 | コンフィグファイルのみ `config.yaml`（拡張子 `.yaml`） |
| 文字符号化 | UTF-8（BOM 無し）で読み書きすること。Notebook / Source の題名に非 ASCII を含むため必須 |
| 上書き | 正本の世代ファイルは追加のみ。既存ファイルの上書き・削除・移動を行わないこと |
| 再計算 | 観察ファイル・計画ファイル・進捗ファイル・報告ファイルは、同じ Workspace 内での再計算による上書きを許す（成果物ではないため） |
| 複製 | 同一実体の成果物を複数箇所へ置かないこと。Workspace へ成果物をコピーしないこと |
| 作成 | 必要な親ディレクトリは書込み時に作成すること |
| 命名 | `<user>` は `config.yaml` の `user` の値。`<notebook_id>` / `<source_id>` はリモートの `id` をそのままディレクトリ名に使う。`<WorkspaceID>` はゼロ埋めしない十進文字列 |

---

## 2. ルート

| 論理名 | 実ディレクトリ / 実ファイル |
|---|---|
| プロジェクト名 | `notebooklmclix` |
| コンフィグディレクトリ | Windows: `%APPDATA%/notebooklmclix/`。Unix 系: `~/.config/notebooklmclix/` |
| コンフィグファイル | `config.yaml`（キー: `user`） |
| ユーザディレクトリ | Windows: `%LOCALAPPDATA%/notebooklmclix/<user>/`。Unix 系: `~/.local/share/notebooklmclix/<user>/` |
| 正本ストア | `<ユーザディレクトリ>/store/` |
| Workspace記録 | `<ユーザディレクトリ>/workspaces.yml` |
| Workspaceトップ | `<ユーザディレクトリ>/workspaces/` |

---

## 3. 正本ストア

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

- Notebook は `<notebook_id>` 単位、Source は `<source_id>` 単位に 1 箇所だけ置くこと。
- 正本の有無および最新世代の判定は、成果物種別ディレクトリ内の WorkspaceID 最大のファイルで行うこと。
- 観察上 Notebook / Source が消えても、正本を削除しないこと。

---

## 4. 観察 Workspace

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

- Workspace に置くのは一覧・リレーション・計画・進捗・報告のみとすること。
- 一時ファイル（`*_temp.yml`）は観察時点の一覧、一時なしのファイル（`notebook_list.yml` / `source_list.yml`）は取得後時点の一覧とすること。取得後の再取得に失敗したときは、観察時点の内容を一時なしのファイルへ書くこと。
- 一時ファイルは削除しないこと（同一 Workspace 内の観察時点と取得後時点を後から比較できるようにするため）。

---

## 5. WorkspaceID の採番

| 項目 | 要求 |
|------|------|
| 採番 | 観察の開始時に、Workspace記録上の最大 WorkspaceID + 1（記録が空なら `1`）を用いること |
| 確定 | 候補または観察上の削除が 1 件以上あるときに限り、当該 Workspace を Workspace記録へ登録すること |
| 破棄 | 初回以外で候補も削除も無いときは、当該 Workspace のディレクトリを作らない（既に作っていれば残さない）こと。WorkspaceID を消費しないこと |
| 世代ファイル名 | 取得を実行した Workspace の WorkspaceID を世代ファイル名に用いること |

---

## 6. 各ファイルの記録内容

内部キーの詳細な構造は実装で定めてよいが、次の情報が失われないこと。

### 6.1 設定・記録

| ファイル | 記録内容 |
|---|---|
| `config.yaml` | `user` |
| `workspaces.yml` | 確定した Workspace の一覧。各要素は WorkspaceID、作成時刻、取得を実行したか、残候補があったか |

### 6.2 観察

| ファイル | 記録内容 |
|---|---|
| `notebook_list.yml` / `notebook_list_temp.yml` | `list --json --no-truncate` の各 Notebook の全属性（`id` / `title` / `is_owner` / `role` / `created_at` / `last_viewed_at` / `modified_at`）と件数、観察時刻 |
| `source_list.yml` / `source_list_temp.yml` | `source list --notebook <notebook_id> --json` の各 Source の全属性（`id` / `title` / `type` / `url` / `status` / `created_at` 等）を、どの Notebook で得たかが分かる形で保持したものと件数、観察時刻 |
| `notebook_relation.yml` | 当該 Notebook に属する `source_id` の一覧（所属の正）。取得元の操作と観察時刻 |

### 6.3 候補・計画・進捗

| ファイル | 記録内容 |
|---|---|
| `notebook_candidates.yml` / `source_candidates.yml` | 正本を持たない（未所持）実体の ID と、観察された変更キー |
| `notebook_candidates_updated.yml` / `source_candidates_updated.yml` | 正本があり変更キーが変化した実体の ID と、最新世代ファイルの変更キーおよび観察された変更キー |
| `notebook_plan.yml` / `source_plan.yml` | 実行対象の ID の一覧、適用した制限、取得予定件数、残候補の ID と件数 |
| `notebook_progress.yml` / `source_progress.yml` | 計画の各項目について、ID、結果（成功／失敗）、追加した世代ファイルのパス、失敗時の理由、実行時刻 |

- 候補ファイルは未所持と変化を分けて記録すること。計画は両者を合わせた集合から作ること。
- 計画は確定後に変更しないこと。実行は計画ファイルに載った ID だけを対象とすること。

### 6.4 正本の世代ファイル

いずれの世代ファイルも、成果物本体に加えて次を持つこと。

| 項目 | 要求 |
|------|------|
| WorkspaceID | 取得を実行した Workspace の WorkspaceID |
| 取得時刻 | 取得した時刻 |
| 取得元 | 実行した NLM_PY の操作種別 |
| 変更キー | 取得時に観察された変更キーの値。取得済／未取得の判定に用いる |

| ファイル | 成果物本体 |
|---|---|
| `notebook_metadata/<WorkspaceID>.yml` | `metadata --notebook <notebook_id> --json` の出力全体 |
| `notebook_summary/<WorkspaceID>.yml` | `summary --notebook <notebook_id> --json` の `summary` の値 |
| `source_fulltext/<WorkspaceID>.yml` | `source fulltext <source_id> --notebook <notebook_id> --json` の出力全体 |
| `source_content/<WorkspaceID>.yml` | `source get <source_id> --notebook <notebook_id> --json` の出力全体 |

- `metadata` 内の `sources` 配列は `id` を持たないため、所属の根拠に使わないこと。メタデータ本体は成果物として正本に保存すること。

### 6.5 報告

| ファイル | 記録内容 |
|---|---|
| `plan_report.yml` | 取得予定 Notebook 数、取得予定 Source 数 |
| `execution_report.yml` | 取得済 Notebook 数・取得予定 Notebook 数・その比、取得済 Source 数・取得予定 Source 数・その比。取得予定が 0 件のときの比は値を持たせない |
| `statistics.yml` | 取得済 Notebook 数、未取得 Notebook 数、取得済 Source 数、未取得 Source 数 |
| `notebook_fetched.yml` | 取得済 Notebook の一覧。出どころは `notebook_metadata/` の最新世代ファイル |
| `notebook_unfetched.yml` | 未取得 Notebook の一覧。出どころは `notebook_list.yml` の該当エントリ（`id` / `title` / `created_at` / `last_viewed_at` / `modified_at` / `is_owner` / `role`） |
| `source_fetched.yml` | 取得済 Source の一覧。出どころは `source_content/` の最新世代ファイルの `source` |
| `source_unfetched.yml` | 未取得 Source の一覧。出どころは `source_list.yml` の該当エントリ（`id` / `title` / `type` / `url` / `status` / `created_at` 等） |

- 報告は上記の観察ファイルと正本からの計算だけで作り、リモート操作を発生させないこと。
- 観察に現れないが正本にだけある実体は、取得済にも未取得にも数えないこと。

---

## 7. 配置図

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

---

## 8. 非要求（現行スコープ外）

- 古い世代ファイルの削除・保持期間の管理（現行要求では削除しない）
- 成果物の圧縮・外部ストレージへの同期
- 複数 `user` の同時実行制御
