#!/usr/bin/env python3
"""
TrueRecall Backfill v1.4
Processes historical memory/session files into Qdrant with proper embeddings and agent_id tagging.
"""

import os
import json
import requests
import hashlib
import argparse
from pathlib import Path
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "snowflake-arctic-embed2")
DEFAULT_USER = os.getenv("USER_ID", "rob")

# Load local_config.json if it exists (for private settings)
local_config_path = os.path.join(os.path.dirname(__file__), "..", "local_config.json")
if os.path.exists(local_config_path):
    try:
        with open(local_config_path, "r", encoding="utf-8") as f:
            local_cfg = json.load(f)
            QDRANT_URL = local_cfg.get("qdrant_url", QDRANT_URL)
            OLLAMA_URL = local_cfg.get("ollama_url", OLLAMA_URL)
            EMBEDDING_MODEL = local_cfg.get("embedding_model", EMBEDDING_MODEL)
            DEFAULT_USER = local_cfg.get("user_id", DEFAULT_USER)
    except Exception as e:
        print(f"Warning: Failed to load local_config.json: {e}")

def get_embedding(text: str) -> Optional[List[float]]:
    try:
        resp = requests.post(
            f"{OLLAMA_URL}/api/embeddings",
            json={"model": EMBEDDING_MODEL, "prompt": text[:4000]},
            timeout=30
        )
        resp.raise_for_status()
        return resp.json()["embedding"]
    except Exception as e:
        print(f"  ❌ Embedding Error: {e}")
        return None

def store_point(payload: Dict[str, Any], vector: List[float]) -> bool:
    # Generate deterministic ID
    unique_str = f"{payload['user_id']}:{payload['agent_id']}:{payload['timestamp']}:{payload['content'][:50]}"
    point_id = int(hashlib.sha256(unique_str.encode()).hexdigest()[:15], 16) % (2**63)
    
    try:
        resp = requests.put(
            f"{QDRANT_URL}/collections/{COLLECTION}/points",
            json={
                "points": [{
                    "id": point_id,
                    "vector": vector,
                    "payload": payload
                }]
            },
            timeout=10
        )
        return resp.status_code == 200
    except Exception as e:
        print(f"  ❌ Qdrant Error: {e}")
        return False

def process_file(filepath: Path, agent_id: str, dry_run: bool = False):
    print(f"Processing: {filepath.name} (Agent: {agent_id})")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Basic cleanup
        lines = [l.strip() for l in content.split('\n') if l.strip()]
        full_text = " ".join(lines)
        
        if not full_text:
            return

        # For backfill we might want to chunk if it's a huge file
        # Simplest: treat whole file as one context for now (limited to 4000 chars for embedding)
        summary = full_text[:4000]
        
        payload = {
            "content": summary,
            "date": datetime.now().strftime('%Y-%m-%d'),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "role": "assistant",
            "user_id": DEFAULT_USER,
            "agent_id": agent_id,
            "source": "manual_backfill",
            "file": filepath.name
        }

        if dry_run:
            print(f"  [DRY RUN] Would store '{summary[:50]}...'")
            return

        vector = get_embedding(summary)
        if vector and store_point(payload, vector):
            print(f"  ✅ Stored to Qdrant")
        else:
            print(f"  FAILED to store")

    except Exception as e:
        print(f"  ❌ File Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="TrueRecall Backfill Tool")
    parser.add_argument("path", help="Path to markdown file or directory")
    parser.add_argument("--agent", default="main", help="Agent ID (main/coder/deepresearch/dev)")
    parser.add_argument("--dry-run", action="store_true", help="Don't write to DB")
    
    args = parser.parse_args()
    path = Path(args.path)

    if path.is_file():
        process_file(path, args.agent, args.dry_run)
    elif path.is_dir():
        for f in path.glob("*.md"):
            process_file(f, args.agent, args.dry_run)
    else:
        print(f"Path not found: {args.path}")

if __name__ == "__main__":
    main()
