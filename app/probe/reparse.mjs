// Offline adapter for the same browser-compatible functions, without new OCR.
import {fallback, invoiceRows} from "./fallback.mjs"
import {createInterface} from "node:readline"

for await (const line of createInterface({input:process.stdin})) {
  const {type,text,pixels,width} = JSON.parse(line)
  const rows = pixels ? invoiceRows(Buffer.from(pixels,"base64"),width) : null
  console.log(JSON.stringify({raw:JSON.stringify(fallback(type,text)), rows}))
}
