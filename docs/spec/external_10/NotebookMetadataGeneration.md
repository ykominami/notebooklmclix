# 外部仕様書 — `NotebookMetadataGeneration` クラス

**完全修飾名**: notebooklmclix.notebookmetadatageneration.NotebookMetadataGeneration
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| YAML 内部キー構造 | 要求 6 章の必須情報を失わない範囲で実装が定めてよい | スキーマを本仕様で固定 |

## 1. 概要

`Notebookメタデータ世代` ファイル（`<WorkspaceID>.yml`）を読み書きするファイル処理クラス。記録内容: `metadata --json` 全体＋WorkspaceID／取得時刻／取得元／変更キー。

利用者: `WorkspaceManager` / `OriginalStore` / `Planner` / `Reporter` / `CommandReport` など。

責務外: NLM_PY 呼び出し、ディレクトリ階層の採番方針そのもの。

## 2. フレームワーク上の位置付け

`<FilePascalCase>`。ファイル名を `PascalCase` へ変換（衝突時は接頭辞／`File` 接尾／`Generation`）。`config.yaml` は `<excl_file>` のため本クラス群に含めない。インスタンスメソッドを定義してよい。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `NotebookMetadata` | 参照 | 親ディレクトリ |
| `pathlib.Path` | 参照 | パス |
| YAML ライブラリ | 参照 | UTF-8（BOM 無し）読み書き |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|---|---|---|---|---|---|
| `path` | インスタンス属性 | `Path` | コンストラクタ引数 | 対象ファイルパス | 参照可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | パスを保持する |
| `read` | インスタンス | YAML を読み辞書等を返す |
| `write` | インスタンス | YAML を書く（規則: 追加のみ（上書き・削除禁止）） |

## 6. 公開メソッド仕様

### 6.1 `__init__`

**シグネチャ**: `__init__(path: Path) -> None`

### 6.2 `read`

**シグネチャ**: `read() -> dict | list | None`

処理: UTF-8（BOM 無し）で YAML を読む。不存在時の扱いは呼び出し側契約に従う。

### 6.3 `write`

**シグネチャ**: `write(data: dict | list) -> None`

処理: UTF-8（BOM 無し）で書く。世代ファイルは追加のみ。観察・計画・進捗・報告は同一 Workspace 内再計算の上書きを許す。

## 7. 入出力・永続化

| 種別 | 対象 |
|---|---|
| ファイル | `<WorkspaceID>.yml`（親: `NotebookMetadata`） |
| 記録内容 | `metadata --json` 全体＋WorkspaceID／取得時刻／取得元／変更キー |

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 読書き失敗 | 呼び出し元へ失敗を返す | 呼び出し元が `1` 等へ写す |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| ファイル処理 | `src/notebooklmclix/notebookmetadatageneration.py` |
