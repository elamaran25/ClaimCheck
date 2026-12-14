import { createHash } from "node:crypto"

const model = "qwen3.5:0.8b"
const prompt = "Transcribe the printed document exactly, in reading order. Plain text only, one line per printed line. Write each labelled field as Label: value. For each table row use spaces between row number, description, quantity, rate and amount. Preserve all digits, leading zeros, decimal points, punctuation and case. Use ? for unreadable text. Do not infer values or calculate. No Markdown or commentary."

export async function transcribe(jpeg, request = fetch) {
  if (jpeg.length > 2 ** 20 || jpeg[0] !== 255 || jpeg[1] !== 216)
    throw Error("Expected a small JPEG")
  const start = performance.now()
  const response = await request("http://127.0.0.1:11434/api/chat", {
    method: "POST", redirect: "error", signal: AbortSignal.timeout(180000),
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model, stream: false, think: false,
      options: { temperature: 0, seed: 314159, num_ctx: 4096, num_predict: 1024 },
      messages: [{ role: "user", content: prompt, images: [jpeg.toString("base64")] }],
    }),
  })
  if (!response.ok) throw Error("Ollama unavailable")
  const result = await response.json()
  if (result.model !== model || !result.done || result.done_reason === "length" ||
      !result.message?.content?.trim()) throw Error("Incomplete transcription")
  return { model, text: result.message.content, ms: Math.round(performance.now() - start),
    sha256: createHash("sha256").update(jpeg).digest("hex") }
}

export async function visionRoute(req, res) {
  if (req.method !== "POST" || req.headers.origin !== "http://127.0.0.1:4173" ||
      req.headers["content-type"] !== "image/jpeg" || !(Number(req.headers["content-length"]) <= 2 ** 20))
    return res.writeHead(400).end()
  try {
    const chunks = []
    for await (const chunk of req) chunks.push(chunk)
    const data = await transcribe(Buffer.concat(chunks))
    res.writeHead(200, { "Content-Type": "application/json", "Cache-Control": "no-store" })
      .end(JSON.stringify(data))
  } catch {
    res.writeHead(502).end("Check local Ollama and the installed qwen3.5:0.8b model.")
  }
}
