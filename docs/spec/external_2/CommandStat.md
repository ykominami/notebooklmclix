# 外部仕様書 — `CommandStat` クラス

**完全修飾名**: `notebooklmclix.commandstat.CommandStat`
**種別**: 通常クラス

本書は `docs/req/detail_2` の領域別定義、`forward-gen-cli-external-spec` のクラスフレームワーク規則、および `yklibpy` の `Command` 契約に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| `--total` の受け方 | 値 `on`\|`off`（省略時 `"off"`） | フラグ（指定で on） |
| Notebook の母集団 | `<Notebook生成一覧ファイル>` の全 `<notebook_id>` | 変更一覧にだけあるインデックスも含める |
| 「削除されていない」 | 各 `<Notebookインデックス>` の最新 `<Notebook状態>` が `D` でない（変更一覧に無いものは未削除） | 最新 Workspace の `notebook_list.yml` に存在する |
| `total=on` の Notebook | 生成一覧の全件（状態に関わらず） | 生成一覧 ∪ 変更一覧の全インデックス |
| 「最新のNotebook一覧ファイル」 | `workspaces.yml` の最大整数キーの Workspace にある `notebook_list.yml` | 生成一覧上の最大 `<WorkspaceID>` |
| 「一覧に含まれるSource」 | 数え上げ対象 Notebook のうち、最新 `notebook_list.yml` に `id` があるものについて、同一 Workspace の `NotebookRelation`（`source list` 導出）の所属件数を合計する。`metadata` 内 `sources` は使わない | `notebook_list.yml` 自体に Source は無いため解釈不能 / `source_list.yml` の全件 |
| `total=on` の Source | 最新一覧に残る所属だけを数える（履歴上の削除済み Source は含めない） | `<Source生成一覧ファイル>` / `<Source変更一覧ファイル>` から全件 |
| 2 行目以降の区切り | タブ | 要求文どおり空白 1 つ |
| 行の並び | `<Notebookインデックス>` 昇順 | 最新一覧の出現順 |
| タイトル欠落時 | 最新一覧に無ければ空文字列 | 最新 `NotebookProgress` の `title` |
| 終了コード | 成功 `0`、失敗 `1` | `fetch` と同じ `0` / `10` / `20` |

## 1. 概要

`stat` サブコマンドの処理を定義する。`<Notebook生成一覧ファイル>` と `<Notebook変更一覧ファイル>` から Notebook 総数を数え、最新の観察一覧と正本ストアから取得済件数を標準出力へ出す。責務外: 再取得、`check` の進捗行出力、ファイルの更新。

## 2. フレームワーク上の位置付け

- **命名根拠**: `Command` + `Stat`
- **必須責務**: `stat` の処理
- **基底クラス**: `yklibpy.command.command.Command`
- **依存クラス**: `Config`, `NotebookCreationList`, `NotebookChangeList`, `WorkspacesFile`, `Workspace`, `NotebookList`, `NotebookRelation`, `StoreNotebook`, `StoreSource`, `NotebookMetadata`, `NotebookSummary`, `SourceFulltext`, `SourceContent`, `Notebooklmclix`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.command.command.Command` | 継承 | Command 契約 |
| `yklibpy.db.appstore.AppStore` | 参照 | シグネチャ上受け取る（本処理では使わない） |
| `notebooklmclix.config.Config` | 参照 | `user` の読取 |
| `notebooklmclix.notebookcreationlist.NotebookCreationList` | 参照 | Notebook 母集団とインデックス |
| `notebooklmclix.notebookchangelist.NotebookChangeList` | 参照 | 最新 `<Notebook状態>`（`D` 判定） |
| `notebooklmclix.workspacesfile.WorkspacesFile` | 参照 | 最新 WorkspaceID |
| `notebooklmclix.workspace.Workspace` | 参照 | 最新 Workspace ディレクトリ |
| `notebooklmclix.notebooklist.NotebookList` | 参照 | 最新一覧の `id` / `title` |
| `notebooklmclix.notebookrelation.NotebookRelation` | 参照 | Notebook に属する Source |
| `notebooklmclix.storenotebook.StoreNotebook` | 参照 | 正本 Notebook ディレクトリ |
| `notebooklmclix.storesource.StoreSource` | 参照 | 正本 Source ディレクトリ |
| `notebooklmclix.notebookmetadata.NotebookMetadata` | 参照 | 正本メタデータの有無 |
| `notebooklmclix.notebooksummary.NotebookSummary` | 参照 | 正本要約の有無 |
| `notebooklmclix.sourcefulltext.SourceFulltext` | 参照 | 正本フルテキストの有無 |
| `notebooklmclix.sourcecontent.SourceContent` | 参照 | 正本内容の有無 |
| `notebooklmclix.notebooklmclix.Notebooklmclix` | 参照 | `loggerx` 経由のログ |

## 4. 公開属性・定数

なし。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `execute` | クラスメソッド | `stat` を実行する |

## 6. 公開メソッド仕様

### 6.1 `execute`

- **シグネチャ**: `execute(cls, appstore: AppStore, args: argparse.Namespace) -> int`
- **種別**: クラスメソッド
- **前提条件**: `config.yml` から `<ユーザ>` が取れること（満たさなければ `1`）
- **引数**:
  - `appstore` — 未使用
  - `args.total` — `str`。値域 `on`\|`off`。省略時 `"off"`
- **戻り値**: `0` 成功、`1` 失敗
- **処理**:
  1. `Config` のキー `user` からユーザ名を取る。無ければ `error`（`user is not set`）して `1`
  2. `args.total` が `None` または空なら `"off"` とする。`on` / `off` 以外なら `error`（`invalid total`）して `1`
  3. `<ユーザディレクトリ>` の `notebook_creation_list.tsv` と `notebook_change_list.tsv` を読む。生成一覧が無ければ母集団は空。変更一覧が無ければ状態は全て未削除。`ValueError` なら `error`（`failed to read list`）して `1`
  4. 生成一覧の各行から `<notebook_id>` と `<Notebookインデックス>` を取る。同一 `<notebook_id>` が複数行なら後出を採用する
  5. 変更一覧を行順に読み、各 `<Notebookインデックス>` の最新 `<Notebook状態>` を採用する
  6. 数え上げ対象 Notebook を決める。`total=off` なら最新状態が `D` でないもの。`total=on` なら生成一覧の全件
  7. Notebook 総数は対象の個数。各対象について、正本の `notebook_metadata.yml` と `notebook_summary.yml` が両方あれば取得済とする
  8. `workspaces.yml` の最大整数キーを最新 WorkspaceID とする。キーが無ければ最新一覧は空として続行する。ディレクトリが無い、または `notebook_list.yml` が `dict` / `list` として読めなければ `error`（`failed to read list`）して `1`。ファイルが無ければ空一覧
  9. 対象 Notebook のうち、最新 `notebook_list.yml` に `id` があるものについて、同一 Workspace の `notebook_relation.yml` から属する `source_id` を取る（無ければ 0 件）。metadata 内の `sources` は使わない。Source 総数はその所属件数の総和。属する取得済みは、そのうち正本に `source_fulltext.yml` と `source_content.yml` が両方ある件数
  10. 標準出力 1 行目に `<取得済Notebook数>/<Notebook総数> <取得済Source数>/<Source総数>` を出す（空白 1 つ。コマンド結果。ログではない）
  11. 対象 Notebook を `<Notebookインデックス>` 昇順で、`<notebook_id>\t<notebook_title>\t<Notebookに属する取得済みSource数>/<Notebookに属するSource数>` を 1 行ずつ出す（タブ区切り）。`notebook_title` は最新一覧の `title`。一覧に無ければ空文字列。一覧に無い Notebook の所属 Source 数は `0/0`
  12. `info`（`stat done`）して `0`
- **状態変化・副作用**: ファイルを変更しない。結果は標準出力、進捗・失敗は `Notebooklmclix.loggerx`
- **例外・エラー**: 一覧の `ValueError` は `failed to read list`。`error` して `1`。独自に `Loggerx` を初期化しない

## 本仕様書で定義する事項

| 項目 | 決定内容 |
|---|---|
| 完全修飾名のモジュール | `notebooklmclix.commandstat` |
| `--total` | `on`\|`off`、省略時 `off` |
| Notebook 総数 | 生成一覧を母集団とし、`off` は最新状態が `D` でない件、`on` は全件 |
| 取得済 | 正本に必要ファイルが両方ある（Notebook = metadata + summary、Source = fulltext + content） |
| Source 総数 | 対象 Notebook のうち最新 `notebook_list.yml` に含まれるものについて、`NotebookRelation` の所属件数の総和 |
| 出力 | 1 行目は空白区切りの集計。以降はタブ区切りの 1 Notebook 1 行（コマンド結果。ログではない） |
| `stat` に `--ws` は無い | Workspace 指定は `check` のみ。本コマンドは最新 Workspace の一覧を参照する |

## 7. 入出力・永続化

- 入力: `notebook_creation_list.tsv`、`notebook_change_list.tsv`、`workspaces.yml`、最新 Workspace の `notebook_list.yml` / 各 `notebook_relation.yml`、正本ストアの成果物（存在確認のみ）
- ログ: `Notebooklmclix.loggerx` 経由。完了（`info`）、読取失敗（`error`）

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 出力成功（総数 0 も含む） | INFO | `0` |
| ユーザ未設定・`--total` 不正・読取失敗 | ERROR | `1` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| stat 処理 | `notebooklmclix.commandstat.CommandStat` |
