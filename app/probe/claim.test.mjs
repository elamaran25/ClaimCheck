import test from "node:test"
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {route,valid,findings} from "./claim.mjs"
import {fallback} from "./fallback.mjs"

const schema=JSON.parse(readFileSync(new URL("../../schemas/v1/page.schema.json",import.meta.url)))
const source=(id,type,text)=>({page_id:id,file_id:id,page_number:1,
  extraction:fallback(type,"Patient Demo Encounter ID IP-12345678\n"+text+"\nPage 1 of 1")})
const invoice=()=>source("a","bill",`Invoice no INV-123
Service from 2026-01-01 Service to 2026-01-02
Room 1 10.00 10.00
Subtotal 11.00
Discount 0.00
Tax 0.00
Total 11.00`)

test("require a unique opening heading",()=>{
  assert.equal(route("Sample Hospital INPATIENT INVOICE (continued)"),"bill")
  assert.equal(route("prescription\nLab Report"),"unknown")
  assert.equal(route("notes about a lab report"),"unknown")
  assert.equal(route("a\nb\nc\nd\ne\nPrescription"),"unknown")
})
test("schema rejects extra keys, invalid calendar dates, unknown states and unsafe amounts",()=>{
  assert.ok(valid(invoice(),schema))
  for (const change of [p=>p.extra=1,p=>p.extraction.tax.value=-1,
    p=>p.extraction.total.value=2**53,p=>p.extraction.service_end.value="2026-02-29",
    p=>p.extraction.patient_name.state="guess",p=>delete p.extraction.items]) {
    const p=invoice()
    change(p)
    assert.equal(valid(p,schema),false)
  }
})
test("exact paise evidence, incomplete rows and independent totals",()=>{
  const p=invoice()
  p.rows=1
  assert.deepEqual(findings([p]),[{rule:"bill_sum",target:"subtotal",inventory:[],
    evidence:[{page_id:"a",path:"items[0].amount"},{page_id:"a",path:"subtotal"}]}])
  p.rows=null
  p.extraction.total.value=1099
  assert.deepEqual(findings([p]).map(f=>f.target),["total","invoice_rows"])
  p.extraction.tax.state="unreadable"
  assert.deepEqual(findings([p]).map(f=>f.target),["tax","invoice_rows"])
  p.page_number=2
  assert.equal(findings([p])[0].target,"invoice")
})
test("missing reference requires coherent inventory and preserves exact links",()=>{
  const a=source("a","discharge_summary","Admitted on 2026-02-02 Discharged on 2026-02-03\nReferenced reports\nLAB-A")
  const b=source("b","report","Report no LAB-B\nCollected on 2026-01-02 Reported on 2026-01-01")
  const unknown=source("x","unknown","?")
  assert.deepEqual(findings([a])[0],{rule:"missing_paper",target:"LAB-A",
    evidence:[{page_id:"a",path:"references[0]"}],inventory:["a"]})
  assert.ok(findings([a,unknown]).every(f=>f.rule==="please_verify"))
  const issues=findings([a,b])
  assert.deepEqual(issues.map(f=>f.rule),["date_order","please_verify"])
  assert.deepEqual(issues[1].inventory,["a","b"])
  assert.equal(issues[1].evidence[1].page_id,"b")
})
test("similar identifiers stay uncertain",()=>{
  const a=source("a","prescription","Prescription")
  const b=source("b","prescription","Prescription")
  b.extraction.encounter_id.value="IP-12345679"
  assert.equal(findings([a,b])[0].rule,"please_verify")
  b.extraction.encounter_id.value="IP-ABCDEFGH"
  assert.equal(findings([a,b])[0].rule,"identity")
})
