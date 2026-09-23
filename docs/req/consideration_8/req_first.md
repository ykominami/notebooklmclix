# やりたいこと
- Google NotebookLM から全てのNotebookとNotebookに属するSourceを全て取得する
- ただし、一度に取得するSourceの個数を制限することができる。
- 個別のNotebookメタデータ、Notebook要約と、個別のSourceフルテキスト、Source内容をそれぞれ1ファイルとして、ローカルに取得する。
- 
# 必ず守るべき制約
- ローカルに取得するファイルは、同じ内容のものは、重複して取得しない。
# 考慮すべき事項
- Notebookに含まれるSourceの個数や、<source_id>が変化する場合がある。変化に対応するSourceのフルテキスト、内容はローカルに取得する。