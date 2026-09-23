# 外部仕様書 — `ConfigNotebooklmclix` クラス

**完全修飾名**: `notebooklmclix.config_notebooklmclix.ConfigNotebooklmclix`
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク、[req_of_file_and_dir.md](../detail_10/req_of_file_and_dir.md)、および `yklibpy` 外部仕様に基づく。現行アプリ実装は根拠としない。

## 1. 概要

コンフィグディレクトリ（Windows: `%APPDATA%/notebooklmclix/`。Unix 系: `~/.config/notebooklmclix/`）を扱う。

利用者: `CommandSetup`、`Notebooklmclix`。

責務外: `config.yaml` の内容（除外ファイルのため対応クラスなし）。リモート操作。

## 2. フレームワーク上の位置付け

ディレクトリ名 `notebooklmclix` が `Notebooklmclix` と衝突するため、親（コンフィグ配置）を接頭辞にした。インスタンスメソッドを定義してよい。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|--------|------|------|
| `AppConfigx` | 参照 | プロジェクト名 |
| `yklibpy.db.appstore.AppStore` | 参照 | OS 別コンフィグ根 |
| `pathlib.Path` | 参照 | パス |

## 4. 公開属性・定数

| 名前 | 種別 | 型 | 既定値または値域 | 意味 | 変更可否 |
|------|------|----|------------------|------|----------|
| `path` | インスタンス属性 | `pathlib.Path` | コンストラクタ引数 | 対象ディレクトリ | 参照可 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|------|------|------|
| `__init__` | インスタンス | パスを保持する |
| `ensure` | インスタンス | 無ければ作成する |
| `exists` | インスタンス | 存在判定 |

## 6. 公開メソッド仕様

### 6.1 `__init__`

**シグネチャ**: `__init__(self, path: pathlib.Path) -> None`

引数: `path` — `None` 不可。処理: パスを保持し、この時点では作成しない。

### 6.2 `ensure`

**シグネチャ**: `ensure(self) -> None`

処理: 無ければ親を含めて作成する。既存なら何もしない。例外: `OSError` を伝播する。

### 6.3 `exists`

**シグネチャ**: `exists(self) -> bool`

## 7. 入出力・永続化

ディレクトリ作成のみ。`config.yaml` は `AppStore` が扱う。

## 9. 不変条件・状態遷移

`ensure` は既存エントリを削除しない。

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|------|------|------------|
| 公開メソッドの呼び出し | プロセスは終了しない | なし |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|------|-------------------|
| コンフィグディレクトリ | `notebooklmclix.config_notebooklmclix` |

## 本仕様書で定義する事項

- ディレクトリ名 `notebooklmclix` とアプリ調停クラスの衝突を、接頭辞 `Config` で回避する
