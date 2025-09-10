import os
import json
from typing import List, Dict

from openai import OpenAI


def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY must be set in the environment")
    return OpenAI(api_key=api_key)


def build_search_prompt(query: str, nodes: List[Dict]) -> str:
    lines: List[str] = []
    lines.append("You are a helpful assistant. Given graph search results, produce a concise, structured JSON summary.")
    lines.append("Follow this JSON schema exactly: {\n  \"query\": string,\n  \"summary\": string,\n  \"top_facts\": [ { \"name\": string, \"labels\": [string], \"summary\": string } ]\n}")
    lines.append("- Keep summary 2-4 sentences.\n- Extract only the most relevant facts.\n- Do not invent information.\n- If there is insufficient information, say so in 'summary'.")
    lines.append("")
    lines.append(f"Query: {query}")
    lines.append("Results:")
    for i, node in enumerate(nodes, start=1):
        name = node.get("name") or ""
        labels = node.get("labels") or []
        summary = node.get("summary") or ""
        lines.append(json.dumps({"rank": i, "name": name, "labels": labels, "summary": summary}, ensure_ascii=False))
    return "\n".join(lines)


def generate_structured_answer(query: str, nodes: List[Dict]) -> Dict:
    client = get_client()
    prompt = build_search_prompt(query, nodes)
    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "system", "content": "You output only valid JSON."}, {"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=600,
    )
    content = completion.choices[0].message.content or "{}"
    try:
        return json.loads(content)
    except Exception:
        # Fallback to a minimal structure
        return {"query": query, "summary": content, "top_facts": []}
