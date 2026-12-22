import http from "node:http";
import path from "node:path";
import {readFileSync} from "node:fs";
import {bundle} from "@remotion/bundler";
import {renderMedia, selectComposition} from "@remotion/renderer";

const serveUrl = await bundle({entryPoint: path.resolve("src/index.jsx")});
let queue = Promise.resolve();

http.createServer(async (req, res) => {
  const reply = (status, value) => {
    res.writeHead(status, {"Content-Type": "application/json"});
    res.end(JSON.stringify(value));
  };
  if (req.method === "GET" && req.url === "/health") return reply(200, {ready: true});
  if (req.method !== "POST" || req.url !== "/render") return reply(404, {error: "Not found"});
  try {
    let body = "";
    for await (const chunk of req) {
      body += chunk;
      if (body.length > 2_000_000) return reply(413, {error: "Request too large"});
    }
    const {scenes, outputFile, images} = JSON.parse(body);
    if (!Array.isArray(scenes) || !scenes.length ||
        scenes.some(s => !Number.isInteger(s.frames) || s.frames < 1) ||
        scenes.reduce((n, s) => n + s.frames, 0) > 30 * 60 * 5 ||
        !/^\.autotube_[a-f0-9]{32}\.mp4$/.test(outputFile)) {
      return reply(400, {error: "Invalid render request"});
    }
    const inputProps = {scenes: scenes.map((s, i) => {
      let imageData = Array.isArray(images) && images.length && i % 2 === 0 ? images[Math.floor(i / 2) % images.length] : null;
      if (s.sceneAsset) {
        if (!/^[a-f0-9]{32}\/scene_[0-9]{1,2}\.jpg$/.test(s.sceneAsset)) throw new Error("Invalid scene asset");
        imageData = "data:image/jpeg;base64," + readFileSync(path.join("/videos/scene_plans", s.sceneAsset)).toString("base64");
      }
      return {...s, imageData};
    })};
    const task = queue.then(async () => {
      const composition = await selectComposition({serveUrl, id: "AutoTube", inputProps});
      await renderMedia({serveUrl, composition, inputProps, codec: "h264",
        outputLocation: path.join("/videos", outputFile), concurrency: 2,
        chromiumOptions: {enableMultiProcessOnLinux: true}});
    });
    queue = task.catch(() => {});
    await task;
    reply(200, {success: true, outputFile});
  } catch (error) {
    reply(500, {error: String(error)});
  }
}).listen(3000, "0.0.0.0");
