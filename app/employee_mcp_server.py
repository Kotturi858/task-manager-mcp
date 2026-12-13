from mcp.server.mcpserver import MCPServer

mcp = MCPServer("Employee Management")


@mcp.tool()
def get_employee(employee_id: str) -> dict:
    """Retrieve employee details using employee ID."""

    employees = {
        "EMP001": {
            "name": "Rahul",
            "department": "Engineering",
            "role": "Software Developer"
        },
        "EMP002": {
            "name": "Priya",
            "department": "HR",
            "role": "HR Manager"
        }
    }

    return employees.get(employee_id, {"error": "Employee not found"})


@mcp.tool()
def list_employees() -> list:
    """Retrieve all employees."""

    return [
        {"employee_id": "EMP001", "name": "Rahul"},
        {"employee_id": "EMP002", "name": "Priya"}
    ]


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )