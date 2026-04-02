---
name: true-recall-search
description: |
  Search the Qdrant long-term memory database 'memories_tr' for past interactions, conversations, and context. Use this whenever the user asks about the past, previous discussions, or if you need to recall context.
  Call it using: python {baseDir}/scripts/q_search.py "<query>" [--agent <optional_agent_id>]
---

# True-Recall Memory Search

This skill empowers OpenClaw to perform semantic search against the user's permanent Qdrant memory.

## Usage

```bash
python {baseDir}/scripts/q_search.py "討論過的內容"
```

The script queries the local Ollama embedding model to convert the text query into a vector, searches the `memories_tr` collection in the local Qdrant database, and returns the most relevant historical conversation turns in Markdown format.
