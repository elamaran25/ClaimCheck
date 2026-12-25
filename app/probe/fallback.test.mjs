import test from "node:test"
import assert from "node:assert/strict"
import {fallback,invoiceRows} from "./fallback.mjs"

test("recover literal IDs on the same page only",()=>{
  const page=fallback("report","Laboratory report\nIP-0007\nLAB-0007")
  assert.equal(page.report_id.value,"LAB-0007")
  assert.equal(page.encounter_id.value,"IP-0007")
  assert.equal(fallback("report","IP-0007").report_id.value,null)
  assert.equal(fallback("report","Report no. LAB-AB 12").report_id.value,null)
  assert.equal(fallback("report","LAB-0007\nLAB-0008").report_id.state,"ambiguous")
  assert.equal(fallback("bill","").type,"unknown")
})
test("count aligned price bands across rules without counting a summary",()=>{
  const width=1000
  const pixels=new Uint8Array(width*1400).fill(255)
  for(let y=100;y<900;y++) pixels[720+y*width]=0
  for(const y of [250,310,370,450]) {
    for(let j=y;j<y+15;j++) {
      for(const x of [y===450?550:120,650,850]) pixels.fill(0,j*width+x,j*width+x+40)
    }
    pixels.fill(0,(y+20)*width,(y+21)*width)
  }
  assert.equal(invoiceRows(pixels,width),3)
  assert.equal(invoiceRows([],0),null)
})
