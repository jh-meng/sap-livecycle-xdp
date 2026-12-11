---
name: sap-livecycle-xdp
description: >-
  Use when creating, editing, migrating, debugging, or validating Adobe LiveCycle
  Designer / AEM Forms / SAP Adobe Forms templates (.xdp / XFA), Excel-to-XDP
  report specifications (帳票レイアウト), thermal/kanban barcode labels, or XFA
  FormCalc and JavaScript pagination/calculation scripts.
---

# SAP Adobe LiveCycle XDP Template Engineering

Build and modify production-ready Adobe LiveCycle Designer 11.0 (XFA 3.3) `.xdp` templates for SAP ADS / BTP Forms without requiring a GUI round-trip for scaffolding, layout math, bindings, or scripting.

## When to Use

- Creating a new `.xdp` template from an Excel spec (`帳票レイアウト`), mockup, or field list
- Cloning/adapting an existing `.xdp` template to a new report, kanban card, or thermal label
- Adding pagination, group breaks, fixed-row breaks, row counts, barcodes/QR codes, or dynamic headers/footers
- Debugging XFA data binding, blank trailing pages, border glitches, or FormCalc/JavaScript errors

Do NOT use for standard AcroForm / static PDF generation (use the `pdf` skill instead).

## Step 1: Choose Layout Archetype

Match the target form to one of the 5 standard archetypes in [references/archetypes.md](./references/archetypes.md):

| Archetype | Typical Use | Paper / Layout | Binding Pattern |
|---|---|---|---|
| **1. Paginated List Report** | 单价确认表、出荷实绩、拣货单 (`TMM_RE010`, `TAM_MM007`, `RE003`, `REP03/04/06`) | A4 Portrait (`203.2mm`) or Landscape (`288.9mm`), `layout="tb"` | `PAGE1` (`$.PrintData[*]` or `$.result[*]`) → `table` (`hhead` TH + `iitem` `$.results[*]`/`$.items[*]` + `footer` TF) + `<overflow leader="hhead"/>` |
| **2. Multi-Level Master-Detail** | 部品注文书、盘点清册 (`TMM_RE001`, `RE001/002`, `REP13/14`) | A4 Portrait/Landscape or Letter (`612pt×792pt`), `layout="tb"` | `$.results[*]` → `$.mats[*]` / `$.items[*]` / `$.list[*]`, optional `Mod` fixed-rows break |
| **3. Multi-Up Kanban / Card Grid** | 纳品指示传票、看板卡 (`TMM_RE002/004/005/006/007/008`, `RE015`) | A4 Portrait (`2×3`) or Landscape (`2×3` / `3×3`), `layout="lr-tb"` | `$.PrintData[*]` → card subform `$.results[*]` with fixed `w`/`h` |
| **4. Thermal / Barcode Label** | UPN/库位/箱贴 (`REP01/02/07/08/10/11/12/17`) | `stock="custom"` (`85×36`, `85×35`, `80×60`, `70×50`, `65×20mm`), positioned | Card subform `$.results[*]` with `QRCode` / `code128` |
| **5. Master-Page Header Report** | 固定页眉+明细流 (`REP04_PICKLIST`, `REP05_IPC`, `RE007`) | Header inside `<pageArea>`, `contentArea` starts below header | Master Page fields synced from body via `xfa.layout.pageContent(...)` |

## Step 2: Inspect Excel Spec Accurately (When Converting from `.xlsx`)

Excel Japanese grid specs ("方眼紙") use grouped `<col min="..." max="..." width="..."/>` XML entries that `openpyxl`'s `column_dimensions[letter].width` can misreport. Always read `<cols>` from `xl/worksheets/sheet*.xml` directly (or inspect merged cell spans against true XML column widths) to compute real column proportions. Also extract `xl/drawings/drawing*.xml` for callout notes (paper size, PDF split rules, pagination keys).

## Step 3: Core XFA Rules & Conventions

1. **Envelope & Boilerplate**: Use XFA Template `3.3` (`http://www.xfa.org/schema/xfa-template/3.3/`), `<?formServer defaultPDFRenderFormat acrobat10.0dynamic?>`, `locale="zh_CN"`, `<config>` with `<psMap>`, `<localeSet>`, and `<x:xmpmeta>` with a fresh UUID. **Never copy `<?renderCache.*?>` processing instructions** from other templates (stale glyph subsets corrupt CJK characters).
2. **Fonts & `psMap`**: Default to `Meiryo UI` (Japanese/Chinese forms, 9pt body, 12–16pt title), `Arial` (alphanumeric/legacy), `Courier New` (1D barcodes). Always map non-built-in fonts (`Meiryo UI`, `宋体`, `等线`) in `<config><psMap>`.
3. **Explicit `<bind match="none"/>`**: Put `<bind match="none"/>` on EVERY layout-only container (`hhead`, `Subform1`, `Table1`, `Row1`, `footer`) and calculated field (`CurrentDate`, `GroupRowCount`, page numbers) to prevent accidental implicit name collisions with incoming XML tags.
4. **Exact Flush Geometry**:
   - Sum of `columnWidths` in every nested `layout="table"` MUST equal its parent `contentArea` width (e.g., `203.2mm` for A4 portrait, `288.9mm`–`292.1mm` for A4 landscape).
   - Inside `hhead`, set inner subform `h` = `Table1.y + Table1.Row1.h` so `iitem` attaches with zero vertical gap.
   - Use `minH` + `<textEdit multiLine="1"/>` on variable-length text cells (company/material names) so rows expand uniformly.
5. **Stacked Table Borders**: Give `hhead` table cells all 4 edges (`thickness="0.1778mm"`), and give `iitem` & `footer` table cells `top=hidden, right/bottom/left=0.1778mm` so stacked tables never produce double-thick horizontal borders.
6. **Pagination Without Blank Last Page**: Every `breakAfter` MUST guard against the final instance (`instanceManager.count ne instanceIndex + 1`). See [references/scripts-and-pagination.md](./references/scripts-and-pagination.md).
7. **Component & Script Recipes**: Load only what you need:
   - Structural skeletons: [references/archetypes.md](./references/archetypes.md)
   - Borders, barcodes, QR, images, watermarks, rich text: [references/components-and-styling.md](./references/components-and-styling.md)
   - FormCalc/JS scripts, pagination, pageContent sync, picture formats: [references/scripts-and-pagination.md](./references/scripts-and-pagination.md)

## Step 4: Mandatory Validation

Always run the bundled validator after generating or editing any `.xdp`:

```bash
python scripts/validate_xdp.py path/to/template.xdp
```

Fix every `[ERROR]` before finishing, and review `[WARN]` items (especially script language mismatches, stale `renderCache`, or unguarded `breakAfter`).

## Common Pitfalls (Observed in Production Templates)

| Pitfall | Symptom | Fix |
|---|---|---|
| FormCalc written inside `contentType="application/x-javascript"` | Script silently fails in ADS/Acrobat (`if(...) then ... endif`) | Omit `contentType` for FormCalc, or write valid JS (`if (...) { ... }`) |
| Unguarded `<breakAfter startNew="1"/>` | Extra blank page at end of PDF | Add `<script>form1.PAGE1.instanceManager.count ne form1.PAGE1.instanceIndex + 1</script>` |
| Stale `<?renderCache.subset ...?>` copied from another `.xdp` | Missing/garbled CJK glyphs in Designer preview | Strip all `<?renderCache.*?>` PIs; Designer regenerates them |
| `w` copied from landscape (`289.56mm`) into portrait (`203.2mm`) | Right side clipped off page | Match subform `w` and `columnWidths` sum to `contentArea/@w` |
| Missing `dataLength` adjustment on `code128` | Long barcode text overflows box or becomes unscannable | Set `dataLength="0"` or adjust `$.ui.#barcode.dataLength` in `initialize` |
| Server UTC vs JST/CST time | `Num2Time(Time(), ...)` off by 8–9 hours on SAP BTP/ADS | Add timezone offset in ms (`Time() + 32400000` for JST, `+ 28800000` for CST) |
