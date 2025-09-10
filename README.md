# Interview Graphiti

A demonstration project using Graphiti for knowledge graph operations with Neo4j.

## Setup

### Prerequisites

- Python 3.10 or higher
- Neo4j 5.26 or higher (install via [Neo4j Desktop](https://neo4j.com/download/))
- OpenAI API key
- Node.js (for Notion MCP server via npx)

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

# Notion (share pages with your integration in Notion first)
NOTION_TOKEN=ntn_********
PAGE_ID=1234567890

3. Start Neo4j Desktop and create a local database

4. Run the application (default Graphiti setup):

```bash
uv main.py ingest
```
to ingest the main page and its children

```bash
uv main.py search query="what is the page about?"
```
to search the graph for answer and get a response
