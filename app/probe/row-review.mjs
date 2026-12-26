import {createInterface} from "node:readline"
import {inspectRows} from "./rows.mjs"

for await (const line of createInterface({input:process.stdin})) {
  const {raw,text,tsv,pixels,width} = JSON.parse(line)
  console.log(JSON.stringify(inspectRows(JSON.parse(raw),text,tsv,Buffer.from(pixels,"base64"),width)))
}
