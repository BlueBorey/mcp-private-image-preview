"""MCP UI linkage for an existing FastMCP image tool (SDK 1.19.0 API)."""

from pathlib import Path
from typing import Any, Callable

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.resources.base import Resource
from pydantic import Field


RESOURCE_URI = "ui://private-image/preview-v2.html"
RESOURCE_MIME_TYPE = "text/html;profile=mcp-app"
HTML_PATH = Path(__file__).with_name("photo_preview.html")


class McpAppHtmlResource(Resource):
    """Resource model allowing the MCP Apps MIME profile parameter."""

    mime_type: str = Field(
        default=RESOURCE_MIME_TYPE,
        pattern=r"^text/html;profile=mcp-app$",
    )
    html: str = Field(exclude=True)

    async def read(self) -> str:
        return self.html


def register_photo_preview_ui(server: FastMCP[Any]) -> None:
    """Register the static MCP App resource using FastMCP 1.19.0."""
    html = HTML_PATH.read_text(encoding="utf-8")
    server.add_resource(
        McpAppHtmlResource(
            uri=RESOURCE_URI,
            name="private-photo-preview-ui",
            description="In-memory preview for supported raster ImageContent tool results.",
            mime_type=RESOURCE_MIME_TYPE,
            html=html,
        )
    )


def register_photo_tool_with_ui(
    server: FastMCP[Any],
    handler: Callable[..., Any],
    *,
    name: str,
    title: str | None = None,
    description: str | None = None,
) -> None:
    """Register an existing handler unchanged and link it to the preview UI.

    Use this instead of separately decorating/registering the same handler.
    The handler's ImageContent result passes through FastMCP as usual.
    """
    server.add_tool(
        handler,
        name=name,
        title=title,
        description=description,
        meta={"ui": {"resourceUri": RESOURCE_URI}, "openai/outputTemplate": RESOURCE_URI},
        structured_output=False,
    )
