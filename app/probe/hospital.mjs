import { bill, receipt, rows, totals, score } from "./sample.mjs"

const $ = selector => document.querySelector(selector)
function paper(height) {
  const page = document.createElement("canvas")
  page.width = 1100
  page.height = height
  const ctx = page.getContext("2d")
  ctx.fillStyle = "#fffef9"
  ctx.fillRect(0, 0, page.width, height)
  return ctx
}
function render(isBill) {
  const ctx = paper(isBill ? 1500 : 1040)
  function print(text, x, y, size = 28, bold = false) {
    ctx.font = (bold ? "bold " : "") + size + "px Arial"
    ctx.fillStyle = "#1d2e3c"
    ctx.fillText(text, x, y)
  }
  function line(y) {
    ctx.fillStyle = "#718493"
    ctx.fillRect(65, y, 970, 2)
  }
  print("Nivora Vale Hospital", 65, 84, 44, true)
  print("SYNTHETIC SAMPLE", 795, 80, 22, true)
  print("18 Willow Arcade, Navira Nagar   |   Inpatient Accounts   |   India", 65, 126, 24)
  line(150)
  print(isBill ? "FINAL INPATIENT BILL" : "PAYMENT RECEIPT", 65, 205, 32, true)
  print("Currency   INR", 840, 205, 25)
  function fields(pairs, y) {
    pairs.forEach(([key, value], i) => {
      print(key + " :", 70, y + i * 49)
      print(value, 440, y + i * 49)
    })
  }
  fields(isBill ? bill : receipt, 266)
  if (isBill) {
    ctx.fillStyle = "#e0e6eb"
    ctx.fillRect(65, 650, 970, 57)
    function row(values, y, head = false) {
      values.forEach((v, i) => print(v, [75, 140, 560, 710, 890][i], y, 26, head))
    }
    row(["No", "Service", "Qty", "Rate", "Amount"], 688, true)
    rows.forEach((cells, i) => row([String(i + 1), ...cells], 755 + i * 52))
    line(1048)
    fields(totals, 1100)
  }
  const end = ctx.canvas.height
  line(end - 218)
  print("Billing desk   /   Counter 03", 65, end - 152, 24)
  print("Authorised cashier", 790, end - 152, 24)
  print("Computer generated sample. No payment or claim is valid.", 65, end - 60, 22)
  if (!isBill) {
    ctx.translate(866, 605)
    ctx.rotate(-0.22)
    ctx.globalAlpha = 0.52
    ctx.strokeStyle = "#355298"
    ctx.lineWidth = 5
    ctx.strokeRect(-100, -48, 200, 86)
    print("PAID", -58, 12, 46, true)
  }
  return ctx.canvas
}

function degrade(source, seed) {
  const ctx = paper(source.height)
  const { width, height } = source
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296
  ctx.save()
  ctx.translate(width / 2, height / 2)
  ctx.rotate(-0.028)
  ctx.filter = "blur(1.35px) contrast(85%)"
  ctx.drawImage(source, -width / 2, -height / 2)
  ctx.restore()
  const pixels = ctx.getImageData(0, 0, width, height)
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const p = (y * width + x) * 4
      const fold = Math.abs(x - 508 - y * 0.025)
      const shadow = 1 - 0.33 * Math.pow(x / width, 3) - 0.22 * Math.exp(-fold / 13)
      const noise = (random() - 0.5) * 54 - (random() < 0.001 ? 115 : 0)
      for (let c = p; c < p + 3; c++) pixels.data[c] = pixels.data[c] * shadow + noise
    }
  }
  ctx.putImageData(pixels, 0, 0)
  return ctx.canvas.toDataURL("image/jpeg", 0.48)
}

// Compare local ink density with the surrounding paper using two blur radii.
async function filter(jpeg) {
  const image = new Image()
  image.src = jpeg
  await image.decode()
  const ctx = paper(image.height)
  function blur(radius) {
    ctx.filter = "blur(" + radius + "px)"
    ctx.drawImage(image, 0, 0)
    return ctx.getImageData(0, 0, image.width, image.height)
  }
  const fine = blur(0.8)
  const background = blur(12)
  for (let p = 0; p < fine.data.length; p += 4) {
    const value = fine.data[p + 1] < background.data[p + 1] * 0.84 ? 0 : 255
    fine.data.fill(value, p, p + 3)
  }
  ctx.putImageData(fine, 0, 0)
  return ctx.canvas.toDataURL()
}

const versions = ["Clean", "Noisy", "Filtered"]
const pages = [true, false].map((isBill, i) => {
  const page = render(isBill)
  return { name: isBill ? "Hospital bill" : "Receipt", scans: [page.toDataURL(), degrade(page, 314159 + i)], results: [] }
})
let current = 0
function ratio(cells) {
  return cells ? cells.filter(c => c.hit).length + "/" + cells.length : "…"
}
function display() {
  const { scans, results, name, vlm } = pages[current]
  const variant = $("#version").selectedIndex
  $("#bill").setAttribute("aria-pressed", current === 0)
  $("#receipt").setAttribute("aria-pressed", current === 1)
  $("#scan").hidden = !scans[variant]
  $("#zoom").disabled = !scans[variant]
  if (scans[variant]) $("#scan").src = scans[variant]
  $("#caption").textContent = name + " · " + versions[variant]
  $("#raw").textContent = results[variant]?.text ?? "Reading…"
  $("#ocrText").textContent = results[1]?.text ?? "Reading…"
  $("#vlmText").textContent = vlm?.text ?? "No completed run"
  $("#fingerprint").textContent = vlm ? vlm.model + " · " + vlm.ms + " ms · JPEG SHA-256 " + vlm.sha256 : ""
  $("#summary").textContent = "Noisy JPEG · OCR " + ratio(results[1]?.cells) +
    " · Qwen " + (vlm ? ratio(vlm.cells) : "pending")
  const body = $("tbody")
  body.replaceChildren()
  results[0]?.cells.forEach(({ key, expected }, i) => {
    const row = body.insertRow()
    row.insertCell().textContent = key
    row.insertCell().textContent = expected
    for (const result of [results[1], vlm, results[2], results[0]]) {
      const cell = row.insertCell()
      if (!result) {
        cell.textContent = "…"
        continue
      }
      const reading = result.cells[i]
      cell.textContent = reading.actual || "—"
      cell.className = reading.hit ? "pass" : "fail"
    }
  })
}
$("#rerun").onclick = () => location.reload()
$("#zoom").onclick = () => {
  $("dialog img").src = $("#scan").src
  $("dialog").showModal()
  $("dialog").scrollTop = 0
}
$("#bill").onclick = () => { current = 0; display() }
$("#receipt").onclick = () => { current = 1; display() }
$("#version").onchange = display
$("#compare").onclick = async () => {
  $("#compare").disabled = true
  for (const page of pages) delete page.vlm
  display()
  try {
    for (const [i, page] of pages.entries()) {
      $("#vision").textContent = "Qwen is reading the noisy " + page.name.toLowerCase() + "…"
      const bytes = Uint8Array.from(atob(page.scans[1].split(",")[1]), c => c.charCodeAt(0))
      const jpeg = new Blob([bytes], { type: "image/jpeg" })
      const response = await fetch("/vision", { method: "POST", body: jpeg })
      if (!response.ok) throw Error("Check local Ollama and qwen3.5:0.8b")
      const data = await response.json()
      const digest = await crypto.subtle.digest("SHA-256", await jpeg.arrayBuffer())
      const hash = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, "0")).join("")
      if (hash !== data.sha256) throw Error("JPEG mismatch")
      page.vlm = { ...data, cells: score(data.text, i === 0) }
      display()
    }
    $("#vision").textContent = "Both noisy JPEGs · OCR " + ratio(pages.flatMap(p => p.results[1].cells)) +
      " · Qwen " + ratio(pages.flatMap(p => p.vlm.cells))
  } catch (error) {
    $("#vision").textContent = "Incomplete · " + error.message
  } finally {
    $("#compare").disabled = false
  }
}
display()

async function run() {
  const worker = await Tesseract.createWorker("eng", 1, {
    workerPath: location.origin + "/worker.min.js", workerBlobURL: false,
    corePath: location.origin, langPath: location.origin, cacheMethod: "none",
  })
  try {
    await worker.setParameters({ tessedit_pageseg_mode: "6" })
    for (const page of pages) page.scans.push(await filter(page.scans[1]))
    for (const [i, page] of pages.entries()) {
      for (const [j, scan] of page.scans.entries()) {
        $("#progress").textContent = "Reading " + page.name + " · " + versions[j] + "…"
        const { data: { text } } = await worker.recognize(scan)
        page.results.push({ text, cells: score(text, i === 0) })
        display()
      }
    }
    $("#compare").disabled = false
    $("#progress").textContent = "OCR across both documents   ·   " + versions.map((label, j) =>
      label + " " + ratio(pages.flatMap(p => p.results[j].cells))).join("   ·   ")
  } finally {
    await worker.terminate()
  }
}
run().catch(error => { $("#progress").textContent = "Incomplete run · " + error.message })
