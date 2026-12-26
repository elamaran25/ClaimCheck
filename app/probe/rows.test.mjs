import {test} from "node:test"
import assert from "node:assert/strict"
import {fallback} from "./fallback.mjs"
import {inspectRows} from "./rows.mjs"

function invoice({scale=1,offset=10,reverse=false,grid=false,extra=[],header=true,
                  end=true,blank=false,duplicate=false,wrapped=false,shift=0,
                  repeated=false,shaded=false}={}) {
  const width=400*scale, gray=new Uint8Array(width*300*scale).fill(255)
  const text=[], tsv=[]
  function draw(x,y,w,h) {
    for (let j=y*scale;j<(y+h)*scale;j++) gray.fill(0,j*width+x*scale,j*width+(x+w)*scale)
  }
  function line(y,cells) {
    text.push(cells.map(c=>c[0]).join(" "))
    for (const [i,[word,x]] of cells.entries()) {
      tsv.push([5,1,1,1,text.length,i+1,(x+offset)*scale,y*scale,20*scale,10*scale,99,word].join("\t"))
      if (!(blank && y===90 && x===290)) draw(x+offset,y,20,10)
    }
  }
  const labels=[["Qty",0],["Service",60],["Rate",190],["Amount",290]]
  if (header) line(20,labels)
  if (repeated) line(35,labels)
  if (shaded) draw(0,30,360,10)
  for (const y of [50,90]) {
    const desc=wrapped?"Supplies":"Room"
    const parts=reverse?[["1",0],[desc,60]]:[[desc,0],["1",60]]
    line(duplicate?50:y,[...parts,["2.00",190],["2.00",290+(y===90?shift:0)]])
  }
  if (wrapped) line(110,[["more",60]])
  for (const y of extra) draw(offset,y,280,10)
  if (grid) {
    draw(0,70,360,1)
    for (const x of [0,130,260,370]) draw(x,10,1,125)
  }
  if (end) line(140,[["Subtotal",160],["4.00",290]])
  line(180,[["Footer",0],["2.00",290]])
  const raw=text.join("\n")
  return [fallback("bill",raw),raw,tsv.join("\n"),gray,width]
}

test("shifted, scaled and ruled rows preserve order and identical items",()=>{
  for (const options of [{},{shaded:true},{scale:2,offset:45,grid:true,reverse:true}]) {
    const result=inspectRows(...invoice(options))
    assert.equal(result.rows,2)
    assert.ok(result.evidence[0].band.end<result.evidence[1].band.start)
  }
})

test("unexplained ink, text, columns or duplicate positions require review",()=>{
  for (const options of [{repeated:true},{extra:[70]},{duplicate:true},{wrapped:true},{end:false},
                         {header:false},{blank:true},{shift:40},{extra:[60,70,80]}])
    assert.equal(inspectRows(...invoice(options)).rows,null,JSON.stringify(options))
})

test("reject stale or missing boxes, conflicting readings and totals alone",()=>{
  for (const tsv of ["",null,"5\t1"]) {
    const args=invoice()
    args[2]=tsv
    assert.equal(inspectRows(...args).rows,null)
  }
  const args=invoice()
  args[0].items[1].amount.raw="3.00"
  assert.equal(inspectRows(...args).rows,null)
  args[0].items=[]
  assert.equal(inspectRows(...args).rows,null)
})

test("equal counts cannot excuse a duplicated item replacing a different row",()=>{
  const args=invoice()
  args[2]=args[2].replace("Room","Test")
  args[1]=args[1].replace("Room","Test")
  assert.equal(inspectRows(...args).rows,null)
})
