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
