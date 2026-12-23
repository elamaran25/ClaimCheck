// Only printed OCR tokens are evidence. Never copy IDs across fields.
const labels = {
  patient_name:"Patient", encounter_id:"Encounter ID", invoice_id:"Invoice no",
  invoice_date:"Invoice date", service_start:"Service from", service_end:"Service to",
  prescriber:"Prescriber", prescribed_on:"Issued on", admitted_on:"Admitted on",
  discharged_on:"Discharged on", report_id:"Report no", test_name:"Investigation",
  collected_on:"Collected on", reported_on:"Reported on",
  subtotal:"Subtotal", discount:"Discount", tax:"Tax", total:"Total"
}
const names = Object.fromEntries(Object.entries(labels).map(([k,v])=>[v.toLowerCase(),k]))
const marker = new RegExp("\\b("+Object.values(labels).join("|")+")\\b[.:]?\\s*(?:\\(INR\\))?\\s*", "gi")
const fields = {
  bill:["invoice_id","invoice_date","service_start","service_end","subtotal","discount","tax","total"],
  prescription:["prescribed_on","prescriber"], report:["report_id","test_name","collected_on","reported_on"],
  discharge_summary:["admitted_on","discharged_on"]
}
const uncertain = (raw=null,state="unreadable") => ({state,raw,value:null})
const read = (raw,value=raw) => ({state:"read",raw,value})
function money(raw) {
  if(!/^\d+\.\d{2}$/.test(raw)) return uncertain(raw)
  const value = Number(raw.replace(".",""))
  return Number.isSafeInteger(value) ? read(raw,value) : uncertain(raw)
}
function scalar(key,values) {
  if(!values?.length) return uncertain()
  if(values.length>1) return uncertain(null,"ambiguous")
  const [raw] = values
  if(["subtotal","discount","tax","total"].includes(key)) return money(raw)
  if(/(_on|_date|service_start|service_end)$/.test(key)) {
    const date = new Date(raw)
    if(!/^\d{4}-\d{2}-\d{2}$/.test(raw) || !Number.isFinite(+date) ||
       date.toISOString().slice(0,10)!==raw) return uncertain(raw)
  }
  return read(raw)
}

export function extract(type,text) {
  if(!Object.hasOwn(fields,type) || !text.trim()) return {type:"unknown",reason:"unreadable"}
  const lines = text.split(/\r?\n/).map(s=>s.trim().replace(/\s+/g," ")).filter(Boolean)
  const values = {}, items=[], medicines=[], references=[]
  const add = (key,v) => { if(v) (values[key] ??= []).push(v) }
  let pending=[], inRefs=false
  for(const line of lines) {
    const hospital = line.match(/^(.+?\bHospital)\b/i)
    if(hospital) { add("hospital",hospital[1]); continue }
    const matches = [...line.matchAll(marker)]
    if(matches.length) {
      pending=[]
      matches.forEach((m,i)=>{
        const key=names[m[1].toLowerCase()]
        const v=line.slice(m.index+m[0].length,matches[i+1]?.index).trim()
        if(v) add(key,v)
        else pending.push(key)
      })
      continue
    }
    if(/^Referenced reports/i.test(line)) { inRefs=true; continue }
    if(inRefs && /^LAB-\S+$/i.test(line)) { references.push(read(line)); continue }
    if(/SYNTHETIC SAMPLE|Continued on next page|\bQty\b/i.test(line)) continue
    const row = line.match(/^(.+?) (\d+(?:\.\d+)?) (\d+\.\d{2}) (\d+\.\d{2})$/)
    const reversed = line.match(/^(\d+(?:\.\d+)?) (.+?) (\d+\.\d{2}) (\d+\.\d{2})$/)
    if(type==="bill" && (row || reversed)) {
      const [,a,b,price,amount] = row || reversed
      items.push({description:read(row?a:b),quantity:read(row?b:a),
        unit_price:money(price),amount:money(amount)})
      continue
    }
    const drug=line.match(/^(.+?) (\d+(?:\.\d+)? (?:mg|ml|g)) (\d+)$/i)
    const swapped=line.match(/^(\d+(?:\.\d+)? (?:mg|ml|g)) (.+?) (\d+)$/i)
    if(type==="prescription" && (drug || swapped)) {
      const [,a,b,q]=drug || swapped
      medicines.push({name:read(drug?a:b),strength:read(drug?b:a),quantity:read(q)})
      continue
    }
    if(pending.length) {
      const cells=line.split(/ (?=IP-|INV-|LAB-|\d{4}-\d\d-\d\d\b)/)
      if(cells.length===pending.length) pending.forEach((key,i)=>add(key,cells[i]))
      pending=[]
    }
  }
  const continued=/\(continued\)/i.test(text)
  const first=/\bpage 1 of \d+/i.test(text)
  const result={type,continuation:continued && first?"unknown":continued?"continued":first?"first":"unknown"}
  for(const key of ["hospital","patient_name","encounter_id",...fields[type]]) {
    result[key]=scalar(key,values[key])
    if(type==="bill" && /continued on next page/i.test(text) && !values[key] &&
        ["subtotal","discount","tax","total"].includes(key)) result[key]=uncertain(null,"absent")
  }
  if(type==="bill") result.items=items
  if(type==="prescription") result.medicines=medicines
  if(type==="discharge_summary") result.references=references
  return result
}
