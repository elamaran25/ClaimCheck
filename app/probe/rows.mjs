// Upright invoices. Use TSV for positions only, never to repair archived fields.
function linesFrom(tsv, width, height) {
  const lines = new Map()
  for (const line of tsv.split(/\r?\n/)) {
    const cells = line.split("\t")
    if (cells[0] !== "5") continue
    const key = cells.slice(1,5).join("/")
    const [x,y,w,h] = cells.slice(6,10).map(Number)
    if (![x,y,w,h].every(Number.isInteger) || x<0 || y<0 || w<=0 || h<=0 ||
        x+w>width || y+h>height || !cells[11]) return []
    if (!lines.has(key)) lines.set(key, [])
    lines.get(key).push({x,y,right:x+w,bottom:y+h,text:cells[11]})
  }
  return Array.from(lines.values(), words => ({
    words, text:words.map(w=>w.text).join(" "),
    top:Math.min(...words.map(w=>w.y)), bottom:Math.max(...words.map(w=>w.bottom))
  }))
}

function bands(values, gap) {
  const groups = []
  for (const y of values) {
    if (!groups.length || y-groups.at(-1).end>gap) groups.push({start:y})
    groups.at(-1).end=y
  }
  return groups
}

// Project ink independently of OCR so an entirely omitted line still counts.
// Ignore thin rules, including persistent vertical strokes through the body.
function scan(gray, width, start, end, size) {
  const streak = new Uint32Array(width), columns = new Uint32Array(width)
  const dense = []
  for (let y=start; y<end; y++) {
    let count=0
    for (let x=0; x<width; x++) if (gray[y*width+x]<160) count++
    if (count>width*.48) dense.push(y)
    for (let x=0; x<width; x++) {
      streak[x] = gray[y*width+x]<160 && count<=width*.48 ? streak[x]+1 : 0
      columns[x] = Math.max(columns[x],streak[x])
    }
  }
  const rules = new Set(dense)
  const ink = []
  for (let y=start; y<end; y++) {
    if (rules.has(y)) continue
    let count=0
    for (let x=0; x<width; x++) {
      if (columns[x]<size*2 && gray[y*width+x]<160) count++
    }
    if (count>size*.4) ink.push(y)
  }
  return {stripes:bands(dense,size*.5).filter(b=>b.end-b.start>=size*.4),
          rows:bands(ink,Math.max(1,size*.2)).filter(b=>b.end-b.start>=size*.35)}
}

export function inspectRows(page, text, tsv, gray, width) {
  const fail = reason => ({rows:null,reason})
  if (!page.items?.length || !tsv || !width || !gray?.length || gray.length%width)
    return fail("missing inputs or items")
  const lines = linesFrom(tsv,width,gray.length/width)
  const norm = s => s.trim().replace(/\s+/g," ")
  if (!lines.length || lines.map(l=>l.text).join(" ")!==norm(text))
    return fail("unaligned transcript")
  const ends = lines.filter(l=>/^(Subtotal\b|Continued on next page)/i.test(l.text))
  if (ends.length!==1) return fail("uncertain end")
  const end = ends[0]
  const before = lines.slice(0,lines.indexOf(end))
  const headers = before.filter(l=>/\bQty\b.*\bRate\b.*\bAmount\b/i.test(l.text))
  if (headers.length>1) return fail("multiple headers")
  const header = headers[0]
  const anchor = header ?? before.findLast(l=>/\b(Invoice date|Service (from|to))\b/i.test(l.text))
  if (!anchor || anchor.bottom>=end.top) return fail("uncertain start")
  const body = before.slice(before.indexOf(anchor)+1)
  const sizes = body.flatMap(l=>l.words.map(w=>w.bottom-w.y)).sort((a,b)=>a-b)
  const size = sizes[Math.floor(sizes.length/2)]
  if (!size || body.length!==page.items.length) return fail("unmatched text lines")
  const {rows,stripes} = scan(gray,width,anchor.bottom,end.top,size)
  // A solid reverse-video header may have no recognized words.
  if ((!header && stripes.length!==1) || stripes.length>1 ||
      stripes.some(s=>s.end>=body[0].top || (header && s.start!==header.bottom)))
    return fail("uncertain header")
  if (rows.length!==body.length) return fail("unmatched ink bands")

  const evidence=[]
  for (const [i,line] of body.entries()) {
    const {words,top,bottom} = line
    const {description,quantity,unit_price,amount} = page.items[i]
    const [rate,price] = words.slice(-2)
    if (!price || amount.state!=="read" || unit_price.state!=="read" ||
        price.text!==amount.raw || rate.text!==unit_price.raw)
      return fail("unreadable or conflicting money")
    const first = words.slice(0,-2).map(w=>w.text).join(" ")
    if (first!==description.raw+" "+quantity.raw && first!==quantity.raw+" "+description.raw)
      return fail("unmatched item")
    const band = rows[i]
    const hasInk = w => {
      let count=0
      for (let y=Math.max(w.y,band.start); y<Math.min(w.bottom,band.end+1); y++)
        for (let x=w.x; x<w.right; x++) if (gray[y*width+x]<160) count++
      return count>=size
    }
    if (band.start>bottom || band.end<top || band.end-band.start>size*1.8 ||
        words.some((w,j)=>!hasInk(w) ||
          (j && w.x<words[j-1].right-size*.25))) return fail("ambiguous alignment")
    if (i && (Math.abs(rate.right-evidence[0].rate)>size ||
              Math.abs(price.right-evidence[0].amount)>size)) return fail("unstable columns")
    if (header) {
      const label = header.words.find(w=>/^amount$/i.test(w.text))
      if (!label || rate.right>label.x+size || price.right<label.x-size)
        return fail("header conflict")
    }
    evidence.push({band,rate:rate.right,amount:price.right,words})
  }
  return {rows:evidence.length,reason:"aligned",evidence}
}
