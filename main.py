import asyncio
import argparse
import json
import logging
from logging import INFO
import os

from dotenv import load_dotenv
from notion_client import Client as NotionClient

from database.store import (
    EPISODES_DIR,
    ensure_dirs,
    load_db,
    is_child_ingested,
    mark_child_ingested,
)
from notion.api import (
    get_client as get_notion_client,
    extract_title_from_page,
    block_plain_text,
    list_block_children_all,
)
from graphiti.client import (
    get_graphiti,
    ensure_indices,
    add_text_episode,
    node_search,
)
from llm.openai_client import generate_structured_answer


# Configure logging
logging.basicConfig(
    level=INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)
logger = logging.getLogger(__name__)

load_dotenv()

# Neo4j env check happens in get_graphiti()


FIXED_PAGE_ID = os.getenv("PAGE_ID")
if not FIXED_PAGE_ID:
    raise ValueError("PAGE_ID must be set in the environment")



async def save_interview_page(page_id: str) -> str:
    notion = get_notion_client()
    children = list_block_children_all(notion, page_id)
    file_path = EPISODES_DIR / page_id
    file_content = ""
    for child in children:
        text = block_plain_text(child)
        if not text:
            continue
        file_content += text + "\n"
    file_path.write_text(file_content, encoding="utf-8")
    return file_content

async def ingest_notion_page_and_add_episodes(page_id: str) -> None:
    ensure_dirs()
    db = load_db()

    notion = get_notion_client()
    # Retrieve page and its immediate block children
    page = notion.pages.retrieve(page_id=page_id)
    title = extract_title_from_page(page)

    children = list_block_children_all(notion, page_id)

    print(f"Ingesting {len(children)} episodes from page '{title}'.")
    child_pages = [child for child in children if child.get('type') == 'child_page']
    print(f"Found {len(child_pages)} child pages:")
    graphiti = get_graphiti()
    await ensure_indices(graphiti)
    try:

        for page in child_pages:
            child_page_id = page.get('id')
            if is_child_ingested(db, child_page_id):
                print(f"⚠️ Page {child_page_id} already ingested. Skipping.")
                continue
            print(f"- {child_page_id}: {page.get('child_page', {}).get('title', 'Untitled')}")
            child_page = notion.pages.retrieve(page_id=child_page_id)
            child_page_title = extract_title_from_page(child_page)
            file_content = await save_interview_page(child_page_id)
            await add_text_episode(
                graphiti,
                name=f"{child_page_title} - {child_page_id}",
                body=file_content,
                source_desc=f"Notion page {page_id}",
            )
            mark_child_ingested(db, child_page_id, child_page_title)
        print(f"✅ Ingested {len(child_pages)} episodes from page '{title}'.")
    finally:
        await graphiti.close()


async def search_graph(query: str, limit: int = 5) -> None:
    graphiti = get_graphiti()
    try:
        results = await node_search(graphiti, query, limit=limit)

        nodes = getattr(results, "nodes", [])
        if not nodes:
            print("No results.")
            return

        # Prepare clean dict nodes for LLM
        compact_nodes = []
        for node in nodes:
            compact_nodes.append({
                "name": getattr(node, "name", ""),
                "labels": getattr(node, "labels", []) or [],
                "summary": (getattr(node, "summary", "") or "")[:1000],
            })

        structured = generate_structured_answer(query, compact_nodes)
        print(json.dumps(structured, ensure_ascii=False, indent=2))
    finally:
        await graphiti.close()


async def main():
    parser = argparse.ArgumentParser(description="Graphiti Notion Ingestion & Search")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("ingest", help="Ingest fixed Notion page and add episodes")

    search_parser = subparsers.add_parser("search", help="Search Graphiti nodes (RRF hybrid)")
    search_parser.add_argument("query", type=str, help="Search query")
    search_parser.add_argument("--limit", type=int, default=5)

    args = parser.parse_args()

    if args.command == "ingest":
        await ingest_notion_page_and_add_episodes(FIXED_PAGE_ID)
    elif args.command == "search":
        await search_graph(args.query, limit=args.limit)
    else:
        # Default behavior: ensure indices only
        print("🚀 Initializing Graphiti and ensuring indices…")
        graphiti = get_graphiti()
        try:
            await ensure_indices(graphiti)
            print("✅ Indices and constraints ensured.")
        finally:
            await graphiti.close()


if __name__ == '__main__':
    asyncio.run(main())
