const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle, ShadingType,
  PageOrientation, HeightRule, VerticalAlign } = require("docx");
const FONT = "Arial";
const line = { style: BorderStyle.SINGLE, size: 6, color: "000000" };
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const B = { top: line, bottom: line, left: line, right: line };
const N = { top: none, bottom: none, left: none, right: none };
const UL = { top: none, left: none, right: none, bottom: { style: BorderStyle.SINGLE, size: 6, color: "000000" } };
const run = (t, o = {}) => new TextRun({ text: t, font: FONT, size: o.size || 18, bold: o.bold, ...o });
const para = (t, o = {}) => new Paragraph({ alignment: o.align || AlignmentType.LEFT, spacing: { before: 0, after: 0 }, children: t === "" ? [] : [run(t, o)] });
const cell = (w, t, o = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders: o.borders || B, columnSpan: o.span, verticalAlign: VerticalAlign.CENTER,
  shading: o.fill ? { type: ShadingType.CLEAR, fill: o.fill, color: "auto" } : undefined,
  margins: { top: 20, bottom: 20, left: 70, right: 70 },
  children: [para(t, { align: o.align, bold: o.bold, size: o.size })],
});
const row = (cells, h) => new TableRow({ height: h ? { value: h, rule: HeightRule.ATLEAST } : undefined, cantSplit: true, children: cells });
const tbl = (widths, rows, o = {}) => new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths, rows, alignment: o.align });
const gap = (n = 60) => new Paragraph({ spacing: { before: 0, after: n }, children: [run("", { size: 4 })] });
const W = 15380, C = AlignmentType.CENTER;

// ---- header ----
const header = tbl([W], [
  row([cell(W, "GOVT TECHNICAL & VOCATIONAL CENTER KTS HARIPUR", { align: C, bold: true, size: 32, fill: "D9D9D9" })], 620),
  row([cell(W, "SPORT GALA 2026", { align: C, bold: true, size: 24 })], 380),
]);
const teams = tbl([5200, 4200, 700, 5280], [
  row([cell(5200, "GVTC KTS HARIPUR SPORT GALA 2026", { align: C, bold: true, size: 16, borders: N }), cell(4200, "", { borders: UL }), cell(700, "VS", { align: C, bold: true, size: 16, borders: N }), cell(5280, "", { borders: UL })], 340),
  row([cell(5200, "BATTING TEAM:", { align: AlignmentType.RIGHT, bold: true, size: 16, borders: N }), cell(4200, "", { borders: UL }), cell(5980, "", { span: 2, borders: N })], 320),
]);
// ---- batsman ----
const bw = [2700, 6300, 2400, 3980];
const bats = tbl(bw, [
  row([cell(bw[0], "BATSMAN", { align: C, size: 16 }), cell(bw[1], "RUNS", { align: C, size: 16 }), cell(bw[2], "TOTAL RUNS", { align: C, size: 16 }), cell(bw[3], "IN  /  OUT", { align: C, size: 16 })], 280),
  ...Array.from({ length: 10 }, () => row(bw.map((w) => cell(w, "")), 262)),
]);
const extra = tbl([1900, 13480], [row([cell(1900, "EXTRA RUNS =", { size: 16, bold: true }), cell(13480, "")], 300)]);
// ---- bowlers ----
const ow = [2600, 760, 760, 760, 760, 760, 760, 1000];
const bowl = tbl(ow, [
  row([cell(ow[0], "BOWLER", { align: C, size: 16 }), ...[1, 2, 3, 4, 5, 6].map((n, i) => cell(ow[i + 1], String(n), { align: C, size: 16 })), cell(ow[7], "SCORE", { align: C, size: 16 })], 280),
  ...Array.from({ length: 7 }, () => row(ow.map((w) => cell(w, "")), 262)),
], { align: C });
// ---- ball counter 1..100 (+101..104) ----
const cw = 769, nums = (a) => Array.from({ length: 20 }, (_, i) => cell(cw, String(a + i), { align: C, size: 14 }));
const grid = tbl(Array(20).fill(cw), [0, 1, 2, 3, 4].map((r) => row(nums(r * 20 + 1), 250)));
const bl = (n) => Array.from({ length: n }, () => cell(cw, "", { borders: N }));
const nm = (t) => cell(cw, t, { align: C, size: 14 });
const grid2 = tbl(Array(20).fill(cw), [
  row([...bl(9), nm("101"), nm("102"), ...bl(4), cell(cw * 2, "TARGET", { span: 2, align: AlignmentType.RIGHT, bold: true, size: 16, borders: N }), cell(cw * 3, "", { span: 3, borders: B })], 230),
  row([...bl(9), nm("103"), nm("104"), ...bl(9)], 230),
]);
const target = tbl([W], [row([cell(W, "", { borders: N })], 10)]);
const tgt = tbl([7690, 1500, 2200, 3990], [row([cell(7690, "", { borders: N }), cell(1500, "TARGET", { align: AlignmentType.RIGHT, size: 16, bold: true, borders: N }), cell(2200, "", { borders: B }), cell(3990, "", { borders: N })], 330)]);
// ---- umpire signs ----
const um = tbl([7690, 7690], [row([
  new TableCell({ width: { size: 7690, type: WidthType.DXA }, borders: B, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ spacing: { before: 380, after: 0 }, children: [run("UMPIRE SIGN ", { size: 16, bold: true }), run("______________________________", { size: 16 })] })] }),
  new TableCell({ width: { size: 7690, type: WidthType.DXA }, borders: B, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ spacing: { before: 380, after: 0 }, children: [run("UMPIRE SIGN ", { size: 16, bold: true }), run("______________________________", { size: 16 })] })] }),
], 760)]);
const doc = new Document({
  creator: "", title: "Sport Gala 2026 scoresheet",
  styles: { default: { document: { run: { font: FONT, size: 18 } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 500, bottom: 400, left: 700, right: 700 } } },
    children: [header, gap(), teams, gap(), bats, extra, gap(80), bowl, gap(80), grid, grid2, gap(60), um],
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync("Sport-Gala-2026-Scoresheet.docx", b); console.log("ok"); });
