import { createServer } from "node:http"
import { readFile } from "node:fs/promises"
import { cpus, totalmem } from "node:os"
import { visionRoute } from "./vision.mjs"

const assets = new Map([
  ["/hospital", "hospital.html"], ["/hospital.mjs", "hospital.mjs"], ["/sample.mjs", "sample.mjs"],
  ["/style.css", "style.css"],
  ["/", "index.html"], ["/run.mjs", "run.mjs"], ["/fixtures.mjs", "fixtures.mjs"],
  ["/eng.traineddata.gz", "node_modules/@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz"],
])
for (const name of ["pdf.min.mjs", "pdf.worker.min.mjs", "pdf.renderer.min.mjs"])
  assets.set("/" + name, "node_modules/pdfjs-dist/build/" + name)
for (const name of ["tesseract.min.js", "worker.min.js"])
  assets.set("/" + name, "node_modules/tesseract.js/dist/" + name)
for (const variant of ["", "-simd", "-relaxedsimd"]) {
  const name = "tesseract-core" + variant + "-lstm.wasm.js"
  assets.set("/" + name, "node_modules/tesseract.js-core/" + name)
}

createServer(async (req, res) => {
  if (req.url === "/vision" && req.headers.host === "127.0.0.1:4173")
    return visionRoute(req, res)
  const path = assets.get(req.url)
  if (!path || req.method !== "GET" || req.headers.host !== "127.0.0.1:4173")
    return res.writeHead(404).end()
  try {
    const data = await readFile(new URL(path, import.meta.url))
    res.writeHead(200, {
      "Content-Type": path.endsWith("css") ? "text/css" : path.endsWith("js") ? "text/javascript" :
        path.endsWith("html") ? "text/html" : "application/octet-stream",
      "Cache-Control": "no-store",
      "Content-Security-Policy": "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; img-src 'self' blob: data:",
    }).end(data)
  } catch {
    res.writeHead(500).end()
  }
}).listen(4173, "127.0.0.1", () => {
  console.log("http://127.0.0.1:4173/", cpus()[0].model, totalmem(), "bytes RAM")
})
