# 外部仕様書 — `ConfigNotebooklmclix` クラス

**完全修飾名**: notebooklmclix.confignotebooklmclix.ConfigNotebooklmclix
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| パス解決の詳細型 | `pathlib.Path` を公開属性として保持 | 文字列のみ |

## 1. 概要

`コンフィグディレクトリ`（`Windows: `%APPDATA%/notebooklmclix/` / Unix: `~/.config/notebooklmclix/``）を処理するディレクトリクラス。親ディレクトリの作成を含む存在確認・作成・パス解決を担当する。

利用者: `CommandSetup` / `CommandReport` / `WorkspaceManager` / `OriginalStore` / `Planner` / `Reporter` など I/O を行うクラス。

責務外: YAML 内容の解釈、NLM_PY 呼び出し、成果物の複製。

## 2. フレームワーク上の位置付け

`<DirPascalCase>`。ディレクトリ名を `PascalCase` へ変換した名前（衝突時は親接頭辞）。インスタンスメソッドを定義してよい。基底クラスは無し。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `pathlib.Path` | 参照 | パス操作 |
| `（OS コンフィグルート）` | 参照 | 親ディレクトリ（論理） |
| `AppConfigx` | 参照 | パス断片・既定値 |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `path` | インスタンス属性 | `Path` | コンストラクタ引数 | 当該ディレクトリの絶対パス | 参照可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | パスを保持する |
| `ensure_exists` | インスタンス | 親を含めディレクトリを作成する |
| `exists` | インスタンス | 存在可否を返す |

## 6. 公開メソッド仕様

### 6.1 `__init__`

**シグネチャ**: `__init__(path: Path) -> None`

処理: `path` を保持する。

### 6.2 `ensure_exists`

**シグネチャ**: `ensure_exists() -> None`

処理: 必要な親ディレクトリを含め作成する（`req_of_file_and_dir` の作成規則）。

副作用: ファイルシステム上にディレクトリを作成し得る。

### 6.3 `exists`

**シグネチャ**: `exists() -> bool`

処理: ディレクトリの存在可否を返す。

## 7. 入出力・永続化

| 種別 | 対象 |
|---|---|
| ディレクトリ | `Windows: `%APPDATA%/notebooklmclix/` / Unix: `~/.config/notebooklmclix/`` |

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 作成失敗 | 呼び出し元へ失敗を返す／例外を伝播 | 呼び出し元が `1` 等へ写す |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| ディレクトリ処理 | `src/notebooklmclix/confignotebooklmclix.py` |
