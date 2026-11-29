# AGENTS.md | notebooklmclix

This file provides guidance to coding agents when working with code in this repository.

## 個人ナレッジボールト（om MCP）

`om_MCP.md`を読み込んで

## Project Overview

`notebooklmclix` は NotebookLM の CLI ツール。外部の `nlm` コマンドをラップし、ノートブック一覧取得・ソース収集・集約をパイプライン処理する。

## Setup & Commands

```bash
# 依存ツール確認
nlm --version       # 必須: NotebookLM CLI

# パッケージインストール (editable)
uv pip install -e .

# エントリーポイント実行
notebooklmclix

# パイプラインスクリプト実行
python process_notebooks.py                        # nb_list.json を使用
python process_notebooks.py path/to/nb_list.json  # ファイル指定
python process_notebooks.py -f                     # --force で再生成
```

## Architecture

### 2つの独立したエントリーポイント

1. **`src/notebooklmclix/__init__.py`** — パッケージ本体 (`main()`)。現在はスタブ。`pyproject.toml` の `[project.scripts]` で `notebooklmclix` コマンドとして登録。

2. **`process_notebooks.py`** — スタンドアロンのパイプラインスクリプト。パッケージに含まれない。

### process_notebooks.py のパイプライン

```
step0: nlm notebook list → nb_list.json (なければ生成)
step1: nb_list.json に index フィールドを付与 (in-place 上書き)
step2: 各ノートブックの nlm source list <id> を並列実行 → s_1.json, s_2.json ...
step3: s_*.json を notebook_index + source_index で統合 → notebook_source_all.json
```

- `step2` は `ThreadPoolExecutor(max_workers=6)` で並列フェッチ
- 中間ファイル (`nb_list.json`, `s_*.json`, `notebook_source_all.json`) は `.gitignore` 対象

## Key Constraints

- Python 3.14 必須 (`.python-version` 参照)
- `nlm` CLI が PATH 上に存在することが前提。未インストールなら step0 で失敗する
- `step1` は `nb_list.json` を in-place 上書きするため、元データが変わることに注意

# プロジェクト固有定義
project_name: "ccur-python3-notebooklmclix"

