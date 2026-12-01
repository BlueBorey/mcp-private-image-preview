"""Loopback-only or stdio fixture for testing a client's actual image vision.

The image is generated in memory; this server never accesses private data.
"""

import argparse
from io import BytesIO

from mcp.server.fastmcp import FastMCP, Image
from PIL import Image as Canvas, ImageDraw, ImageFont

from server_adapter import RESOURCE_URI, register_photo_preview_ui


def make_fixture(number: int, image_format: str = "JPEG") -> bytes:
    canvas = Canvas.new("RGB", (420, 280), (246, 241, 225))
    draw = ImageDraw.Draw(canvas)
    if number == 1:
        draw.ellipse((25, 26, 175, 176), fill=(27, 100, 224))
        draw.polygon([(225, 175), (305, 28), (385, 175)], fill=(231, 50, 38))
        code = "K7Q4"
    elif number == 2:
        draw.rectangle((25, 26, 175, 176), fill=(25, 151, 70))
        draw.ellipse((225, 26, 375, 176), fill=(236, 147, 24))
        code = "M2P8"
    elif number == 3:
        draw.polygon([(100, 25), (175, 100), (100, 175), (25, 100)], fill=(115, 43, 185))
        draw.rectangle((225, 55, 385, 145), fill=(17, 180, 190))
        code = "R8V5"
    elif number == 4:
        draw.polygon([(25, 175), (100, 25), (175, 175)], fill=(25, 25, 25))
        draw.ellipse((225, 55, 385, 145), fill=(205, 28, 130))
        code = "H3X9"
    else:
        raise ValueError("fixture must be between 1 and 4")
    font = ImageFont.load_default(size=34)
    draw.text((30, 205), code, font=font, fill=(25, 25, 25))
    buf = BytesIO()
    canvas.save(buf, format=image_format, quality=90)
    return buf.getvalue()


def create_server(port: int = 19099) -> FastMCP:
    mcp = FastMCP(
        "Private image compatibility fixture",
        host="127.0.0.1",
        port=port,
        streamable_http_path="/mcp",
        json_response=True,
        stateless_http=True,
    )
    register_photo_preview_ui(mcp)

    @mcp.tool(meta={"ui": {"resourceUri": RESOURCE_URI}, "openai/outputTemplate": RESOURCE_URI})
    def visual_fixture() -> list:
        """Return two locally generated JPEG images for a blind vision test."""
        return ["Synthetic fixture 1", Image(data=make_fixture(1), format="jpeg"),
                "Synthetic fixture 2", Image(data=make_fixture(2), format="jpeg")]

    @mcp.tool(meta={"ui": {"resourceUri": RESOURCE_URI}, "openai/outputTemplate": RESOURCE_URI})
    def format_fixture() -> list:
        """Return synthetic raster images in four supported formats."""
        return [Image(data=make_fixture(index, fmt.upper()), format=fmt)
                for index, fmt in enumerate(("jpeg", "png", "webp", "gif"), 1)]

    return mcp


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    parser.add_argument("--port", type=int, default=19099)
    args = parser.parse_args()
    create_server(args.port).run(transport=args.transport)
