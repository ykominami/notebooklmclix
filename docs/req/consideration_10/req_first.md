# やりたいこと
- Google NotebookLM から全てのNotebookとNotebookに属するSourceを全て取得する
- ただし、一度に取得するSourceの個数を制限することができる。
- 個別のNotebookメタデータ、Notebook要約と、個別のSourceフルテキスト、Source内容をそれぞれ1ファイルとして、ローカルに取得する。
- ローカルに取得したファイルを、ファイルに1対1に対応するディレクトリを作成し、そのディレクトリの下に保存し、上書き保存はしない。
- ログインが必要と判断したら、ログインする。
- どのNotebook、Sourceを取得する必要があるか判断して、事前に取得計画を立て、その計画で指定されたNotebook、Soureのみを取得する。
- 取得計画作成後、取得予定のNotebook数、Source数を報告する。
- 取得計画実行後、取得済みのNotebook数と取得予定のNotebook数とそれらの比、取得済みのSource数、取得予定のSource数とそれらの比を報告する。
- 統計情報（取得済みNotebook数、未取得Notebook数、取得済みSource数、未取得Source数）を取得できる
- 未取得Notebookのメタデータを報告する。
- 未取得Sourceのメタデータを報告する。
- 取得済Notebookのメタデータを報告する。
- 取得済Sourceのメタデータを報告する。
# 必ず守るべき制約
- ローカルに取得するファイルは、同じ内容のものは、重複して取得しない。
- 個別のNotebookメタデータの "last_viewed_at" と "modified_at" が同一値の場合は、変更されたとは見なさない。
# 考慮すべき事項
- Notebookに含まれるSourceの個数や、<source_id>が変化する場合がある。変化に対応するSourceのフルテキスト、内容はローカルに取得する。