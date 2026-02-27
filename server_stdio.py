import logging

import mcp.types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server

from tools import router, MODULES

logging.basicConfig(level=logging.INFO)


async def main_async() -> None:
    app = Server("decision-mind")
    SAMPLE_RESOURCES = {
        "greeting": "Hello! This is a sample text resource.",
        "help": "This server provides a few sample text resources for testing.",
        "about": "This is the MCP demo server implementation.",
    }

    @app.list_resources()
    async def list_resources() -> list[types.Resource]:
        return [
            types.Resource(
                uri=f"file://{name}.txt",
                name=name,
                description=f"A sample text resource named {name}",
                mimeType="text/plain",
            )
            for name in SAMPLE_RESOURCES.keys()
        ]

    @app.read_resource()
    async def read_resource(uri: str) -> str | bytes:
        print("Received resource URI:", uri)
        name = str(uri).replace("file://", "").replace(".txt", "").replace("/", "")
        if name not in SAMPLE_RESOURCES:
            raise ValueError(f"Unknown resource: {uri}")

        return SAMPLE_RESOURCES[name]

    @app.call_tool()
    async def call_tool(
            name: str, arguments: dict
    ) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
        try:
            response = await router(name, "handler", arguments)
            return response
        except (ValueError, AttributeError) as e:
            return types.CallToolResult(
                content=types.TextContent(type="text", text=f"Failed to Call Tool {name}: {str(e)}"), isError=True)

    @app.list_tools()
    async def list_tools() -> list[types.Tool]:
        infos = []
        for module_name, model_info in MODULES.items():
            infos.append(model_info[1])
        return infos

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


def main():
    import asyncio
    asyncio.run(main_async())


if __name__ == "__main__":
    main()