import { invoice, check } from "./fixtures.mjs"

const result = document.querySelector("#result")
const banner = document.querySelector("#status")
document.querySelector("#refresh").onclick = () => location.reload()
const mismatches = []
function record(id, text, expected) {
  const output = document.getElementById(id)
  output.textContent = text.trim() || "No text detected"
  report[id] = text.trim()
  try {
    check(text, expected)
  } catch {
    output.className = "fail"
    mismatches.push(id)
  }
}
const report = { browser: navigator.userAgent, memoryGiB: navigator.deviceMemory }
function show(status) {
  banner.className = status === "PASS" ? "pass" : status.startsWith("FAIL") ? "fail" : ""
  banner.textContent = status === "PASS" ? `✓ All three readings match · ${report.totalMs} ms` : status
  result.textContent = JSON.stringify({ status, ...report }, null, 2)
}
const now = () => Math.round(performance.now())
const token = () => String(100000 + crypto.getRandomValues(new Uint32Array(1))[0] % 900000)
const pdfCanvas = document.querySelector("#pdf")
const canvas = document.createElement("canvas")
canvas.width = 1200
canvas.height = 1600
const ctx = canvas.getContext("2d")
let worker, task
const timer = setTimeout(() => {
  show("FAIL timeout")
  window.stop()
  worker?.terminate()
  task?.destroy()
}, 60000)

async function run() {
  const pdf = await import("/pdf.min.mjs")
  pdf.GlobalWorkerOptions.workerSrc = "/pdf.worker.min.mjs"
  report.modulesMs = now()
  const code = token()
  const file = invoice(code)
  report.pdfBytes = file.size
  task = pdf.getDocument({ data: await file.arrayBuffer(), useSystemFonts: true })
  const page = await (await task.promise).getPage(1)
  const text = (await page.getTextContent()).items.map(item => item.str).join("")
  record("native", text, "Invoice " + code)
  await page.render({ canvasContext: pdfCanvas.getContext("2d"), viewport: page.getViewport({ scale: 2 }) }).promise
  report.pdfMs = now() - report.modulesMs
  show("Starting OCR")
  const start = now()
  worker = await Tesseract.createWorker("eng", 1, {
    workerPath: location.origin + "/worker.min.js", workerBlobURL: false,
    corePath: location.origin, langPath: location.origin, cacheMethod: "none",
  })
  report.workerMs = now() - start
  const raster = now()
  record("raster", (await worker.recognize(pdfCanvas)).data.text, "Invoice " + code)
  report.rasterMs = now() - raster

  const label = "Receipt " + token()
  const shade = ctx.createLinearGradient(0, 0, 1200, 1600)
  shade.addColorStop(0, "#ccc")
  shade.addColorStop(1, "white")
  ctx.fillStyle = shade
  ctx.fillRect(0, 0, 1200, 1600)
  ctx.rotate(0.018)
  ctx.fillStyle = "#222"
  ctx.font = "64px Arial"
  ctx.fillText(label, 120, 320)
  const jpeg = new File([await new Promise(resolve => canvas.toBlob(resolve, "image/jpeg", 0.82))],
    "receipt.jpg", { type: "image/jpeg" })
  report.jpegBytes = jpeg.size
  const image = document.querySelector("#jpeg")
  image.src = URL.createObjectURL(jpeg)
  try {
    await image.decode()
    image.hidden = false
  } finally {
    URL.revokeObjectURL(image.src)
  }
  const photo = now()
  record("photo", (await worker.recognize(jpeg)).data.text, label)
  report.photoMs = now() - photo
  report.totalMs = now()
  show(report.totalMs >= 60000 ? "FAIL timeout" :
    mismatches.length ? "FAIL · Please verify " + mismatches.join(", ") : "PASS")
}

run().catch(error => show("FAIL " + error)).finally(() => {
  clearTimeout(timer)
  worker?.terminate()
  task?.destroy()
})
