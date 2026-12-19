import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { dirname, extname, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
const types = { ".html": "text/html", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".mp4": "video/mp4" };
const root = dirname(fileURLToPath(import.meta.url));
createServer(async (req, res) => {
  let path;
  try { path = decodeURIComponent(req.url.split("?")[0]); } catch { res.writeHead(404); res.end("not found"); return; }
  if (path === "/") path = "/index.html";
  // Never serve dotfiles/dot-directories (.env, .git, ...) and never
  // resolve outside this app's own directory (../ traversal).
  const file = resolve(root, "." + path);
  if (path.split("/").some(seg => seg.startsWith(".")) || (file !== root && !file.startsWith(root + sep))) {
    res.writeHead(404); res.end("not found"); return;
  }
  try {
    const body = await readFile(file);
    res.writeHead(200, { "content-type": types[extname(path)] || "text/plain" });
    res.end(body);
  } catch { res.writeHead(404); res.end("not found"); }
}).listen(process.env.PORT || 8080, () => console.log("ExitCheck on http://localhost:" + (process.env.PORT || 8080)));
