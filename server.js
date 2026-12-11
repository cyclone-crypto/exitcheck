import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join } from "node:path";
const types = { ".html": "text/html", ".json": "application/json", ".png": "image/png", ".mp4": "video/mp4" };
createServer(async (req, res) => {
  const path = req.url === "/" ? "/index.html" : req.url.split("?")[0];
  try {
    const body = await readFile(join(".", path));
    res.writeHead(200, { "content-type": types[extname(path)] || "text/plain" });
    res.end(body);
  } catch { res.writeHead(404); res.end("not found"); }
}).listen(process.env.PORT || 8080, () => console.log("ExitCheck on http://localhost:" + (process.env.PORT || 8080)));
