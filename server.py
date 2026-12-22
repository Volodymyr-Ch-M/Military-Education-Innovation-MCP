from mcp.server.fastmcp import FastMCP
from functions import (recommend_teaching_method, design_learning_session,
                       evaluate_learning_effectiveness)

server = FastMCP("Military Education Innovation MCP")
server.tool()(recommend_teaching_method)
server.tool()(design_learning_session)
server.tool()(evaluate_learning_effectiveness)

if __name__ == "__main__":
    server.run(transport="stdio")
