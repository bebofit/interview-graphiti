import os
from typing import Dict, List, Optional

from notion_client import Client as NotionClient


def get_client() -> NotionClient:
    token = os.getenv("NOTION_TOKEN")
    if not token:
        raise ValueError("NOTION_TOKEN must be set in the environment")
    return NotionClient(auth=token)


def extract_title_from_page(page: Dict) -> str:
    properties = page.get("properties", {})
    for prop in properties.values():
        if isinstance(prop, dict) and prop.get("type") == "title":
            title_items = prop.get("title", [])
            if title_items:
                return title_items[0].get("plain_text") or title_items[0].get("text", {}).get("content", "Untitled")
    return page.get("object") == "page" and page.get("url", "Untitled Page") or "Untitled"


def block_plain_text(block: Dict) -> str:
    block_type = block.get("type")
    if not block_type:
        return ""

    def _join(rt_items: List[dict]) -> str:
        parts: List[str] = []
        for item in rt_items:
            parts.append(item.get("plain_text") or item.get("text", {}).get("content", ""))
        return "".join(parts).strip()

    mapping_key = {
        "paragraph": "paragraph",
        "heading_1": "heading_1",
        "heading_2": "heading_2",
        "heading_3": "heading_3",
        "bulleted_list_item": "bulleted_list_item",
        "numbered_list_item": "numbered_list_item",
        "to_do": "to_do",
        "quote": "quote",
        "callout": "callout",
        "toggle": "toggle",
    }.get(block_type)

    if not mapping_key:
        return ""

    data = block.get(block_type, {})
    rich_text = data.get("rich_text") or data.get("text") or []
    text = _join(rich_text)
    return text


def list_block_children_all(notion: NotionClient, block_id: str) -> List[Dict]:
    children: List[Dict] = []
    cursor: Optional[str] = None
    while True:
        kwargs = {"block_id": block_id}
        if cursor:
            kwargs["start_cursor"] = cursor
        resp = notion.blocks.children.list(**kwargs)
        children.extend(resp.get("results", []))
        if not resp.get("has_more"):
            break
        cursor = resp.get("next_cursor")
    return children
