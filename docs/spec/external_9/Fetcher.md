# 外部仕様書 — `Fetcher` クラス

**完全修飾名**: `notebooklmclix.fetcher.Fetcher`
**種別**: 通常クラス

本書は `docs/req/detail_9` の領域別定義と [req_inner_arch.md](../../req/detail_9/req_inner_arch.md) に基づく。ソースコードは根拠にしない。

## 未確定事項

| 項目 | 採用した案 | 他の候補 |
|---|---|---|
| メソッド種別 | インスタンスメソッド | クラスメソッド |
| 実行手段 | `yklibpy.Command.run_command` を合成 | 直接 `subprocess` |

## 1. 概要

個別 Notebook / Source を `<NLM_PYコマンド>` で取得する。責務外: 正本パスの決定、観察 YAML の書込、計画立案。未変化なら手順 8–9 は Orchestrator が呼ばない。

## 2. フレームワーク上の位置付け

- **命名根拠**: [req_inner_arch.md](../../req/detail_9/req_inner_arch.md)
- **必須責務**: 手順 2（`list`）, 6, 8, 9, 12（再 `list`）
- **基底クラス**: なし
- **依存クラス**: `yklibpy.command.command.Command`、`AppConfigx`

## 3. 依存関係

| 依存先 | 関係 | 用途 |
|---|---|---|
| `yklibpy.command.command.Command` | 合成 | `run_command` |
| `AppConfigx.NLM_PY_COMMAND` | 参照 | コマンド先頭 |
| `Notebooklmclix` | 参照 | `logger` |

## 4. 公開属性・定数

なし。

## 5. 公開メソッド一覧

| 名前 | 種別 | 概要 |
|---|---|---|
| `__init__` | インスタンス | `Command` を保持する |
| `list_notebooks` | インスタンス | 手順 2 / 12。`list --json --no-truncate` |
| `source_list` | インスタンス | 手順 6。`source list --notebook <id> --json` |
| `metadata` | インスタンス | 手順 8。`metadata --notebook <id> --json` |
| `summary` | インスタンス | 手順 8。`summary --notebook <id> --json` |
| `fulltext` | インスタンス | 手順 9。`source fulltext <source_id> --notebook <id> --json` |
| `get` | インスタンス | 手順 9。`source get <source_id> --notebook <id> --json` |

## 6. 公開メソッド仕様

各取得メソッドは JSON を `dict` または `list` にパースして返す。失敗（非 0、タイムアウト、JSON 不正）は `None`。

- `list_notebooks(self) -> dict \| list \| None`
- `source_list(self, notebook_id: str) -> dict \| list \| None` — 失敗時は呼び出し側が `warning` し、空リスト扱いしない。所属の正はこの操作
- `metadata(self, notebook_id: str) -> dict \| list \| None`
- `summary(self, notebook_id: str) -> dict \| list \| None` — `summary` キーがあればそれを正本の要約とする
- `fulltext(self, source_id: str, notebook_id: str) -> dict \| list \| None`
- `get(self, source_id: str, notebook_id: str) -> dict \| list \| None`

`metadata` 内 `sources` は所属の根拠に使わない。手順 8–9 を未変化で呼ばない判定は Orchestrator が行う。

## 7. 入出力・永続化

- 外部: `<NLM_PYコマンド>` のみ。ローカルファイルは書かない

## 11. 実装上の対応（参考）

本節は実装を拘束しない。

| 役割 | クラス・モジュール |
|---|---|
| リモート取得 | `notebooklmclix.fetcher.Fetcher` |
