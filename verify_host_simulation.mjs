import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const html = readFileSync(new URL("./photo_preview.html", import.meta.url), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script, "inline UI script exists");
assert.doesNotMatch(html, /<(?:script|link)[^>]+(?:src|href)=|@import|url\(/i);
assert.match(html, /connect-src 'none'/);
assert.match(html, /img-src data:/);
assert.doesNotMatch(script, /\b(?:fetch|XMLHttpRequest|WebSocket)\b/);

class Element {
  children = [];
  listeners = new Map();
  textContent = "";
  alt = "";
  decoding = "";
  src = "";

  append(child) {
    this.children.push(child);
  }

  addEventListener(name, callback) {
    this.listeners.set(name, callback);
  }

  trigger(name) {
    this.listeners.get(name)?.();
  }

  replaceChildren() {
    this.children = [];
  }
}

const status = new Element();
const gallery = new Element();
const elements = { status, gallery };
const listeners = new Map();
const outbound = [];
const parent = {
  postMessage(message) {
    outbound.push(message);
  },
};
const window = {
  parent,
  addEventListener(name, callback) {
    listeners.set(name, callback);
  },
};
const document = {
  getElementById(id) {
    return elements[id];
  },
  createElement() {
    return new Element();
  },
};

runInNewContext(script, { window, document, Uint8Array });
assert.equal(outbound[0]?.method, "ui/initialize");
assert.equal(outbound[0]?.params?.appInfo?.name, "private-photo-preview");
assert.equal(JSON.stringify(outbound[0]?.params?.appCapabilities?.availableDisplayModes), JSON.stringify(["inline"]));

const sendHostMessage = (data) => listeners.get("message")({ source: parent, data });
const syntheticData = Buffer.from([0xff, 0xd8, 0xff, 0xd9]).toString("base64");
sendHostMessage({
  jsonrpc: "2.0",
  method: "ui/notifications/tool-result",
  params: { content: [{ type: "image", mimeType: "image/jpeg", data: syntheticData }] },
});
assert.equal(gallery.children.length, 0, "tool result is ignored before host initialization");

sendHostMessage({
  jsonrpc: "2.0",
  id: 1,
  result: {
    protocolVersion: "2026-01-26",
    hostInfo: { name: "host-simulator", version: "1.0" },
    hostCapabilities: {},
    hostContext: {},
  },
});
assert.equal(outbound[1]?.method, "ui/notifications/initialized");

sendHostMessage({
  jsonrpc: "2.0",
  method: "ui/notifications/tool-result",
  params: {
    content: [
      { type: "text", text: "Ignored by the image view" },
      { type: "image", mimeType: "image/jpeg", data: syntheticData },
      { type: "image", mimeType: "image/svg+xml", data: syntheticData },
    ],
  },
});
assert.equal(status.textContent, "Loading 1 private photo…");
assert.equal(gallery.children.length, 1);
const renderedImage = gallery.children[0].children[0];
assert.equal(renderedImage.src, `data:image/jpeg;base64,${syntheticData}`);
renderedImage.trigger("load");
assert.equal(status.textContent, "1 private photo");

sendHostMessage({
  jsonrpc: "2.0",
  method: "ui/notifications/tool-result",
  params: { content: [{ type: "image", mimeType: "image/jpeg", data: syntheticData }] },
});
gallery.children[0].children[0].trigger("error");
assert.equal(status.textContent, "Image data could not be decoded.");

for (const mimeType of ["image/png", "image/webp", "image/gif"]) {
  sendHostMessage({jsonrpc:"2.0", method:"ui/notifications/tool-result", params: {content:[{type:"image",mimeType,data:syntheticData}]}});
  assert.equal(gallery.children.length, 1);
  const im = gallery.children[0].children[0];
  assert.equal(im.src, `data:${mimeType};base64,${syntheticData}`);
  im.trigger("load");
  assert.equal(status.textContent, "1 private photo");
}

sendHostMessage({ jsonrpc: "2.0", method: "ui/notifications/tool-result", params: { content: [] } });
assert.equal(status.textContent, "No displayable raster image content was returned.");
assert.equal(gallery.children.length, 0);

console.log("PASS: host initialization gates tool results and sends initialized.");
console.log("PASS: JPEG/PNG/WebP/GIF ImageContent uses inline data URLs; SVG is rejected.");
console.log("PASS: UI has no external resource references or network APIs.");
