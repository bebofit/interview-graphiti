import os
from datetime import datetime, timezone
from typing import Iterable

from graphiti_core import Graphiti
from graphiti_core.nodes import EpisodeType
from graphiti_core.search.search_config_recipes import NODE_HYBRID_SEARCH_RRF


def get_graphiti() -> Graphiti:
    uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
    user = os.environ.get('NEO4J_USERNAME', 'neo4j')
    password = os.environ.get('NEO4J_PASSWORD', 'password')
    if not uri or not user or not password:
        raise ValueError('NEO4J_URI, NEO4J_USER, and NEO4J_PASSWORD must be set')
    return Graphiti(uri, user, password)


async def ensure_indices(graphiti: Graphiti) -> None:
    await graphiti.build_indices_and_constraints()


async def add_text_episode(graphiti: Graphiti, name: str, body: str, source_desc: str) -> None:
    await graphiti.add_episode(
        name=name,
        episode_body=body,
        source=EpisodeType.text,
        source_description=source_desc,
        reference_time=datetime.now(timezone.utc),
    )


async def node_search(graphiti: Graphiti, query: str, limit: int = 5):
    config = NODE_HYBRID_SEARCH_RRF.model_copy(deep=True)
    config.limit = limit
    return await graphiti._search(query=query, config=config)
