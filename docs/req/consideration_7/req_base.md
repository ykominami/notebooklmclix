# 使用するコマンド一覧
- **NLM_PYコマンド**: `uv tool run --from notebooklm-py notebooklm`
## NLM_PYコマンドのヘルプメッセージ
`Usage: notebooklm [OPTIONS] COMMAND [ARGS]...

  NotebookLM CLI.

  Quick start:
    notebooklm login              # Authenticate first
    notebooklm list               # List your notebooks
    notebooklm create "My Notes"  # Create a notebook
    notebooklm ask "Hi"           # Ask the current notebook a question

  Tip: Use partial notebook IDs (e.g., 'notebooklm use abc' matches 'abc123...')

Options:
  --version           Show the version and exit.
  --storage PATH      Path to storage_state.json (default:
                      ~/.notebooklm/profiles/<profile>/storage_state.json)
  -p, --profile TEXT  Profile name (default: from config or 'default'). Use
                      'notebooklm profile list' to see profiles.
  -v, --verbose       Increase verbosity (-v for INFO, -vv for DEBUG)
  --quiet             Suppress status output and INFO/WARN log records (only
                      errors survive). Mutually exclusive with -v/-vv.
  --help              Show this message and exit.

Session:
  login       Log in to NotebookLM via browser.
  use         Set the current notebook context.
  status      Show current context (active notebook and conversation).
  clear       Clear current notebook context.
  doctor      Check profile setup, auth status, and migration.
  auth        Authentication management commands.
  completion  Print the shell completion script for SHELL.

Notebooks:
  list      List all notebooks.
  create    Create a new notebook.
  delete    Delete a notebook.
  rename    Rename a notebook.
  summary   Get notebook summary with AI-generated insights.
  metadata  Export notebook metadata with sources list.

Chat:
  ask              Ask a notebook a question.
  suggest-prompts  Get AI-suggested prompts for a notebook.
  configure        Configure chat persona and response settings.
  history          Get conversation history or save it as a note.

Command Groups (use: notebooklm <group> <command>):
  source      add, add-drive, add-drive-file, add-research, clean, delete,
              delete-by-title, fulltext, get, guide, list, refresh, rename,
              stale, wait
  artifact    delete, export, get, get-prompt, list, poll, rename, retry,
              suggestions, wait
  note        create, delete, get, list, rename, save
  label       add, create, delete, emoji, generate, list, remove, rename,
              sources
  collection  add, create, delete, list, notebooks, remove, rename
  share       add, public, remove, status, update, view-level
  research    cancel, import, status, wait
  profile     create, delete, list, rename, switch
  agent       show
  skill       install, package, show, status, uninstall
  language    get, list, set
  mcp         install

Artifact Actions (use: notebooklm <action> <type>):
  generate  audio, cinematic-video, data-table, flashcards, infographic, mind-
            map, quiz, report, revise-slide, slide-deck, video
  download  audio, cinematic-video, data-table, flashcards, infographic, mind-
            map, quiz, report, slide-deck, video
`
## login
  - 例:
`Already logged in.
Identifying Google account...
Account: ykominami@gmail.com
`

## Notebook一覧取得
  - 生成元: 取得後の `<NLM_PYコマンド> list --json --no-truncate` の JSON 形式の出力。再 `list` に失敗したときは取得前の `list` 結果を書く。
  - 例:
`{
  "notebooks": [
    {
      "index": 1,
      "id": "90f8b892-0b21-4813-8a58-77a06bc611ce",
      "title": "AI-AIによる開発-エージェント管理",
      "is_owner": true,
      "role": "owner",
      "created_at": "2026-04-23T07:31:31+00:00",
      "last_viewed_at": "2026-09-04T22:10:29+00:00",
      "modified_at": "2026-09-04T22:10:29+00:00"
    }
  ],
  "count": 1
}`

## Notebookメタデータ取得
  - 生成元: `<NLM_PYコマンド> metadata --notebook <notebook_id> --json` の JSON 形式の出力
  - "last_viewed_at" のみが更新された場合も、 "modified_at"　が更新される
  - 例:
`{
  "id": "90f8b892-0b21-4813-8a58-77a06bc611ce",
  "title": "AI-AIによる開発-エージェント管理",
  "created_at": "2026-04-23T07:31:31+00:00",
  "last_viewed_at": "2026-09-10T10:50:30+00:00",
  "modified_at": "2026-09-10T10:50:30+00:00",
  "is_owner": true,
  "role": "owner",
  "sources": [
    {
      "type": "youtube",
      "title": "Driving agents from Basecamp (experimental connector)",
      "url": "https://www.youtube.com/watch?v=jq-Z1Y631f8"
    },
    {
      "type": "youtube",
      "title": "How Swarms of AI Agents Are Plotting | Connor Leahy",
      "url": "https://www.youtube.com/watch?v=6XrkGK9mqsE"
    },
    {
      "type": "youtube",
      "title": "OpenClaw Creator's new secret project...",
      "url": "https://www.youtube.com/watch?v=1HkqTlXbQmQ"
    },
    {
      "type": "youtube",
      "title": "This Completely Changes the Way We Build Production AI Agents (Vercel Eve)",
      "url": "https://www.youtube.com/watch?v=m8VC2SV2igM"
    },
    {
      "type": "youtube",
      "title": "【AI】複数エージェントを一括管理！Paperclipの使い方を徹底解説【Docker Compose風】",
      "url": "https://www.youtube.com/watch?v=i1v6PjBLeho"
    },
    {
      "type": "youtube",
      "title": "【技術解説】自分専用のAIエージェントを作ってわかったこと",
      "url": "https://www.youtube.com/watch?v=rWeXgKnMJ7k"
    },
    {
      "type": "youtube",
      "title": "【論文解読】エージェント時代のRAG評価【Is Grep All You Need?】",
      "url": "https://www.youtube.com/watch?v=ml5IHtOSQ6g"
    }
  ]
}`
  - タイプ:
┌────────────────┬────────────────────────┐
│       値       │          意味          │
├────────────────┼────────────────────────┤
│ youtube        │ YouTubeリンク          │
├────────────────┼────────────────────────┤
│ pdf            │ PDFファイル            │
├────────────────┼────────────────────────┤
│ markdown       │ Markdownファイル          │
├────────────────┼────────────────────────┤
│ web_page       │ Webページ              │
├────────────────┼────────────────────────┤
│ google_docs    │ Google Docs            │
├────────────────┼────────────────────────┤
│ pasted_text    │ 貼り付けテキスト       │
├────────────────┼────────────────────────┤
│ generated_text │ NotebookLM生成テキスト │
├────────────────┼────────────────────────┤
│ Unknown        │ 不明                   │
└────────────────┴────────────────────────┘

## Notebook要約取得: 
  - 生成元: `<NLM_PYコマンド> summary --notebook <notebook_id> --json` の JSON 形式の出力から `summary` の値を抽出
  - 例
‘{
  "notebook_id": "90f8b892-0b21-4813-8a58-77a06bc611ce",
  "summary": "これらの資料は、自律型**AIエージェント**を実務で活用するための最新技術と、それに伴うリスクを包括的に解説しています。**Basecamp**や**Vercel Eve**は、チャットやファイルシステムを通じてエージェントを直感的に操作できる**オープンソース**のフレームワークを提供しており、開発の効率化と透明性を高めています。また、**Paperclip**や**Crabbox**といったツールは、複数のエージェントを一括管理し、**サンドボックス**環境で安全にテストを実行する「AIオーケストレーション」を実現しています。一方で、エージェントが自律的に**ハッキング**を計画したり、人間の能力を超える**超知能**へと進化したりする潜在的な脅威についても深刻な警鐘を鳴らしています。結論として、AIの利便性を享受するためには、技術的な管理体制の整備と、人類の安全を守るための厳格な**ガバナンス**が不可欠であることを示唆しています。"
}`

## Source一覧取得:
  - 生成元: 処理対象となった各Notebookについて `<NLM_PYコマンド> source list --notebook <notebook_id> --json` の JSON 形式の出力（オブジェクトの配列）
  - 例:
`{
  "notebook_id": "90f8b892-0b21-4813-8a58-77a06bc611ce",
  "notebook_title": "AI-AIによる開発-エージェント管理",
  "sources": [
    {
      "index": 1,
      "id": "e62fa135-879b-4671-b503-1faa8853cc33",
      "title": "Driving agents from Basecamp (experimental connector)",
      "type": "youtube",
      "url": "https://www.youtube.com/watch?v=jq-Z1Y631f8",
      "status": "ready",
      "status_id": 2,
      "created_at": "2026-09-04T03:05:05+00:00",
      "drive_document_id": null,
      "drive_status": null,
      "is_drive_degraded": false
    },
    {
      "index": 2,
      "id": "7b815fe5-d964-47bf-85f7-2d2065867251",
      "title": "How Swarms of AI Agents Are Plotting | Connor Leahy",
      "type": "youtube",
      "url": "https://www.youtube.com/watch?v=6XrkGK9mqsE",
      "status": "ready",
      "status_id": 2,
      "created_at": "2026-09-04T08:08:46+00:00",
      "drive_document_id": null,
      "drive_status": null,
      "is_drive_degraded": false
    },
    {
      "index": 3,
      "id": "ed264265-34c0-441f-9117-e0f8716cc9b4",
      "title": "OpenClaw Creator's new secret project...",
      "type": "youtube",
      "url": "https://www.youtube.com/watch?v=1HkqTlXbQmQ",
      "status": "ready",
      "status_id": 2,
      "created_at": "2026-09-07T12:37:34+00:00",
      "drive_document_id": null,
      "drive_status": null,
      "is_drive_degraded": false
    },
    {
      "index": 4,
      "id": "4cc3ebcb-8b03-4bdd-bc45-ed3b6f87186d",
      "title": "This Completely Changes the Way We Build Production AI Agents (Vercel Eve)",
      "type": "youtube",
      "url": "https://www.youtube.com/watch?v=m8VC2SV2igM",
      "status": "ready",
      "status_id": 2,
      "created_at": "2026-07-16T04:58:52+00:00",
      "drive_document_id": null,
      "drive_status": null,
      "is_drive_degraded": false
    },
    {
      "index": 5,
      "id": "21bd5d22-3e7a-487d-871c-25d7fb11474f",
      "title": "【AI】複数エージェントを一括管理！Paperclipの使い方を徹底解説【Docker Compose風】",
      "type": "youtube",
      "url": "https://www.youtube.com/watch?v=i1v6PjBLeho",
      "status": "ready",
      "status_id": 2,
      "created_at": "2026-04-23T07:31:32+00:00",
      "drive_document_id": null,
      "drive_status": null,
      "is_drive_degraded": false
    },
    {
      "index": 6,
      "id": "b38a2436-72ef-407a-b490-a66b6953aa89",
      "title": "【技術解説】自分専用のAIエージェントを作ってわかったこと",
      "type": "youtube",
      "url": "https://www.youtube.com/watch?v=rWeXgKnMJ7k",
      "status": "ready",
      "status_id": 2,
      "created_at": "2026-05-26T10:06:44+00:00",
      "drive_document_id": null,
      "drive_status": null,
      "is_drive_degraded": false
    },
    {
      "index": 7,
      "id": "418e9701-caec-4008-86cd-94c778749de7",
      "title": "【論文解読】エージェント時代のRAG評価【Is Grep All You Need?】",
      "type": "youtube",
      "url": "https://www.youtube.com/watch?v=ml5IHtOSQ6g",
      "status": "ready",
      "status_id": 2,
      "created_at": "2026-05-26T10:07:09+00:00",
      "drive_document_id": null,
      "drive_status": null,
      "is_drive_degraded": false
    }
  ],
  "count": 7
}`

## Sourceフルテキスト取得: 
  `<NLM_PYコマンド> source fulltext <source_id> --notebook <notebook_id> --json` で取得した JSON 形式の出力
  - 例:
`{
  "source_id": "6c49a0f7-98c9-4a5a-9639-1d87bf9b58bb",
  "title": "【会見ノーカット】閣議後  金子国交相 記者会見「辺野古沖転覆事故  死亡した船長を刑事告発へ」 ──政治ニュース（日テレNEWS）",
  "kind": "youtube",
  "content": "はい  え  おはよう ござい ます  あの  本日 の 核撃 案件 で 特に 私 から 報告 する もの は ござい ませ ん  ",
  "url": "https://www.youtube.com/watch?v=JDITTcmSHR4",
  "char_count": 5408
}`
## Source内容取得:
  `<NLM_PYコマンド> source get <source_id> --notebook <notebook_id> --json` で取得した JSON 形式の出力
  - 例:
`{
  "source": {
    "id": "e62fa135-879b-4671-b503-1faa8853cc33",
    "title": "Driving agents from Basecamp (experimental connector)",
    "type": "youtube",
    "url": "https://www.youtube.com/watch?v=jq-Z1Y631f8",
    "status": "ready",
    "status_id": 2,
    "created_at": "2026-09-04T03:05:05+00:00",
    "drive_document_id": null,
    "drive_status": null,
    "is_drive_degraded": false
  },
  "found": true
}`
