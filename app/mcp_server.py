from mcp.server.mcpserver import MCPServer

mcp = MCPServer("Task Manager") #This creates an MCP server named Task Manager.

from app.task_service import add_task, list_tasks, complete_task


@mcp.tool()
def create_task(title: str) -> dict:
    """Create a new task."""
    return add_task(title)

@mcp.tool()
def get_all_tasks() -> list:
    """Retrieve all tasks."""
    return list_tasks()


@mcp.tool()
def mark_task_completed(task_id: str) -> dict | None:
    """Mark a task as completed using its ID."""
    return complete_task(task_id)

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000
    )