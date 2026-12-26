import {clean} from "./clean.mjs"
import {fallback} from "./fallback.mjs"
import {inspectRows} from "./rows.mjs"
import {route,valid,findings} from "./claim.mjs"

const el=id=>document.getElementById(id)
const now=()=>performance.now()
const status=s=>{ el("status").textContent=s }
const get=async url=>{
  const response=await fetch(url)
  if (!response.ok) throw Error("Local asset unavailable")
  return response
}
const post=async body=>{
  const res=await fetch("/result",{method:"POST",body:JSON.stringify(body)})
  if (!res.ok) throw Error("Result rejected")
}
const image=id=>"/image/"+(plan.aliases[id]??id)+"#"+id
let schema, plan, worker, generation=0
function clearView() {
  el("result").replaceChildren()
  el("page").removeAttribute("src")
  el("page").hidden=true
}
function reset() {
  generation++
  worker?.terminate()
  worker=null
  clearView()
  status("Ready for a new review")
}
function show(pages,issues) {
  clearView()
  const container=el("result")
  function label(text) {
    const line=document.createElement("p")
    line.textContent=text
    container.append(line)
  }
  function button(id,path) {
    const index=pages.findIndex(p=>p.page_id===id)
    if (index<0) throw Error("Unknown source")
    const b=document.createElement("button")
    b.textContent="Page "+(index+1)+" · "+path
    b.onclick=()=>{
      el("page").src=image(id)
      el("page").hidden=false
    }
    container.append(b)
    return b
  }
  label("Source inventory")
  for (const p of pages) button(p.page_id,p.extraction.type)
  if (!issues.length) label("No discrepancies detected in the supported checks.")
  for (const issue of issues) {
    label(issue.rule.replaceAll("_"," ")+" · "+issue.target)
    for (const l of issue.evidence) {
      const reason=issue.target==="invoice_rows"?pages.find(p=>p.page_id===l.page_id).reason:""
      button(l.page_id,l.path+(reason?" · "+reason:""))
    }
    for (const id of issue.inventory) button(id,"inventory")
  }
}
async function deadline(promise,ms=60000) {
  let timer
  try {
    return await Promise.race([promise,new Promise((_,reject)=>{
      timer=setTimeout(()=>reject(Error("Timed out")),ms)
    })])
  } finally {clearTimeout(timer)}
}
async function startWorker(token) {
  const w=await Tesseract.createWorker("eng",1,{
    workerPath:location.origin+"/worker.min.js",workerBlobURL:false,
    corePath:location.origin,langPath:location.origin,cacheMethod:"none"
  })
  if (token!==generation) {await w.terminate(); throw Error("Cancelled")}
  worker=w
  await w.setParameters({tessedit_pageseg_mode:"6"})
}
async function decode(blob) {
  if (blob.size>2*1024*1024) throw Error("File too large")
  const bitmap=await createImageBitmap(blob)
  const canvas=document.createElement("canvas")
  try {
    if (bitmap.width*bitmap.height>3000000) throw Error("Page too large")
    const width=canvas.width=bitmap.width, height=canvas.height=bitmap.height
    const ctx=canvas.getContext("2d")
    ctx.drawImage(bitmap,0,0)
    const data=ctx.getImageData(0,0,width,height).data
    const gray=new Uint8Array(width*height)
    for(let i=0;i<gray.length;i++) gray[i]=Math.round(.299*data[4*i]+.587*data[4*i+1]+.114*data[4*i+2])
    return {gray,width}
  } finally {bitmap.close(); canvas.width=0}
}
function parse(type,text,tsv,{gray,width}) {
  const extraction=fallback(type,text)
  const check=type==="bill"?inspectRows(extraction,text,tsv,gray,width):{}
  return {extraction,rows:check.rows??null,reason:check.reason??"",text}
}
async function processPage(job,token,compare) {
  const begin=now()
  const blob=await (await get(image(job.id))).blob()
  const hash=await crypto.subtle.digest("SHA-256",await blob.arrayBuffer())
  if (new Uint8Array(hash).toHex()!==job.sha) throw Error("Image mismatch")
  const pixels=await decode(blob)
  const canvas=await clean(blob)
  const ready=now()
  if (token!==generation) throw Error("Cancelled")
  const {data}=await worker.recognize(canvas,{},{text:true,tsv:true})
  canvas.width=0
  const recognized=now()
  const live=parse(route(data.text),data.text,data.tsv,pixels)
  const result={live,decode:ready-begin,ocr:recognized-ready,checks:now()-recognized}
  if (compare) {
    result.fixed=parse(job.type,data.text,data.tsv,pixels)
    const archived=await (await get("/archive/"+job.id)).json()
    const gray=archived.gray?Uint8Array.fromBase64(archived.gray):null
    result.replay=parse(job.type,archived.text,archived.tsv,{gray,width:pixels.width})
    if (gray) {
      if (gray.length!==pixels.gray.length) throw Error("Pixel dimensions changed")
      const canvasResult=parse(job.type,archived.text,archived.tsv,pixels)
      result.pixelDecision=canvasResult.rows!==result.replay.rows || canvasResult.reason!==result.replay.reason
      result.pixelDifference=gray.some((v,i)=>v!==pixels.gray[i])
    }
  }
  return {...result,elapsed:now()-begin}
}
function review(sources,outputs,mode) {
  const pages=sources.map(source=>{
    const r=outputs[plan.aliases[source.page_id]][mode]
    const page={...source,extraction:r.extraction}
    if (!valid(page,schema)) throw Error("Invalid page output")
    const result={...page,rows:r.rows,reason:r.reason}
    if (page.extraction.type==="bill") {
      const matches=[...r.text.matchAll(/\bPage\s+(\d+)\s+of\s+(\d+)\b/gi)]
      const count=sources.filter(p=>p.file_id===source.file_id).length
      if (matches.length!==1 || +matches[0][1]!==source.page_number || +matches[0][2]!==count)
        Object.assign(result,{rows:null,reason:"uncertain pagination"})
    }
    return result
  })
  return {pages,issues:findings(pages)}
}
async function run(auto,init=startWorker) {
  reset()
  const token=generation, begin=now()
  const claims=auto?plan.claims:[plan.claims[el("choice").selectedIndex]]
  const wanted=new Set(claims.flatMap(c=>c.pages.map(p=>plan.aliases[p.page_id])))
  const outputs={}, decisions={}
  let current="OCR worker"
  try {
    status("Starting local OCR…")
    await deadline(init(token))
    const startup=now()-begin
    for (const job of plan.jobs) {
      if (!auto && !wanted.has(job.id)) continue
      if (token!==generation) return
      current=job.id
      status("Reading page "+(Object.keys(outputs).length+1))
      outputs[job.id]=await deadline(processPage(job,token,auto&&!job.level))
      if (token!==generation) return
      if (auto) await post({id:job.id,output:outputs[job.id]})
    }
    if (token!==generation) return
    const checking=now()
    let links=0
    for (const c of claims) {
      current=c.id
      const modes=decisions[c.id]={}
      for (const mode of auto?["replay","fixed","live"]:["live"]) {
        const {pages,issues}=review(c.pages,outputs,mode)
        modes[mode]={issues,rows:pages.map(p=>p.rows)}
        if (mode==="live") {
          show(pages,issues)
          if (auto) {
            const ids=pages.map(p=>p.page_id).concat(issues.flatMap(f=>f.evidence.map(l=>l.page_id).concat(f.inventory)))
            const buttons=el("result").querySelectorAll("button")
            if (buttons.length!==ids.length) throw Error("Missing links")
            buttons.forEach((b,i)=>{
              b.click()
              if (el("page").getAttribute("src")!==image(ids[i])) throw Error("Wrong page")
              links++
            })
          }
        }
      }
    }
    const elapsed=now()-begin
    status("Review complete")
    if (auto) {
      const external=performance.getEntriesByType("resource").filter(e=>new URL(e.name).origin!==location.origin)
      await post({decisions,startup,elapsed,links,claimMs:now()-checking,external:external.length,
        heap:performance.memory?.usedJSHeapSize??null,browser:navigator.userAgent})
    }
  } catch (e) {
    if (token!==generation) return
    reset()
    status("Review incomplete · "+current+" · "+e.message)
    if (auto) await post({fatal:el("status").textContent})
  } finally {
    if (token===generation) {worker?.terminate(); worker=null}
  }
}

async function smoke() {
  for (const blob of [new Blob(["broken"]),new Blob([new Uint8Array(2097153)])]) {
    if (await decode(blob).then(()=>true,()=>false)) throw Error("Accepted malformed input")
  }
  if (await deadline(new Promise(()=>{}),5).then(()=>true,()=>false)) throw Error("Timeout ignored")
  if (await get("/missing-worker.js").then(()=>true,()=>false)) throw Error("Unexpected asset")
  show([], [{rule:"please_verify",target:"<img src=x>",evidence:[],inventory:[]}])
  if (el("result").querySelector("img")) throw Error("Markup executed")
  reset()
  if (el("result").childElementCount || el("page").hasAttribute("src")) throw Error("Reset failed")
}
async function interactiveSmoke() {
  await run(false,()=>get("/missing-worker.js"))
  if (!el("status").textContent.startsWith("Review incomplete")) throw Error("Missing asset ignored")
  const pending=run(false)
  el("stop").click()
  await pending
  if (el("status").textContent!=="Ready for a new review" || worker) throw Error("Cancel failed")
  await run(false)
  const first=el("result").querySelector("button")
  if (!first) throw Error("No interactive source")
  first.click()
  await deadline(el("page").decode())
  el("choice").selectedIndex=1
  el("choice").dispatchEvent(new Event("change"))
  if (el("page").hasAttribute("src") || el("result").childElementCount) throw Error("Stale image")
  location.hash="reloaded"
  location.reload()
}
try {
  performance.setResourceTimingBufferSize(5000)
  schema=await (await get("/schema")).json()
  plan=await (await get("/plan")).json()
  for (const [i,c] of plan.claims.entries()) el("choice").add(new Option("Claim "+(i+1),c.id))
  el("choice").onchange=el("stop").onclick=reset
  el("start").onclick=()=>run(false)
  reset()
  if (plan.auto) {
    await smoke()
    if (plan.jobs.some(j=>j.level) && !location.hash) await interactiveSmoke()
    else await run(true)
  }
} catch(e) {await post({fatal:String(e)})}
