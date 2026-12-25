import {extract} from "./extract.mjs"

// A second, non-text signal for upright synthetic invoices. Detect ink in the
// description, rate and amount bands with a gutter between right-aligned prices.
export function invoiceRows(gray, width) {
  if (!width || !gray.length || gray.length % width) return null
  const height = gray.length / width
  const counts = new Uint32Array(width)
  const lines = []
  for (let i=0; i<gray.length; i++) {
    if (gray[i]<170) counts[i%width]++
  }
  for (let y=0; y<height; y++) {
    let total = 0
    for (let x=0; x<width; x++) {
      if (counts[x]<height*.15 && gray[y*width+x] < 170) total++
    }
    if (total > width*.009 && total < width*.45) lines.push(y)
  }
  const bands = []
  for (const y of lines) {
    if (!bands.length || y-bands.at(-1).at(-1)>height*.003) bands.push([])
    bands.at(-1).push(y)
  }
  let rows = 0
  for (const band of bands) {
    if (band.length < height*.004) continue
    function ink(a,b) {
      let n=0
      for (let x=Math.floor(a*width); x<b*width; x++) {
        if (counts[x]<height*.15 && band.some(y=>gray[y*width+x]<170)) n++
      }
      return n/width
    }
    if (ink(.075,.42)>.019 && ink(.63,.70)>.017 && ink(.84,.92)>.017 &&
        ink(.71,.815)<.007) rows++
  }
  return rows
}

const ambiguous = raw => ({state:"ambiguous", raw, value:null})

// Only recover a literal, unique token on the same page. Never fill an ID
// from another field, normalise lookalikes or turn a conflict into agreement.
function identifier(field, text, prefix) {
  const tokens = [...text.matchAll(new RegExp("\\b"+prefix+"-[A-Za-z0-9]+\\b","g"))].map(m=>m[0])
  if (tokens.length>1 || field.state==="ambiguous") return ambiguous(field.raw)
  if (tokens.length===1) {
    const raw = tokens[0]
    if (field.raw && field.raw!==raw) return ambiguous(field.raw)
    if (!/^[A-Z]+-[A-Z0-9]+$/.test(raw)) return ambiguous(raw)
    return {state:"read",raw,value:raw}
  }
  return field.state==="read" ? ambiguous(field.raw) : field
}

export function fallback(type,text) {
  const page=extract(type,text)
  if(page.type==="unknown") return page
  page.encounter_id=identifier(page.encounter_id,text,"IP")
  if(type==="bill") page.invoice_id=identifier(page.invoice_id,text,"INV")
  if(type==="report") page.report_id=identifier(page.report_id,text,"LAB")
  return page
}
