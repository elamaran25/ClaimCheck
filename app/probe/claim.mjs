// Browser checks for confirmed synthetic encounters with complete source inventories.
const norm = s => s.normalize().trim().replace(/\s+/g," ")
const headings = {
  bill:"inpatient invoice|hospital bill", report:"laboratory report|lab report",
  prescription:"prescription", discharge_summary:"discharge summary"
}
export function route(text) {
  const lines=text.split("\n").map(norm).filter(Boolean).slice(0,5)
  const matches=Object.keys(headings).filter(k=>{
    const pattern=new RegExp("^(?:.+ hospital )?(?:"+headings[k]+")(?: \\(continued\\))?$","i")
    return lines.some(line=>pattern.test(line))
  })
  return matches.length===1 ? matches[0] : "unknown"
}

// Only the constructs used by the pinned v1 Page schema.
export function valid(page,schema) {
  function check(v,s) {
    if (s.$ref) return check(v,schema.$defs[s.$ref.split("/").at(-1)])
    if (s.oneOf) return s.oneOf.filter(t=>check(v,t)).length===1
    if (s.anyOf) return s.anyOf.some(t=>check(v,t))
    if (s.enum && !s.enum.includes(v) || s.const!==undefined && v!==s.const) return false
    switch (s.type) {
      case "object": return !!v && typeof v==="object" && !Array.isArray(v) &&
        s.required.every(k=>Object.hasOwn(v,k)) &&
        Object.keys(v).every(k=>Object.hasOwn(s.properties,k) && check(v[k],s.properties[k]))
      case "array": return Array.isArray(v) && v.every(item=>check(item,s.items))
      case "integer": return Number.isSafeInteger(v) && !(v<s.minimum || v>s.maximum)
      case "null": return v===null
      case "string": return typeof v==="string" && (!s.pattern || new RegExp(s.pattern).test(v)) &&
        (s.format!=="date" || (/^\d{4}-\d\d-\d\d$/.test(v) && !v.startsWith("0000") &&
          Number.isFinite(Date.parse(v)) && new Date(v).toISOString().startsWith(v)))
      default: return false
    }
  }
  return check(page,schema)
}

// SequenceMatcher's longest contiguous matches for short identifiers.
// Similarity can only downgrade an identity discrepancy to review.
function similar(a,b) {
  const x=Array.from(a), y=Array.from(b)
  if (x.length>100 || y.length>100) return true
  function count(lo,hi,left,right) {
    let size=0,start=0,other=0
    for (let i=lo;i<hi;i++) for (let j=left;j<right;j++) {
      let n=0
      while (i+n<hi && j+n<right && x[i+n]===y[j+n]) n++
      if (n>size) { size=n; start=i; other=j }
    }
    return size ? size+count(lo,start,left,other)+count(start+size,hi,other+size,right) : 0
  }
  return 2*count(0,x.length,0,y.length)>=.75*(x.length+y.length)
}

const dates={bill:["service_start","service_end"], report:["collected_on","reported_on"],
  discharge_summary:["admitted_on","discharged_on"]}
const summary=["subtotal","discount","tax","total"]
const link=(p,path)=>({page_id:p.page_id,path})
const read=f=>f.state==="read"

export function findings(pages) {
  const inventory=pages.map(p=>p.page_id)
  const out=[]
  function emit(rule,target,evidence) {
    if (evidence.length) out.push({rule,target,evidence,inventory:rule==="missing_paper"?inventory:[]})
  }
  const verify=(target,links)=>emit("please_verify",target,links)
  const known=pages.filter(p=>p.extraction.type!=="unknown")
  verify("document_type",pages.filter(p=>p.extraction.type==="unknown").map(p=>link(p,"type")))
  for (const key of ["patient_name","encounter_id"]) {
    const reads=known.filter(p=>read(p.extraction[key]))
    verify(key,known.filter(p=>!read(p.extraction[key]) && p.extraction[key].state!=="absent").map(p=>link(p,key)))
    const values=[...new Set(reads.map(p=>norm(p.extraction[key].value)))].sort()
    if (values.length>1) {
      const close=values.every((a,i)=>values.slice(i+1).every(b=>similar(a,b)))
      emit(close?"please_verify":"identity",key,reads.map(p=>link(p,key)))
    }
  }
  const refs=new Map(), reports=[], bills=[], files=new Map(), invalidRefs=[]
  const dateGroups=new Map()
  for (const p of known) {
    const e=p.extraction
    if (!files.has(p.file_id)) files.set(p.file_id,[])
    files.get(p.file_id).push(p)
    if (dates[e.type]) {
      const [a,b]=dates[e.type].map(k=>e[k])
      const rule=read(a)&&read(b) ? (a.value>b.value?"date_order":null) :
        (a.state==="absent"&&b.state==="absent"?null:"please_verify")
      if (rule) {
        const key=rule+"/"+e.type
        if (!dateGroups.has(key)) dateGroups.set(key,[])
        dateGroups.get(key).push(...dates[e.type].map(k=>link(p,k)))
      }
    }
    if (e.type==="bill") bills.push(p)
    if (e.type==="report") reports.push(p)
    if (e.type==="discharge_summary") e.references.forEach((f,i)=>{
      const l=link(p,"references["+i+"]")
      if (!read(f) || !/^LAB-[a-z0-9]+$/i.test(norm(f.value))) invalidRefs.push(l)
      else {
        const id=norm(f.value)
        if (!refs.has(id)) refs.set(id,[])
        refs.get(id).push(l)
      }
    })
  }
  for (const [key,links] of dateGroups) emit(...key.split("/"),links)
  verify("report_reference",invalidRefs)
  const coherent=known.length===pages.length && [...files.values()].every(group=>
    group.sort((a,b)=>a.page_number-b.page_number).every((p,i)=>p.page_number===i+1 &&
      p.extraction.type===group[0].extraction.type && p.extraction.continuation===(i?"continued":"first")))
  for (const [id,links] of refs) {
    const matches=reports.filter(p=>read(p.extraction.report_id)&&norm(p.extraction.report_id.value)===id)
    if (matches.length===1) continue
    const unresolved=reports.filter(p=>!read(p.extraction.report_id))
    if (matches.length || unresolved.length || !coherent)
      verify(id,links.concat([...matches,...unresolved].map(p=>link(p,"report_id"))))
    else if (reports.length) {
      verify(id,links.concat(reports.map(p=>link(p,"report_id"))))
      out.at(-1).inventory=inventory
    } else emit("missing_paper",id,links)
  }
  if (!bills.length) return out
  bills.sort((a,b)=>a.page_number-b.page_number)
  const last=bills.at(-1), e=last.extraction
  const incomplete=bills.filter(p=>!p.rows || p.rows!==p.extraction.items.length)
  const ids=bills.map(p=>p.extraction.invoice_id)
  if (!coherent || bills.some(p=>p.file_id!==last.file_id || !p.extraction.items.length) ||
      bills.slice(0,-1).some(p=>summary.some(k=>p.extraction[k].state!=="absent")) ||
      ids.some(f=>!read(f)&&f.state!=="absent") || new Set(ids.filter(read).map(f=>norm(f.value))).size>1)
    verify("invoice",bills.map(p=>link(p,"invoice_id")))
  else {
    const amounts=bills.flatMap(p=>p.extraction.items.map((item,i)=>
      ({field:item.amount,source:link(p,"items["+i+"].amount")})))
    const gaps=amounts.filter(a=>!read(a.field))
    if (gaps.length) verify("line_amount",gaps.map(a=>a.source))
    else if (!incomplete.length && read(e.subtotal) &&
      amounts.reduce((sum,a)=>sum+BigInt(a.field.value),0n)!==BigInt(e.subtotal.value))
      emit("bill_sum","subtotal",amounts.map(a=>a.source).concat(link(last,"subtotal")))
    const missing=summary.filter(k=>!read(e[k]))
    for (const key of missing) verify(key,[link(last,key)])
    if (!missing.length) {
      const [subtotal,discount,tax,total]=summary.map(k=>BigInt(e[k].value))
      if (subtotal-discount+tax!==total) emit("bill_sum","total",summary.map(k=>link(last,k)))
    }
  }
  verify("invoice_rows",incomplete.map(p=>link(p,"items")))
  return out
}
