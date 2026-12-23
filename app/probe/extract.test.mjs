import test from "node:test"
import assert from "node:assert/strict"
import {extract} from "./extract.mjs"

test("orders rows and preserves contradictory printed evidence",()=>{
  const b=extract("bill",`Patient Demo 001 Encounter ID IP-001
Service from 2025-01-03 Service to 2025-01-01
3 Room 100.00 300.00
Test fee 2 50.00 100.00
Subtotal (INR) 400.00
Discount (INR) 5.00
Tax (INR) 1.00
Total (INR) 397.11
Page 1 of 1`)
  assert.equal(b.encounter_id.value,"IP-001")
  assert.equal(b.service_end.value,"2025-01-01")
  assert.deepEqual(b.items.map(i=>i.amount.value),[30000,10000])
  assert.equal(b.total.value,39711)
  assert.equal(b.tax.value,100)
})
test("missing and conflicting readings do not become numbers",()=>{
  const b=extract("bill","Tax 1.00\nTax 2.00\nTotal 2500\nService to 2025-02-30")
  assert.equal(b.tax.state,"ambiguous")
  assert.equal(b.total.value,null)
  assert.equal(b.service_end.value,null)
  assert.equal(b.discount.value,null)
  assert.equal(extract("bill","Continued on next page").total.state,"absent")
  assert.equal(extract("bill","Invoice (continued)").continuation,"continued")
  assert.equal(extract("bill","").type,"unknown")
})
test("separate references, medicines and printed IDs",()=>{
  const d=extract("discharge_summary","Referenced reports\nLAB-001")
  assert.equal(d.references[0].value,"LAB-001")
  assert.equal(extract("report","Patient A").report_id.value,null)
  const p=extract("prescription","5 mg Tab 2\nOther 10 mg 1")
  assert.deepEqual(p.medicines.map(r=>r.name.value),["Tab","Other"])
})
