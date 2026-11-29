# 外部仕様書 — `Fetcher` クラス

**完全修飾名**: notebooklmclix.fetcher.Fetcher
**種別**: 通常クラス

本書は Python CLI クラスフレームワーク規則、要求定義（`req_of_terms` / `req_of_file_and_dir` / `req_of_sub_command` / `req_inner_arch` / `req_of_logging`）、および `yklibpy` 外部仕様に基づく。現行実装・ソースコードを正としない。

## 1. 概要

NLM_PY のみを扱い、ファイルへ書かない。

## 2. フレームワーク上の位置付け

追加ドメインクラス。

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `AppConfigx.NLM_PY_CMD` | 参照 | コマンド起動 |
| 外部プロセス実行（`yklibpy.Command` 等） | 委譲 | 実行 |

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `login` | クラスメソッド | ログイン確認 |
| `list_notebooks` | クラスメソッド | `list --json --no-truncate` |
| `list_sources` | クラスメソッド | `source list --notebook <id> --json` |
| `fetch_notebook_metadata` | クラスメソッド | `metadata` |
| `fetch_notebook_summary` | クラスメソッド | `summary` |
| `fetch_source_fulltext` | クラスメソッド | `source fulltext` |
| `fetch_source_content` | クラスメソッド | `source get` |

## 6. 公開メソッド仕様

### 6.1 `login`

出力に `Already logged in.` を含むときは既ログインとし追加操作しない。

### 6.2 認証再試行

ログイン確認以降の認証失敗は、当該操作について `login` 1 回と再試行 1 回まで。再び失敗したら呼び出し元へ失敗を返す。

### 6.3 その他取得系

JSON 出力を返し、ファイルへは書かない。未変化項目は Orchestrator が呼ばない。

## 7. 入出力・永続化

| 種別 | 対象 |
|---|---|
| 外部コマンド | NLM_PY（`uv tool run --from notebooklm-py notebooklm`） |

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| NLM 呼び出し | `src/notebooklmclix/fetcher.py` |
