"""Validate MCP Apps linkage against the installed Python MCP SDK."""

import asyncio
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ImageContent

from server_adapter import RESOURCE_MIME_TYPE, RESOURCE_URI, register_photo_preview_ui, register_photo_tool_with_ui


async def verify() -> None:
    server = FastMCP("photo-ui-contract-check")
    register_photo_preview_ui(server)

    async def empty_handler() -> list[Any]:
        return []

    register_photo_tool_with_ui(server, empty_handler, name="photo_preview_contract_demo")

    listed_tools = await server.list_tools()
    tool = next(item for item in listed_tools if item.name == "photo_preview_contract_demo")
    tool_json = tool.model_dump(by_alias=True)
    assert tool_json["_meta"]["ui"]["resourceUri"] == RESOURCE_URI
    assert tool_json["_meta"]["openai/outputTemplate"] == RESOURCE_URI

    listed_resources = await server.list_resources()
    resource = next(item for item in listed_resources if str(item.uri) == RESOURCE_URI)
    assert resource.mimeType == RESOURCE_MIME_TYPE

    contents = await server.read_resource(RESOURCE_URI)
    html = contents[0].content
    assert contents[0].mime_type == RESOURCE_MIME_TYPE
    assert "ui/notifications/tool-result" in html
    assert 'method: "ui/initialize"' in html
    assert 'method: "ui/notifications/initialized"' in html
    assert "data:${block.mimeType};base64," in html
    assert '"image/jpeg", "image/png", "image/webp", "image/gif"' in html
    assert "connect-src 'none'" in html
    assert "img-src data:" in html

    tool_result = await server.call_tool("photo_preview_contract_demo", {})
    assert tool_result == []

    synthetic_data = "c3ludGhldGljLWpwZWctc2VudGluZWw="

    async def synthetic_image_handler() -> list[ImageContent]:
        return [ImageContent(type="image", mimeType="image/jpeg", data=synthetic_data)]

    register_photo_tool_with_ui(server, synthetic_image_handler, name="synthetic_image_contract_demo")
    image_result = await server.call_tool("synthetic_image_contract_demo", {})
    assert len(image_result) == 1
    assert image_result[0].type == "image"
    assert image_result[0].mimeType == "image/jpeg"
    assert image_result[0].data == synthetic_data

    print("PASS: tool links to UI resource; MIME type and HTML contract are valid.")
    print("PASS: empty demo does not access a photo source.")
    print("PASS: synthetic ImageContent returns as the same native MCP content block.")


if __name__ == "__main__":
    asyncio.run(verify())
