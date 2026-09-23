# アーキテクチャ

本書は [req_first.md](req_first.md) のやりたいこと・制約・考慮事項と、[req_base.md](req_base.md) のリモート操作を正とする。詳細な CLI 構文、設定パス、ファイル形式は本書では決めない。

## 1. 目的と制約

- Google NotebookLM から全ての Notebook と、各 Notebook に属する Source をローカルへ取る。
- 一度に取る Source の個数は制限できる。取り切れない分は次回へ残す。
- 成果物は次の 3 種を、実体ごとに 1 ファイルとする。
  - Notebook 要約
  - Source フルテキスト
  - Source 内容
- 同じ内容は重複して取得しない。同一実体の成果物を複数箇所へコピーしない。
- Notebook に含まれる Source の個数や `source_id` が変わったときは、その変化に対応するフルテキストと内容を取る。

## 2. 全体像

ローカル配置を 2 層に分ける。

| 層 | 役割 | 置くもの | 置かないもの |
|---|---|---|---|
| 正本ストア | 成果物の唯一の置き場 | ID 単位の要約、フルテキスト、内容 | 取得計画、観察スナップショット |
| 観察 Workspace | ある時点のリモート状態の観察 | 一覧、所属、計画、進捗 | 要約・フルテキスト・内容の実体 |

同一性は `notebook_id` / `source_id` で判定する。同じ ID で変更キーが変わっていなければ、リモート取得もローカル複製もしない。

```mermaid
flowchart LR
  nlm[NLM_PY] --> observe[Workspace観察]
  nlm --> store[正本ストア]
  observe -->|"idと変更キー"| decide{未所持または変化}
  decide -->|はい| store
  decide -->|いいえ| skip[取得しない]
```

観察上 Notebook / Source が消えても正本は消さない。他 Notebook と Source を共有し得る。

## 3. リモート操作とローカル成果物

NLM_PY コマンドは `uv tool run --from notebooklm-py notebooklm` とする。JSON 出力を用いる。

| 操作 | コマンド | ローカルの行き先 |
|---|---|---|
| Notebook 集合 | `list --json --no-truncate` | 観察の Notebook 一覧。再 `list` 失敗時は取得前の結果を書く |
| Notebook メタデータ | `metadata --notebook <notebook_id> --json` | Notebook の属性確認に使う。正本として保存するかは詳細要求で定める |
| Notebook 要約 | `summary --notebook <notebook_id> --json` の `summary` | 正本の Notebook 要約 1 ファイル |
| Source 所属 | `source list --notebook <notebook_id> --json` | 観察の Source 一覧と Notebook 所属。所属の正はこの操作 |
| Source フルテキスト | `source fulltext <source_id> --notebook <notebook_id> --json` | 正本のフルテキスト 1 ファイル |
| Source 内容 | `source get <source_id> --notebook <notebook_id> --json` | 正本の内容 1 ファイル |

`metadata` 内の `sources` 配列は `type` / `title` / `url` のみで `id` を持たないため、所属の最終根拠にしない。

## 4. 重複防止と変更検知

- Notebook の変更キーは `list` 上の `id` と `modified_at`。
- Source の変更キーは `source list` 上の出現と、得られる属性（`id` / `title` / `type` / `url` 等）。
- 正本があり変更キーが未変化なら、`summary` / `fulltext` / `get` を呼ばない。ファイルも増やさない。
- 正本が無いか変更キーが変わっているときだけ呼び、同一 ID の正本を上書きする。複製ディレクトリは作らない。
- `source list` で新たに現れた `source_id`、個数の増減、属性の変化は、未所持または変化としてフルテキストと内容の対象にする。

## 5. 制限付き取得

- 制限は未所持または変更検知済みの Source に対する先頭 N 件とする。省略時は当該対象の全件。
- 取り切れなかった候補は残し、次の実行で続ける。
- 制限があるときの Notebook 対象は、その N 件に 1 件以上寄与したもの、または `source list` が成功して空だったものとする。
- 候補も削除も無いとき（初回以外）は、新しい観察 Workspace を作らない。

終了の意味（詳細なコード値は詳細要求で定める）:

- エラーなし、残候補なし
- エラーなし、制限により候補が残る
- 取得中の失敗

## 6. ディレクトリ骨格

パスの OS 差やファイル名の確定は詳細要求へ送る。論理配置のみ定める。

```
<ユーザディレクトリ>
  <正本ストア>
    <Notebookトップ>
      <notebook_id>/
        要約
    <Sourceトップ>
      <source_id>/
        フルテキスト
        内容
  <Workspace記録>
  <Workspaceトップ>
    <WorkspaceID>/
      計画（候補・更新済・計画・進捗）
      <Notebookトップ>   一覧と所属（リレーション）のみ
      <Sourceトップ>     一覧のみ
```

- 正本: Notebook は `<notebook_id>` 単位、Source は `<source_id>` 単位に 1 箇所だけ置く。
- Workspace: 一覧・リレーション・計画・進捗のみ。成果物をコピーしない。

## 7. 未確定事項

`req_first` / `req_base` に無いため、本書では決めない。

- CLI のサブコマンド分割とオプション名
- 設定ファイルの置き場とユーザ識別
- `metadata` 出力を正本として保存するか
- 進捗・一覧・計画のファイル形式とファイル名
- 終了コードの数値
- ロギングの実装方法
