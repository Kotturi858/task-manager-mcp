import asyncio
import sys
import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from mcp import Client, StdioServerParameters
from mcp.client.streamable_http import streamable_http_client
from mcp import ClientSession

load_dotenv()

openai_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

async def main():

    # 1. Configure the MCP server by stdio parameters
    # server_params = StdioServerParameters(
    #     command=sys.executable,
    #     args=["-m", "app.mcp_server"]
    # )

    # 2. Connect to the MCP server
    async with streamable_http_client(
        "http://127.0.0.1:8000/mcp"
    ) as (read_stream, write_stream):

        async with ClientSession(
            read_stream,
            write_stream
        ) as client:

            await client.initialize()

            print("Connected to MCP Server!")

            # 3. Discover available tools
            tools = await client.list_tools()

            print("\nAvailable MCP Tools:")

            # Convert MCP tools into OpenAI-compatible format
            openai_tools = []

            for tool in tools.tools:
                openai_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.input_schema
                    }
                })

            print("\nOpenAI Tool Definitions:")
            print(openai_tools)

            messages = [
                {
                    "role": "user",
                    "content": "Find my MCP Client task and mark it as completed."
                }
            ]

            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=openai_tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            if message.tool_calls:

                # Add the assistant's tool-call request to conversation history
                messages.append(
                    message.model_dump(exclude_none=True)
                )

                for tool_call in message.tool_calls:

                    tool_name = tool_call.function.name

                    tool_arguments = json.loads(
                        tool_call.function.arguments
                    )

                    print("\nExecuting MCP Tool:", tool_name)

                    # Execute through MCP
                    result = await client.call_tool(
                        tool_name,
                        tool_arguments
                    )

                    # Extract the MCP result
                    result_text = "\n".join(
                        item.text
                        for item in result.content
                        if hasattr(item, "text")
                    )

                    if result.is_error:
                        result_text = f"Tool execution failed: {result_text}"

                    # Send the result back to OpenAI
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result_text
                    })

                while True:

                    response = openai_client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=messages,
                        tools=openai_tools,
                        tool_choice="auto"
                    )

                    message = response.choices[0].message

                    # No more tool calls: return final answer
                    if not message.tool_calls:
                        print("\nFinal AI Response:")
                        print(message.content)
                        break

                    # Add assistant tool-call request to history
                    messages.append(
                        message.model_dump(exclude_none=True)
                    )

                    # Execute all requested tools
                    for tool_call in message.tool_calls:

                        tool_name = tool_call.function.name

                        tool_arguments = json.loads(
                            tool_call.function.arguments
                        )

                        print(f"\nExecuting MCP Tool: {tool_name}")

                        result = await client.call_tool(
                            tool_name,
                            tool_arguments
                        )

                        result_text = "\n".join(
                            item.text
                            for item in result.content
                            if hasattr(item, "text")
                        )

                        if result.is_error:
                            result_text = f"Tool execution failed: {result_text}"

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result_text
                        })

            else:
                print("\nLLM Response:", message.content)

            # for tool in tools.tools:
            #     print(f"\nName: {tool.name}")
            #     print(f"Description: {tool.description}")
            #     print(f"Input Schema: {tool.input_schema}")

            # Invoke an MCP tool
            # result = await client.call_tool(
            #     "create_task",
            #     {"title": "Understand MCP Client"}
            # )

            # print("\nTool Execution Result:")
            # print(result)

            # result = await client.call_tool(
            #     "get_all_tasks",
            #     {}
            # )

            # print("\nAll Tasks:")
            # print(result)

            # result = await client.call_tool(
            #     "mark_task_completed",
            #     {"task_id": "4a7dfcb0-dacb-4e3e-a200-7879b5d95593"}
            # )

            # print("\nMark Task Completed Result:")
            # print(result)

from mcp.client.streamable_http import streamable_http_client
from mcp import ClientSession


async def main1():

    # Connect to Task Manager
    async with streamable_http_client(
        "http://127.0.0.1:8000/mcp"
    ) as (task_read, task_write):

        async with ClientSession(task_read, task_write) as task_client:

            await task_client.initialize()

            task_tools = await task_client.list_tools()

            print("\nTask Manager Tools:")
            for tool in task_tools.tools:
                print(tool.name)

            # Connect to Employee Management
            async with streamable_http_client(
                "http://127.0.0.1:8001/mcp"
            ) as (employee_read, employee_write):

                async with ClientSession(
                    employee_read,
                    employee_write
                ) as employee_client:

                    await employee_client.initialize()

                    employee_tools = await employee_client.list_tools()

                    print("\nEmployee Management Tools:")
                    for tool in employee_tools.tools:
                        print(tool.name)



                    tool_to_client = {} #this tells us which tools is associated to which mcp server. the openaai needs not to know about this. it just needs to know the tool name and the input schema.
                    for tool in task_tools.tools:
                        tool_to_client[tool.name] = task_client

                    for tool in employee_tools.tools:
                        tool_to_client[tool.name] = employee_client

                    all_tools = task_tools.tools + employee_tools.tools
                    print("\nCombined MCP Tools:")

                    for tool in all_tools:
                        print(tool.name)



if __name__ == "__main__":
    asyncio.run(main1())