# 外部仕様書 — `Clix` クラス

**完全修飾名**: `notebooklmclix.clix.Clix`
**種別**: 通常クラス

本書は `docs/req/detail_2` の領域別定義、`forward-gen-cli-external-spec` のクラスフレームワーク規則、および `yklibpy` の `Cli` 契約に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| 「取得」の CLI 名 | `fetch` | `get` / `acquire` |
| メソッド種別 | クラスメソッド | インスタンスメソッド |
| CLI 説明文 | `"NotebookLM CLI"` | パッケージ `description` |

## 1. 概要

`yklibpy.Cli` を使い、`setup` / `fetch` の構文、引数、オプション、ハンドラ対応を定義する。責務外: 各サブコマンドの実処理。

## 2. フレームワーク上の位置付け

- **命名根拠**: フレームワーク必須クラス `Clix`
- **必須責務**: 全サブコマンドの CLI 境界定義
- **基底クラス**: なし
- **依存クラス**: `yklibpy.cli.cli.Cli`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.cli.cli.Cli` | 合成 | パーサ構築と `parse_args` の委譲 |

## 4. 公開属性・定数

なし。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `setup_parser` | クラスメソッド | 全サブコマンドを登録した `Cli` を返す |
| `parse_args` | クラスメソッド | プロセス引数を解析する |

## 6. 公開メソッド仕様

### 6.1 `setup_parser`

- **シグネチャ**: `setup_parser(cls) -> Cli`
- **種別**: クラスメソッド
- **前提条件**: なし
- **引数**: なし
- **戻り値**: サブコマンド登録済みの `Cli`
- **処理**:
  1. `Cli("NotebookLM CLI")` を生成する
  2. `get_subparsers(name="subcommand")` で必須サブパーサを作る
  3. `setup` に `--user`（省略可、`str`、既定 `None`）を登録する
  4. `fetch` に `--limit`（省略可、1 以上の `int`、既定 `None`）を登録する。1 未満は `argparse.ArgumentTypeError`
- **状態変化・副作用**: なし（返した `Cli` 内部にパーサを構築する）
- **例外・エラー**: `--limit` が 1 未満、または整数でないときは `argparse` が用法を出して `SystemExit`

### 6.2 `parse_args`

- **シグネチャ**: `parse_args(cls, cli: Cli) -> argparse.Namespace`
- **種別**: クラスメソッド
- **前提条件**: `cli` が `setup_parser` 済みであること
- **引数**: `cli` — 設定済み `Cli`
- **戻り値**: `subcommand` と各オプションを持つ `argparse.Namespace`
- **処理**: `cli.parse_args()` に委譲する（`sys.argv` を解析する）
- **状態変化・副作用**: `cli.args` を更新する
- **例外・エラー**: 用法不正時は `SystemExit`（標準エラーへ用法を出す）

## 本仕様書で定義する事項

| 項目 | 決定内容 |
|---|---|
| 「取得」 | サブコマンド名 `fetch` |
| サブパーサ名 | `subcommand` |

## 8. CLI 境界

構文: `notebooklmclix <subcommand> [options]`

| サブコマンド | オプション | 省略時 |
|---|---|---|
| `setup` | `--user <username>` | 環境変数 `USERNAME` の値（`CommandSetup` が補う） |
| `fetch` | `--limit <N>`（`N` は 1 以上の整数） | 未所持・変更検知済み Source の全件 |

## 10. エラー処理・終了コード

| 事象 | 挙動 | 終了コード |
|---|---|---|
| 用法不正 | 標準エラーへ用法 | `SystemExit`（通常 `2`） |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| CLI 境界 | `notebooklmclix.clix.Clix` |
