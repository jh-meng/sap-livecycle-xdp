#!/usr/bin/env python3
"""
Validate Adobe LiveCycle Designer (.xdp / XFA 3.x) templates.

Checks:
  1. XML well-formedness and XDP/template envelope
  2. Page setup (medium, contentArea dimensions)
  3. Table columnWidths sums vs contentArea width and cell count consistency
  4. Non-overlapping positioned elements inside header subforms (when measurable)
  5. Script sanity: FormCalc-in-JS mismatch, unguarded breakAfter, syntax typos
  6. Stale <?renderCache.*?> PIs warning
  7. Inventory of all dataRef bindings and scripts

Usage:
  python validate_xdp.py path/to/template.xdp [more.xdp ...]
"""
import re
import sys
import xml.etree.ElementTree as ET


UNIT_TO_MM = {
    "mm": 1.0,
    "cm": 10.0,
    "in": 25.4,
    "pt": 25.4 / 72.0,
}


def to_mm(val: str):
    if not val:
        return None
    m = re.match(r"^\s*(-?\d+(?:\.\d+)?)\s*(mm|cm|in|pt)\s*$", val)
    if not m:
        return None
    return float(m.group(1)) * UNIT_TO_MM[m.group(2)]


def validate_file(path: str) -> int:
    errors = []
    warnings = []
    info = []

    try:
        raw = open(path, encoding="utf-8").read()
    except Exception as e:
        print(f"[ERROR] Cannot read {path}: {e}")
        return 1

    # 1. XML parse
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        print(f"[ERROR] {path}: XML parse error: {e}")
        return 1

    tmpl = None
    for ch in root:
        if ch.tag.endswith("template"):
            tmpl = ch
            break
    if tmpl is None:
        errors.append("Missing <template> packet")
        return report(path, errors, warnings, info)

    T = tmpl.tag.split("}")[0] + "}" if "}" in tmpl.tag else ""

    # Check stale renderCache PIs
    rc_count = len(re.findall(r"<\?renderCache\.", raw))
    if rc_count > 0:
        warnings.append(f"Contains {rc_count} <?renderCache.*?> PIs (strip if copied from another template to avoid CJK glyph glitches)")

    # 2. PageAreas & contentAreas
    ca_widths = []
    for pa in tmpl.findall(f".//{T}pageArea"):
        med = pa.find(f"{T}medium")
        cas = pa.findall(f"{T}contentArea")
        if med is None:
            warnings.append(f"pageArea '{pa.attrib.get('name')}' missing <medium>")
        if not cas:
            errors.append(f"pageArea '{pa.attrib.get('name')}' missing <contentArea>")
        for ca in cas:
            w_mm = to_mm(ca.attrib.get("w", ""))
            h_mm = to_mm(ca.attrib.get("h", ""))
            if w_mm is not None:
                ca_widths.append(w_mm)
            info.append(
                f"PageArea '{pa.attrib.get('name')}': medium={med.attrib if med is not None else {}}, "
                f"contentArea w={w_mm:.2f}mm h={h_mm:.2f}mm" if (w_mm and h_mm) else f"PageArea '{pa.attrib.get('name')}'"
            )

    max_ca_w = max(ca_widths) if ca_widths else None

    # Check top-level subform width vs contentArea width
    root_sf = tmpl.find(f"{T}subform")
    if root_sf is not None and max_ca_w is not None:
        for child_sf in root_sf.findall(f"{T}subform"):
            w_mm = to_mm(child_sf.attrib.get("w", ""))
            if w_mm is not None and w_mm > max_ca_w + 5.0:
                warnings.append(
                    f"Top subform '{child_sf.attrib.get('name')}' w={w_mm:.2f}mm exceeds contentArea w={max_ca_w:.2f}mm "
                    f"(possible landscape-to-portrait mismatch)"
                )

    # 3. Validate tables: columnWidths sum & cell counts
    for tbl in tmpl.findall(f".//{T}subform[@layout='table']"):
        tname = tbl.attrib.get("name", "(unnamed)")
        cw_raw = tbl.attrib.get("columnWidths", "").strip()
        if not cw_raw:
            warnings.append(f"Table '{tname}' missing columnWidths attribute")
            continue
        col_vals = [to_mm(tok) for tok in cw_raw.split()]
        if any(v is None for v in col_vals):
            warnings.append(f"Table '{tname}' has non-standard unit in columnWidths: {cw_raw}")
            continue
        total_w = sum(col_vals)
        if max_ca_w is not None and total_w > max_ca_w + 2.0:
            errors.append(f"Table '{tname}' columnWidths sum ({total_w:.2f}mm) exceeds contentArea ({max_ca_w:.2f}mm)")

        ncols = len(col_vals)
        for row in tbl.findall(f"{T}subform[@layout='row']"):
            rname = row.attrib.get("name", "(unnamed)")
            cells = [c for c in row if c.tag in (f"{T}draw", f"{T}field", f"{T}subform", f"{T}exclGroup")]
            span_sum = 0
            has_wildcard = False
            for c in cells:
                cs = int(c.attrib.get("colSpan", "1"))
                if cs == -1:
                    has_wildcard = True
                    break
                span_sum += cs
            if not has_wildcard and span_sum != ncols:
                errors.append(f"Table '{tname}' row '{rname}' colSpan total ({span_sum}) != {ncols} columns")

    # 4. Check header/positioned subform overlap (for explicit hhead_ID if present)
    for hhead_row in tmpl.findall(f".//{T}subform[@id='hhead_ID']"):
        for inner in hhead_row.findall(f"{T}subform"):
            hh_h = to_mm(inner.attrib.get("h", ""))
            boxes = []
            for ch in inner:
                tag = ch.tag.split("}")[-1]
                if tag in ("draw", "field") and ch.attrib.get("presence") != "hidden":
                    x = to_mm(ch.attrib.get("x", "0mm"))
                    y = to_mm(ch.attrib.get("y", "0mm"))
                    w = to_mm(ch.attrib.get("w", ""))
                    h = to_mm(ch.attrib.get("h", ""))
                    if None not in (x, y, w, h):
                        boxes.append((ch.attrib.get("name", tag), x, y, x + w, y + h))
                        if max_ca_w is not None and x + w > max_ca_w + 1.0:
                            errors.append(f"Header element '{ch.attrib.get('name')}' right edge ({x+w:.1f}mm) > contentArea ({max_ca_w:.1f}mm)")
                        if hh_h is not None and y + h > hh_h + 1.0:
                            warnings.append(f"Header element '{ch.attrib.get('name')}' bottom ({y+h:.1f}mm) > hhead h ({hh_h:.1f}mm)")
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    a, b = boxes[i], boxes[j]
                    if min(a[3], b[3]) - max(a[1], b[1]) > 0.2 and min(a[4], b[4]) - max(a[2], b[2]) > 0.2:
                        warnings.append(f"Header overlap between '{a[0]}' and '{b[0]}'")

    # 5. Script & breakAfter checks
    for br in tmpl.findall(f".//{T}breakAfter"):
        if br.attrib.get("startNew") == "1":
            sc = br.find(f"{T}script")
            if sc is None or not (sc.text or "").strip():
                warnings.append("Unguarded <breakAfter startNew='1'/> without condition script (may create trailing blank page)")

    for sc in tmpl.findall(f".//{T}script"):
        txt = (sc.text or "").strip()
        if not txt:
            continue
        is_js = sc.attrib.get("contentType") == "application/x-javascript"
        if is_js:
            if re.search(r"\b(elseif|endif)\b", txt) or re.search(r"\bthen\b", txt):
                errors.append(f"FormCalc syntax inside JavaScript <script>: {txt[:70]!r}")
            if "$.rawValue" in txt or "$.ui." in txt:
                errors.append(f"FormCalc '$' variable inside JavaScript <script>: {txt[:70]!r}")
        else:
            # FormCalc checks
            if re.search(r'"\d+(?:\.\d+)?(in|mm|cm|pt)"[a-zA-Z]+', txt):
                errors.append(f"Suspicious unit string typo in FormCalc <script>: {txt[:70]!r}")

    # 6. Check fonts vs psMap
    used_fonts = {f.attrib.get("typeface") for f in tmpl.findall(f".//{T}font") if f.attrib.get("typeface")}
    mapped_fonts = {
        pm.attrib.get("typeface")
        for pm in root.findall(".//{http://www.xfa.org/schema/xci/3.0/}psMap/{http://www.xfa.org/schema/xci/3.0/}font")
    }
    cjk_fonts = {"Meiryo UI", "Meiryo", "宋体", "新宋体", "等线", "微软雅黑"}
    missing_ps = (used_fonts & cjk_fonts) - mapped_fonts
    if missing_ps:
        warnings.append(f"CJK fonts used without <psMap> entry: {sorted(missing_ps)}")

    # 7. DataRef inventory
    refs = [b.attrib.get("ref") for b in tmpl.findall(f".//{T}bind[@match='dataRef']")]
    info.append(f"DataRefs ({len(refs)}): {', '.join(dict.fromkeys(refs))}")
    info.append(f"Fonts: {', '.join(sorted(used_fonts))}")

    return report(path, errors, warnings, info)


def report(path: str, errors: list, warnings: list, info: list) -> int:
    status = "FAIL" if errors else ("WARN" if warnings else "PASS")
    print(f"=== [{status}] {path} ===")
    for line in info:
        print(f"  [INFO]  {line}")
    for w in warnings:
        print(f"  [WARN]  {w}")
    for e in errors:
        print(f"  [ERROR] {e}")
    return 1 if errors else 0


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_xdp.py <file1.xdp> [file2.xdp ...]")
        sys.exit(2)
    rc = 0
    for p in sys.argv[1:]:
        rc |= validate_file(p)
    sys.exit(rc)


if __name__ == "__main__":
    main()
