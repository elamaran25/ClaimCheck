// ASCII only so string indices are byte offsets.
export function invoice(code) {
  if (!/^\d{6}$/.test(code)) throw Error("Expected six digits")
  const stream = `BT /F1 32 Tf 60 640 Td (Invoice ${code}) Tj ET\n`
  const objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 800] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    `<< /Length ${stream.length} >>\nstream\n${stream}endstream`,
  ]
  let pdf = "%PDF-1.4\n"
  let table = "xref\n0 6\n0000000000 65535 f \n"
  objects.forEach((obj, i) => {
    table += String(pdf.length).padStart(10, "0") + " 00000 n \n"
    pdf += `${i + 1} 0 obj\n${obj}\nendobj\n`
  })
  return new File([pdf, table, `trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${pdf.length}\n%%EOF\n`],
    "invoice.pdf", { type: "application/pdf" })
}

export function check(text, expected) {
  if (text.trim().replace(/\s+/g, " ") !== expected) throw Error("Text mismatch: " + text)
  return text.trim()
}
