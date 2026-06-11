"""Agent tools registry."""

from app.tools.calculator import CALCULATOR_TOOL_SCHEMA, execute_calculator
from app.tools.memory_tool import MEMORY_TOOL_SCHEMA, MemoryToolExecutor
from app.tools.search import SEARCH_TOOL_SCHEMA, execute_search

ALL_TOOL_SCHEMAS = [
    CALCULATOR_TOOL_SCHEMA,
    SEARCH_TOOL_SCHEMA,
    MEMORY_TOOL_SCHEMA,
]

TOOL_EXECUTORS = {
    "calculator": execute_calculator,
    "web_search": execute_search,
}


def get_tool_schemas(include_memory: bool = True) -> list:
    schemas = [CALCULATOR_TOOL_SCHEMA, SEARCH_TOOL_SCHEMA]
    if include_memory:
        schemas.append(MEMORY_TOOL_SCHEMA)
    return schemas
