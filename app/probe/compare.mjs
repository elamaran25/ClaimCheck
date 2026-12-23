import {extract} from "./extract.mjs"

// Remove narrow rules only. Leave solid banners and masks intact.
async function clean(blob) {
  const bitmap = await createImageBitmap(blob)
  const canvas = document.createElement("canvas")
  const w = canvas.width = bitmap.width, h = canvas.height = bitmap.height
  const ctx = canvas.getContext("2d")
  ctx.drawImage(bitmap,0,0)
  bitmap.close()
  const frame = ctx.getImageData(0,0,w,h)
  const data = frame.data
  const dark = i => data[i*4+1] < 200
  function sweep(rows,cols,stride,step) {
    for(let r=4;r<rows-4;r++) {
      let start=0
      for(let c=0;c<=cols;c++) {
        const i=r*stride+c*step
        if(c<cols && dark(i)) continue
        if(c-start>65) {
          for(let k=start;k<c;k++) {
            const j=r*stride+k*step
            if(!dark(j-4*stride) && !dark(j+4*stride)) data.fill(255,j*4,j*4+3)
          }
        }
        start=c+1
      }
    }
  }
  sweep(h,w,w,1)
  sweep(w,h,1,w)
  ctx.putImageData(frame,0,0)
  return canvas
}

async function post(value) {
  const response = await fetch("/result", {method:"POST", body:JSON.stringify(value)})
  if (!response.ok) throw Error("Result rejected")
}

async function run() {
  const start = performance.now()
  const worker = await Tesseract.createWorker("eng", 1, {
    workerPath: location.origin + "/worker.min.js", workerBlobURL: false,
    corePath: location.origin, langPath: location.origin, cacheMethod: "none"
  })
  await worker.setParameters({tessedit_pageseg_mode:"6"})
  await post({browser:navigator.userAgent, loadMs:performance.now()-start})
  for (const {id, type} of await (await fetch("/jobs")).json()) {
    const begin = performance.now()
    const blob = await (await fetch("/image/"+id)).blob()
    const sha = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", await blob.arrayBuffer())),
      n=>n.toString(16).padStart(2,"0")).join("")
    let text = "", raw = "", error = null, timer
    try {
      const result = await Promise.race([worker.recognize(await clean(blob)),
        new Promise((_, reject)=>{timer=setTimeout(()=>reject(Error("timeout")),60000)})])
      text = result.data.text
      raw = JSON.stringify(extract(type, text))
    } catch (e) {
      error = e.message
      if (error === "timeout") raw = null
    } finally { clearTimeout(timer) }
    await post({id,sha,text,raw,error,seconds:(performance.now()-begin)/1000})
  }
  await worker.terminate()
}
run().catch(e=>post({fatal:String(e)}))
