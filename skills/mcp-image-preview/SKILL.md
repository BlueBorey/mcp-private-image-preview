---
name: mcp-image-preview
description: Configure or verify a private MCP image-result viewer and model vision across clients. Use when exposing native raster ImageContent, testing MCP Apps image rendering, or troubleshooting why an AI can fetch images but cannot see or display them.
---

# Private MCP image previews

Use ordinary MCP native image content, such as JPEG, PNG, WebP or GIF. Preserve the original `mimeType` and image bytes. Do not turn private image data into publicly accessible media URLs to solve a rendering problem.

For user-facing previews in MCP Apps hosts, register the static UI resource with the `text/html;profile=mcp-app` MIME type and link the presentation tool's `_meta.ui.resourceUri` to it. The optional `openai/outputTemplate` alias can help compatible ChatGPT hosts. The bundled viewer renders only allowlisted raster image data inside the host iframe and has no external network dependencies. Keep data tools usable without the UI.

Test these gates separately:

1. MCP connection and authentication succeed. Use each client’s supported authorization flow; do not copy credentials between clients or weaken authentication to get a pass.
2. The actual tool result includes native image content with a valid MIME type and bytes that decode.
3. A vision-capable model independently describes visible features or text in a blind test. If the lead model lacks image input, route the image to an authorized vision model and identify this as a vision-assisted result, not direct lead-model vision. Do not expose image bytes as Base64 text to a text-only model.
4. If the user asks for in-chat display, inspect the actual client screen. An iframe or tool-call success is not proof the picture rendered. Refresh changed MCP tool metadata and start a fresh chat when required by the host.

Use the repository's synthetic `visual_fixture` tool for compatibility testing before touching private user media. Do not reveal expected fixture content in the test prompt or let the test model inspect the fixture source. When real image authorization is missing, report the exact blocker and stop instead of substituting public images.

If an authentication change appears ineffective, trace the public endpoint to the actual authentication process and confirm it loaded the new configuration. A different healthy instance does not establish this. Never log credentials or authorization artifacts. A valid but black image may be genuine source content; compare against the source before treating it as a retrieval defect or a successful visual identification.

If a host drops native MCP image results, a user-authorized private image attachment can test that host's ordinary vision input. Use a verified image obtained through the authorized source, avoid public links, and account for the receiving provider's retention rules. Report this as an attachment-based result; it does not prove the MCP image pipeline works.

Use the smallest adequate preview resolution; increase it selectively for OCR or fine detail. Report measured response bytes and distinguish transport overhead, model vision inference, and hosting costs. Do not infer that an SDK's image support implies every client, model, or UI supports it.
