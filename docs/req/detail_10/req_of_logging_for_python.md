# ロギングの要求（Python）

**文書 ID**: `req_of_logging_for_python`

本書は実装言語が Python である場合のロギング要求を定義する。一般部は [req_of_logging.md](req_of_logging.md) に従い、本書はそれを具体化する。

アーキテクチャはロギングの実装方法を決めていない。Python では標準の `logging` を用いてよい。一般部の「`print` のみでよい」より、本ファイルがあるときはロガー経由を優先する。

用語は [req_of_terms.md](req_of_terms.md) に従う。

---

## 1. 方針（Python）

| 項目 | 要求 |
|------|------|
| フレームワーク | 標準 `logging`。独自に複数のロガーを初期化して食い違わせない |
| 論理レベル | INFO / WARNING / ERROR を `info` / `warning` / `error` に対応させる |
| 機密 | [req_of_logging.md](req_of_logging.md) に同じ |

---

## 2. 一般部との対応

| 論理レベル（一般要求） | Python |
|------------------------|--------|
| INFO | `info` |
| WARNING | `warning` |
| ERROR | `error` |
