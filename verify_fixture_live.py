import argparse
import asyncio
import base64
from io import BytesIO

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from PIL import Image


async def main(port: int):
    async with streamablehttp_client(f'http://127.0.0.1:{port}/mcp') as (reader, writer, _):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert any(t.name == 'visual_fixture' for t in tools.tools)
            result = await session.call_tool('visual_fixture', {})
            assert not result.isError
            images = [b for b in result.content if b.type == 'image']
            assert len(images) == 2
            for index, block in enumerate(images):
                assert block.mimeType == 'image/jpeg'
                data = base64.b64decode(block.data, validate=True)
                with Image.open(BytesIO(data)) as im:
                    assert im.size == (420, 280)
                    im.load()
                print(f'PASS fixture {index+1}: {len(data)} JPEG bytes, 420x280 decoded')

            result = await session.call_tool('format_fixture', {})
            assert not result.isError
            images = [b for b in result.content if b.type == 'image']
            assert [b.mimeType for b in images] == ['image/jpeg', 'image/png', 'image/webp', 'image/gif']
            for block in images:
                data = base64.b64decode(block.data, validate=True)
                with Image.open(BytesIO(data)) as im:
                    assert im.size == (420, 280)
                    im.load()
                print(f'PASS {block.mimeType}: {len(data)} bytes decoded')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=19099)
    asyncio.run(main(parser.parse_args().port))
