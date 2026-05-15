import asyncio
import sys
import os
import json
import warnings
from dotenv import load_dotenv

with warnings.catch_warnings():
    warnings.simplefilter("ignore", FutureWarning)
    import google.generativeai as genai
from google.api_core import exceptions as google_exceptions
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
api_key = os.getenv("gemini_api")
if not api_key:
    raise SystemExit("Missing gemini_api in .env")

genai.configure(api_key=api_key)

WORKFLOW_DELAY_SECONDS = 10


def clean_schema_for_gemini(schema):
    """Remove JSON Schema fields that Gemini's deprecated SDK does not accept."""
    type_map = {
        "array": "ARRAY",
        "boolean": "BOOLEAN",
        "integer": "INTEGER",
        "number": "NUMBER",
        "object": "OBJECT",
        "string": "STRING",
    }

    if isinstance(schema, list):
        return [clean_schema_for_gemini(item) for item in schema]

    if not isinstance(schema, dict):
        return schema

    allowed_keys = {
        "type",
        "format",
        "description",
        "nullable",
        "enum",
        "items",
        "maxItems",
        "minItems",
        "properties",
        "required",
    }

    cleaned = {}
    for key, value in schema.items():
        if key == "properties" and isinstance(value, dict):
            cleaned[key] = {
                prop_name: clean_schema_for_gemini(prop_schema)
                for prop_name, prop_schema in value.items()
            }
            continue

        if key in allowed_keys:
            cleaned_value = clean_schema_for_gemini(value)
            if key == "type" and isinstance(cleaned_value, str):
                cleaned_value = type_map.get(cleaned_value.lower(), cleaned_value)
            cleaned[key] = cleaned_value
    return cleaned


async def wait_before_next_step(step_name):
    print(f"  Waiting {WORKFLOW_DELAY_SECONDS} seconds before {step_name}...")
    await asyncio.sleep(WORKFLOW_DELAY_SECONDS)


async def create_slide_directly(session, text):
    """Run the fixed Keynote workflow without asking Gemini."""
    tool_calls = [
        ("open_keynote_and_create_slide", {}),
        ("clear_slide", {}),
        (
            "draw_rectangle",
            {"fill_color": "white", "border_color": "black", "border_width": 3},
        ),
        ("write_text_in_rectangle", {"text": text, "text_color": "red"}),
    ]

    for index, (tool_name, tool_args) in enumerate(tool_calls):
        if index > 0:
            await wait_before_next_step(tool_name)

        print(f"  -> Calling: {tool_name}({tool_args})")
        result = await session.call_tool(tool_name, tool_args)
        result_text = result.content[0].text if result.content else "Done."
        print(f"     {result_text}")


async def main():
    print("Starting client and connecting to Keynote Server...")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["kenote_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Connected to Keynote MCP Server!")

            # Get available tools from server automatically
            tools_response = await session.list_tools()
            required_tool_names = {
                "open_keynote_and_create_slide",
                "clear_slide",
                "draw_rectangle",
                "write_text_in_rectangle",
            }
            tools = [
                genai.protos.Tool(
                    function_declarations=[
                        genai.protos.FunctionDeclaration(
                            name=tool.name,
                            description=tool.description,
                            parameters=clean_schema_for_gemini(tool.inputSchema),
                        )
                    ]
                )
                for tool in tools_response.tools
                if tool.name in required_tool_names
            ]

            model = genai.GenerativeModel("gemini-2.0-flash", tools=tools)

            print("\n" + "="*50)
            print("Type anything. It will be placed in a rectangle on a new slide.")
            print("Type 'exit' to quit.")
            print("="*50 + "\n")
            
            while True:
                try:
                    user_input = input("Text for new slide: ")
                except EOFError:
                    print()
                    break

                if user_input.lower() in ['exit', 'quit']:
                    break

                try:
                    chat = model.start_chat()
                    response = chat.send_message(
                        "You control Keynote using the available tools. Do not answer the user's text as a question. "
                        "Treat it as raw text that must appear on a new Keynote slide. "
                        "Call tools in this exact order: "
                        "1. open_keynote_and_create_slide "
                        "2. clear_slide "
                        "3. draw_rectangle with fill_color='white', border_color='black', border_width=3 "
                        "4. write_text_in_rectangle with text set exactly to the user's text and text_color='red'. "
                        "The user text is a JSON string; use its exact decoded value as the rectangle text. "
                        f"User text JSON: {json.dumps(user_input)}"
                    )

                    tool_call_count = 0
                    for _ in range(8):
                        function_calls = [
                            part.function_call
                            for candidate in response.candidates
                            for part in candidate.content.parts
                            if part.function_call.name
                        ]

                        if not function_calls:
                            agent_text = response.text if response.parts else "Done."
                            print(f"\nAgent: {agent_text}\n")
                            break

                        tool_responses = []
                        for fc in function_calls:
                            if tool_call_count > 0:
                                await wait_before_next_step(fc.name)

                            print(f"  -> Agent calling: {fc.name}({dict(fc.args)})")
                            result = await session.call_tool(fc.name, dict(fc.args))
                            result_text = result.content[0].text if result.content else "Done."
                            print(f"     {result_text}")
                            tool_call_count += 1
                            tool_responses.append(
                                genai.protos.Part(
                                    function_response=genai.protos.FunctionResponse(
                                        name=fc.name,
                                        response={"result": result_text},
                                    )
                                )
                            )

                        await wait_before_next_step("Gemini response")
                        response = chat.send_message(tool_responses)
                    else:
                        print("\nAgent stopped after too many tool-call rounds.\n")
                except google_exceptions.ResourceExhausted as e:
                    print("\nGemini quota is exhausted, so I am using the local tool workflow instead.")
                    print(f"Gemini error: {e}\n")
                    await create_slide_directly(session, user_input)
                    print()
                except google_exceptions.GoogleAPIError as e:
                    print("\nGemini API failed, so I am using the local tool workflow instead.")
                    print(f"Gemini error: {e}\n")
                    await create_slide_directly(session, user_input)
                    print()

if __name__ == "__main__":
    asyncio.run(main())
