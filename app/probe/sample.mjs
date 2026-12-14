// One fictional encounter. Amounts are integer paise until printing.
export const items = [
  ["Room rent", 3, 325000], ["Nursing charges", 3, 65000],
  ["Consultation", 2, 110000], ["Laboratory", 1, 244500],
  ["Pharmacy", 1, 173550], ["Consumables", 1, 68500],
]
const money = n => (n / 100).toFixed(2)
const subtotal = items.reduce((sum, [, qty, rate]) => sum + qty * rate, 0)
const total = money(subtotal - 50000)
const common = [
  ["Patient", "Arovi Nivelle"], ["Hospital ID", "NV-004781"],
  ["Encounter", "IP-026318"], ["Invoice", "BL-827415"],
]
export const bill = [...common, ["Admitted", "08 Dec 2026"], ["Discharged", "11 Dec 2026"],
  ["Ward", "East 304"], ["Bill date", "11 Dec 2026"]]
export const totals = [["Subtotal", money(subtotal)], ["Discount", "500.00"], ["Net payable", total]]
export const receipt = [...common, ["Receipt", "RC-649731"], ["Paid on", "11 Dec 2026"],
  ["Payment mode", "UPI"], ["Transaction", "784209153681"], ["Amount paid", total], ["Balance", "0.00"]]
export const rows = items.map(([name, qty, rate]) => [name, String(qty), money(rate), money(rate * qty)])

// Parse whole-page OCR by printed labels and row numbers, never search for expected values.
export function score(text, isBill) {
  const lines = text.split(/\r?\n/).map(s => s.trim().replace(/\s+/g, " "))
  const cells = []
  function add(key, expected, actual = "") {
    cells.push({ key, expected, actual, hit: expected === actual })
  }
  function fields(pairs) {
    for (const [key, expected] of pairs) {
      const matches = lines.map(line => line.match(new RegExp("^" + key + "(?:\\s*[:=]\\s*|\\s+)(.+)$", "i"))).filter(Boolean)
      add(key, expected, matches.length === 1 ? matches[0][1] : "")
    }
  }
  fields(isBill ? bill : receipt)
  if (isBill) {
    rows.forEach((row, i) => {
      const matches = lines.filter(line => line.startsWith((i + 1) + " "))
      const parts = matches.length === 1 ? matches[0].split(" ").slice(1) : []
      const values = parts.length >= 4 ? [parts.slice(0, -3).join(" "), ...parts.slice(-3)] : []
      row.forEach((value, j) => add(`${i + 1} · ${["Item", "Qty", "Rate", "Amount"][j]}`, value, values[j]))
    })
    fields(totals)
  }
  return cells
}
