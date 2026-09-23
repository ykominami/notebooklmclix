# 外部仕様書 — `NotebookCreationList` クラス

**完全修飾名**: `notebooklmclix.notebookcreationlist.NotebookCreationList`
**種別**: 通常クラス

本書は `docs/req/detail_2` の領域別定義、`forward-gen-cli-external-spec` のクラスフレームワーク規則、および `yklibpy` 契約に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| モジュール名 | クラス名の小文字 `notebookcreationlist` | パッケージ分割 |
| エンコーディング | UTF-8 | 未指定 |

## 1. 概要

ファイル名 `notebook_creation_list.tsv` の読み書きを行う。責務外: 取得パイプライン全体の順序。

## 2. フレームワーク上の位置付け

- **命名根拠**: ファイル名の PascalCase（`workspaces.yml` のみ `WorkspacesFile`）
- **必須責務**: パス保持、存在確認、読取、書込
- **基底クラス**: なし
- **依存クラス**: 親ディレクトリクラス

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `pathlib.Path` | 合成 | パス保持 |
| `UserDir` | 参照 | 親ディレクトリ |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値 / 値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `FILENAME` | 定数 | `str` | `notebook_creation_list.tsv` | ファイル名 | 不可 |
| `path` | インスタンス属性 | `Path` | コンストラクタ引数 | 絶対パス | 生成後は不可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | パスを保持する |
| `exists` | インスタンス | ファイルの存在を返す |
| `read` | インスタンス | 内容を構造化して返す |
| `write` | インスタンス | 内容を書き込む |

## 6. 公開メソッド仕様

### 6.1 `__init__`

- **シグネチャ**: `__init__(self, path: Path) -> None`
- **種別**: インスタンスメソッド
- **前提条件**: `path` が `None` でないこと
- **引数**: `path` — `notebook_creation_list.tsv` の絶対パス
- **戻り値**: なし
- **処理**: `self.path` を保持する
- **状態変化・副作用**: なし
- **例外・エラー**: なし

### 6.2 `exists`

- **シグネチャ**: `exists(self) -> bool`
- **種別**: インスタンスメソッド
- **戻り値**: 通常ファイルが存在するとき `True`
- **例外・エラー**: なし

### 6.3 `read`

- **シグネチャ**: `read(self) -> list[list[str]] \| None`
- **種別**: インスタンスメソッド
- **前提条件**: なし
- **戻り値**: 各行 3 列の配列。ファイルが無ければ `None`
- **処理**: UTF-8 で TSV を読む。ファイルが無ければ `None`。空ファイルは空の `list`
- **状態変化・副作用**: なし
- **例外・エラー**: デコード失敗、または列数が 3 でない行は `ValueError(path)`

### 6.4 `write`

- **シグネチャ**: `write(self, data: list[list[str]]) -> None`
- **種別**: インスタンスメソッド
- **前提条件**: なし
- **引数**: `data` — 各行が `<notebook_id>` / `<Notebookインデックス>` / `<WorkspaceID>` の 3 列
- **戻り値**: なし
- **処理**: 親ディレクトリが無ければ作成し、UTF-8 の TSV で上書きする
- **状態変化・副作用**: ファイルを作成または置換する
- **例外・エラー**: 書込失敗は `OSError`

## 7. 入出力・永続化

- ファイル名: `notebook_creation_list.tsv`
- 親: `UserDir`
- フォーマット: `<notebook_id>\t<Notebookインデックス>\t<WorkspaceID>`
- 利用: 読取・書込

## 9. 不変条件・状態遷移

- `path` はコンストラクタ後に変わらない
- `write` 成功後は `exists()` が `True` で `read()` が書いた内容と一致する

## 本仕様書で定義する事項

| 項目 | 決定内容 |
|---|---|
| 完全修飾名のモジュール | クラス名をすべて小文字にしたモジュール |
| I/O 契約 | UTF-8 TSV。`read` / `write` は各行 3 列の `list[list[str]]` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| ファイル処理 | `notebooklmclix.notebookcreationlist.NotebookCreationList` |
