import os
import sys
import json
import argparse
import requests

# Config defaults
QDRANT_URL = os.getenv("QDRANT_URL", "http://192.168.0.163:6333")
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "memories_tr")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "snowflake-arctic-embed2")

# Load local_config.json if it exists (for private settings)
local_config_path = os.path.join(os.path.dirname(__file__), "..", "local_config.json")
if os.path.exists(local_config_path):
    try:
        with open(local_config_path, "r", encoding="utf-8") as f:
            local_cfg = json.load(f)
            QDRANT_URL = local_cfg.get("qdrant_url", QDRANT_URL)
            OLLAMA_URL = local_cfg.get("ollama_url", OLLAMA_URL)
            EMBEDDING_MODEL = local_cfg.get("embedding_model", EMBEDDING_MODEL)
    except Exception as e:
        print(f"Warning: Failed to load local_config.json: {e}")

def get_embedding(text):
    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/embeddings",
            json={"model": EMBEDDING_MODEL, "prompt": text},
            timeout=15
        )
        response.raise_for_status()
        return response.json()["embedding"]
    except Exception as e:
        print(f"Error getting embedding from Ollama: {e}")
        sys.exit(1)

def search_qdrant(vector, limit=5, agent_id=None):
    payload = {
        "vector": vector,
        "limit": limit,
        "with_payload": True,
        "score_threshold": 0.2
    }
    
    if agent_id:
        payload["filter"] = {
            "must": [
                {
                    "key": "agent_id",
                    "match": {
                        "value": agent_id
                    }
                }
            ]
        }
        
    try:
        response = requests.post(
            f"{QDRANT_URL}/collections/{QDRANT_COLLECTION}/points/search",
            json=payload,
            timeout=10
        )
        response.raise_for_status()
        return response.json()["result"]
    except Exception as e:
        print(f"Error searching Qdrant: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Query true-recall semantic memory")
    parser.add_argument("query", help="The text query to search for")
    parser.add_argument("--agent", required=False, help="Agent ID to filter memories by (e.g., main, coder)")
    parser.add_argument("--limit", type=int, default=5, help="Number of results to return")
    
    args = parser.parse_args()
    
    auth_str = f" in Agent {args.agent}" if args.agent else " globally"
    print(f"🔍 正在從 Qdrant 潛意識大腦中搜尋： '{args.query}'{auth_str}...\n")
    
    vector = get_embedding(args.query)
    results = search_qdrant(vector, limit=args.limit, agent_id=args.agent)
    
    if not results:
        print("沒有找到相關的歷史記憶。如果這不是最近討論的話題，我們可能真的沒有這段記憶，請誠實告訴主理人。")
        sys.exit(0)
    
    print("### 📚 提取到的歷史記憶片段\n")
    for idx, hit in enumerate(results, 1):
        payload = hit.get("payload", {})
        score = hit.get("score", 0)
        
        date = payload.get("date", "未知日期")
        role = payload.get("role", "未知角色")
        agent = payload.get("agent_id", "全局")
        content = payload.get("content", "").strip()
        
        print(f"**[{idx}] 日期:** {date} | **角色:** {role.upper()} | **Agent:** {agent} | **關聯度:** {score:.2f}")
        print(f"> {content}")
        print("-" * 50)
