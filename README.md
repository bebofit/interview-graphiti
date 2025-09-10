# Interview Graphiti

A knowledge graph system that processes Notion pages using Graphiti and Neo4j. The system treats **each Notion page as an episode** in the knowledge graph, starting from a fixed anchor page and processing its child pages hierarchically.

## Architecture

### Core Concept: Episodes = Pages
- **Episode**: Each Notion child page becomes a Graphiti episode
- **Anchor Page**: Fixed parent page (configured via `PAGE_ID`) that serves as the starting point
- **Hierarchy**: Parent page → Child pages (episodes) → Knowledge graph nodes
- **Content Processing**: Each page's content is extracted and stored as text episodes in Neo4j

### Data Flow
1. **Ingestion**: Start from fixed anchor page → Find child pages → Extract content → Create episodes
2. **Storage**: Episodes stored in Neo4j with metadata (title, content, source)
3. **Search**: Hybrid RRF search across all episodes → LLM-powered structured responses

## Tech Stack

- **Python 3.13+** (with uv package manager)
- **Graphiti Core 0.20.2+** - Knowledge graph operations
- **Neo4j 5.26+** - Graph database backend
- **Notion API 2.2.1+** - Page content extraction
- **OpenAI API 1.40.0+** - LLM-powered search responses
- **Python-dotenv** - Environment configuration

## Setup

### Prerequisites

- Python 3.13 or higher
- Neo4j 5.26 or higher (install via [Neo4j Desktop](https://neo4j.com/download/))
- OpenAI API key
- Notion integration token and page access

### Installation

1. Install dependencies:
```bash
uv sync
```

2. Set up environment variables by creating a `.env` file:
```bash
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Neo4j Database Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# Notion Integration (share your anchor page with the integration)
NOTION_TOKEN=ntn_********
PAGE_ID=your_anchor_page_id_here
```

3. Start Neo4j Desktop and create a local database

4. Ensure your Notion integration has access to the anchor page and its children

## Usage

### Commands

#### Initialize Graphiti (Default)
```bash
uv run main.py
```
Initializes Graphiti and ensures database indices and constraints.

#### Ingest Episodes from Notion
```bash
uv run main.py ingest
```
- Processes the fixed anchor page (`PAGE_ID`)
- Finds all child pages (these become episodes)
- Extracts content from each child page
- Creates Graphiti episodes in Neo4j
- Tracks ingestion status to avoid duplicates

#### Search the Knowledge Graph
```bash
uv run main.py search "your search query"
```
- Performs hybrid RRF search across all episodes
- Returns structured JSON response with:
  - Query summary
  - Top relevant facts
  - Episode metadata (name, labels, summary)

#### Search with Custom Limit
```bash
uv run main.py search "your search query" --limit 10
```
Search with custom result limit (default: 5).

### Example Workflow

1. **Setup**: Configure `.env` with your Notion anchor page ID
2. **Ingest**: Run `uv run main.py ingest` to process all child pages
3. **Search**: Query the knowledge graph with `uv run main.py search "what are the main topics?"`

## Data Structure

- **Episodes Directory**: `episodes/` - Local storage of page content
- **Database**: `database.json` - Tracks ingested pages to prevent duplicates
- **Neo4j**: Graph database storing episodes as nodes with relationships
