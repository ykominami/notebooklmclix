# 用語の定義

**文書 ID**: `req_of_terms`

本書は詳細要求（`req_of_*.md`）で用いる用語を定義する。上位要求は [../consideration_10/req_arch.md](../consideration_10/req_arch.md) とし、本書はそれに反しない。サブコマンドは [req_of_sub_command.md](req_of_sub_command.md) に従う。

## 1. 全体

- **プロジェクト名**: `notebooklmclix`
- **コマンド**: 本ツールの実行コマンド。コマンド名は `notebooklmclix`
- **NLM_PY コマンド**: `uv tool run --from notebooklm-py notebooklm`。リモート操作はすべてこのコマンド経由で行い、JSON 出力を用いる
- **リモート**: Google NotebookLM 側の状態
- **ユーザ**: `setup` サブコマンドで指定された名前(user)で内部で識別されるアカウント

## 2. 設定と格納場所

- **コンフィグディレクトリ**:
  - Windows: `%APPDATA%/notebooklmclix/`
  - Unix 系: `~/.config/notebooklmclix/`
- **コンフィグファイル**: `config.yaml`
  (キー: `user`)
- **ユーザディレクトリ**:
  - Windows: `%LOCALAPPDATA%/notebooklmclix/<user>/`
  - Unix 系: `~/.local/share/notebooklmclix/<user>/`
- **正本ストア**: `<ユーザディレクトリ>/store/`。成果物の唯一の置き場
- **Workspaceトップ**: `<ユーザディレクトリ>/workspaces/`
- **Workspace記録**: `<ユーザディレクトリ>/workspaces.yml`。確定した Workspace の記録

## 3. Notebook と Source

- **Notebook**: リモートの Notebook。`notebook_id` で同一性を判定する
- **Source**: Notebook に属する Source。`source_id` で同一性を判定する
- **所属**: ある Notebook にどの Source が属するかの関係。正は `source list` の結果
- **成果物**: ローカルへ取る次の 4 種。実体ごとに 1 ファイルとする
  - **Notebookメタデータ**: `metadata` の出力
  - **Notebook要約**: `summary` の出力のうち `summary` の値
  - **Sourceフルテキスト**: `source fulltext` の出力
  - **Source内容**: `source get` の出力

## 4. 観察と正本

- **観察**: ある時点のリモート状態を `list` と `source list` で取り、Workspace へ書くこと
- **観察 Workspace**（以下 **Workspace**）: 1 回の観察と、それに基づく計画・進捗・報告を置くディレクトリ
- **WorkspaceID**: 1 から始まる整数をゼロ埋めしない十進文字列にしたもの（`1`, `2`, …）。観察側ではディレクトリ名、正本側では世代ファイル名に使う
- **確定**: 観察した Workspace を Workspace記録へ登録し、その WorkspaceID を消費すること
- **成果物種別ディレクトリ**: 成果物ファイルに 1 対 1 に対応するディレクトリ。`notebook_metadata` / `notebook_summary` / `source_fulltext` / `source_content` の 4 種
- **世代ファイル**: 成果物種別ディレクトリ内の `<WorkspaceID>.yml`。追加のみ行い、上書きも削除もしない
- **最新世代ファイル**: ある成果物種別ディレクトリ内で WorkspaceID が最大の世代ファイル

## 5. 変更検知と計画

- **変更キー**: 同一実体が変化したかを判定する値
  - Notebook: `list` 上の `id` と `modified_at`。ただし `last_viewed_at` と `modified_at` が同一値のときは変更されたと見なさない
  - Source: `source list` 上の出現と、そこで得られる属性（`id` / `title` / `type` / `url` 等）
- **未所持**: 当該実体の成果物種別ディレクトリに世代ファイルが 1 つも無い状態
- **変化**: 正本はあるが、最新世代ファイルの変更キーと観察された変更キーが異なる状態
- **候補**: 未所持または変化により取得対象になり得る実体
- **取得計画**（以下 **計画**）: 候補へ制限を適用して確定した取得対象。実行は計画に載ったものだけを対象とする
- **制限**: 一度に取る Source の個数の上限。未所持または変更検知済みの Source に対する先頭 N 件
- **残候補**: 制限により計画へ載らなかった候補。次回の実行で続ける
- **進捗**: 計画の各項目の実行結果

## 6. 報告

- **取得済**: 最新観察の一覧に存在し、その変更キーに対応する成果物の世代ファイルが、当該実体の 2 種ともそろっている状態
  - Notebook: `notebook_metadata` と `notebook_summary`
  - Source: `source_fulltext` と `source_content`
- **未取得**: 最新観察の一覧に存在し、取得済でない状態（正本が無い、片方だけ、変更キーが変化している）
- **計画報告**: 取得予定の Notebook 数と Source 数
- **実行報告**: 取得済数・取得予定数・その比
- **統計情報**: 取得済 Notebook 数、未取得 Notebook 数、取得済 Source 数、未取得 Source 数
- **メタデータ報告**: 取得済／未取得の Notebook・Source の一覧

## 7. ログイン

- **ログイン確認**: 最初のリモート操作より前に 1 回だけ行う `login` の実行。出力が `Already logged in.` を含むときは既ログインとする
- **認証情報**: NLM_PY が持つ `storage_state.json`。本ツールは保存も複製もしない
