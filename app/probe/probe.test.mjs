import assert from "node:assert/strict"
import test from "node:test"
import { invoice, check } from "./fixtures.mjs"

test("fresh PDF carries the requested ID with valid cross references", async () => {
  const pdf = await invoice("012345").text()
  assert.ok(pdf.includes("(Invoice 012345)"))
  assert.notEqual(pdf, await invoice("654321").text())
  assert.throws(() => invoice("1234)5"))
  const offset = Number(pdf.match(/startxref\n(\d+)/)[1])
  assert.ok(pdf.startsWith("xref", offset))
  const rows = pdf.slice(offset).split("\n").slice(3, 8)
  rows.forEach((row, i) => assert.ok(pdf.startsWith(`${i + 1} 0 obj`, Number(row.slice(0, 10)))))
})

test("OCR check tolerates whitespace only", () => {
  const expected = "Receipt 123456"
  assert.equal(check("Receipt  123456\n", expected), "Receipt  123456")
  for (const bad of ["", "Receipt 123455", "Receipt 1234567", "123456"])
    assert.throws(() => check(bad, expected))
})

import { bill, receipt, rows, totals, score } from "./sample.mjs"

test("printed amounts reconcile in paise across both documents", () => {
  const paise = value => Number(value.replace(".", ""))
  const sum = rows.reduce((acc, [, qty, rate, amount]) => {
    assert.equal(Number(qty) * paise(rate), paise(amount))
    return acc + paise(amount)
  }, 0)
  assert.equal(sum, paise(totals[0][1]))
  assert.equal(sum - paise(totals[1][1]), paise(totals[2][1]))
  assert.equal(Object.fromEntries(receipt)["Amount paid"], totals[2][1])
})

test("whole-page parser scores rows once and penalises decimal loss and ambiguity", () => {
  const fields = pairs => pairs.map(([key, value]) => key + " : " + value)
  const input = [...fields(bill), ...rows.map((row, i) => [i+1, ...row].join(" ")), ...fields(totals)].join("\n")
  assert.equal(score(input, true).filter(c => c.hit).length, 35)
  assert.equal(score(fields(receipt).join("\n"), false).filter(c => c.hit).length, 10)
  assert.equal(score("", false).filter(c => c.hit).length, 0)
  const bad = input.replace("2445.00", "244500") + "\nInvoice : BL-827415"
  assert.deepEqual(score(bad, true).filter(c => !c.hit).map(c => c.key), ["Invoice", "4 · Rate"])
})
