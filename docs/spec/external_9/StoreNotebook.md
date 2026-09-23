# 外部仕様書 — `StoreNotebook` クラス

**完全修飾名**: `notebooklmclix.storenotebook.StoreNotebook`  
**種別**: 通常クラス

本書は `docs/req/detail_9` の領域別定義、`forward-gen-cli-external-spec` のクラスフレームワーク規則、および `yklibpy` 契約に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| モジュール名 | クラス名の小文字 `storenotebook` | パッケージ分割 |

## 1. 概要

<正本個別Notebookディレクトリ> を扱う。責務外: 配下の成果物種別ディレクトリ `NotebookMetadata` / `NotebookSummary` の世代ファイル解釈。

## 2. フレームワーク上の位置付け

- **命名根拠**: ディレクトリ用語の PascalCase
- **必須責務**: パス保持、存在確認、作成
- **基底クラス**: なし
- **依存クラス**: 親ディレクトリクラス（参照）

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `pathlib.Path` | 合成 | パス保持 |
| `StoreNotebooks` | 参照 | 親パス |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値 / 値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `path` | インスタンス属性 | `Path` | コンストラクタ引数 | 絶対パス | 生成後は不可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | パスを保持する |
| `exists` | インスタンス | ディレクトリの存在を返す |
| `mkdir` | インスタンス | 親を含めて作成する |

## 6. 公開メソッド仕様

### 6.1 `__init__`

- **シグネチャ**: `__init__(self, path: Path) -> None`
- **種別**: インスタンスメソッド
- **前提条件**: `path` が `None` でないこと
- **引数**: `path` — `store/notebooks/<notebook_id>/`
- **戻り値**: なし
- **処理**: `self.path` を保持する
- **状態変化・副作用**: なし（作成はしない）
- **例外・エラー**: なし

### 6.2 `exists`

- **シグネチャ**: `exists(self) -> bool`
- **種別**: インスタンスメソッド
- **戻り値**: ディレクトリが存在するとき `True`
- **処理**: `Path.is_dir()`
- **例外・エラー**: なし

### 6.3 `mkdir`

- **シグネチャ**: `mkdir(self) -> None`
- **種別**: インスタンスメソッド
- **戻り値**: なし
- **処理**: 親を含めて作成する。既存なら何もしない
- **状態変化・副作用**: ディレクトリを作り得る
- **例外・エラー**: 権限不足等は `OSError`

## 7. 入出力・永続化

- 配置: `store/notebooks/<notebook_id>/`
- 親: `StoreNotebooks`
- 子: `NotebookMetadata` ディレクトリ、`NotebookSummary` ディレクトリ
- 子の実体: `notebook_metadata/<WorkspaceID>.yml`、`notebook_summary/<WorkspaceID>.yml` の世代ファイル

## 9. 不変条件・状態遷移

- `path` はコンストラクタ後に変わらない
- `mkdir` 成功後は `exists()` が `True`

## 本仕様書で定義する事項

| 項目 | 決定内容 |
|---|---|
| 完全修飾名のモジュール | クラス名をすべて小文字にしたモジュール |
| I/O 契約 | ディレクトリは `exists` / `mkdir` |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| ディレクトリ処理 | `notebooklmclix.storenotebook.StoreNotebook` |
