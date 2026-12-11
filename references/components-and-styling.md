# XFA Components & Styling Reference

Copy-ready XML snippets verified across the 31-template SAP/Toyo corpus.

---

## 1. Page Stock Presets

| Preset | `<medium>` | Typical `<contentArea>` |
|---|---|---|
| A4 Portrait | `<medium stock="a4" short="210mm" long="297mm"/>` | `x="3.175mm" y="3.175mm" w="203.2mm" h="288.925mm"` |
| A4 Landscape | `<medium stock="a4" short="210mm" long="297mm" orientation="landscape"/>` | `x="3.175mm" y="3.175mm" w="292.1mm" h="200.025mm"` (or `w="288.927mm"`) |
| US Letter Portrait | `<medium stock="default" short="612pt" long="792pt"/>` | `x="18pt" y="18pt" w="576pt" h="756pt"` |
| Thermal Label | `<medium stock="custom" short="80mm" long="60mm"/>` | `x="1mm" y="1mm" w="78mm" h="58mm"` |

---

## 2. Borders (Clockwise Edge Order: Top, Right, Bottom, Left)

**All 4 thin solid borders (header cells / grid):**
```xml
<border>
   <edge thickness="0.1778mm"/>
   <corner thickness="0.1778mm"/>
</border>
```

**Stacked table body/footer cell (no double-thick horizontal line):**
```xml
<border>
   <edge presence="hidden"/>
   <edge thickness="0.1778mm"/>
   <edge thickness="0.1778mm"/>
   <edge thickness="0.1778mm"/>
   <corner thickness="0.1778mm"/>
</border>
```

**Bottom underline only (e.g., signature / company header):**
```xml
<border>
   <edge presence="hidden"/>
   <edge presence="hidden"/>
   <edge thickness="0.1778mm"/>
   <edge presence="hidden"/>
</border>
```

**Rounded-corner outer box (e.g., QR zone on Kanban cards):**
```xml
<border>
   <edge thickness="0.35mm"/>
   <corner thickness="0.35mm" radius="5.08mm"/>
</border>
```

**Borderless readOnly text field:**
```xml
<ui>
   <textEdit>
      <border presence="hidden"/>
      <margin/>
   </textEdit>
</ui>
```

---

## 3. Inverted Highlight Box & Watermarks

**Black background + white bold text (e.g., Kanban quantity box):**
```xml
<field name="QTY" x="80mm" y="12mm" w="25mm" h="12mm" access="readOnly">
   <ui><textEdit/></ui>
   <font typeface="Meiryo UI" size="16pt" weight="bold">
      <fill><color value="255,255,255"/></fill>
   </font>
   <para hAlign="center" vAlign="middle"/>
   <border>
      <edge thickness="0.1778mm"/>
      <fill><color value="0,0,0"/></fill>
   </border>
   <bind match="dataRef" ref="$.BASE_QTY"/>
</field>
```

**Watermark / floating background text (`TMM_RE001` / `TMM_RE002`):**
XFA paints elements in XML document order. Place the watermark `<draw>` or `<field>` **first** inside the parent subform with gray color (`192,192,192`) so later borders and text render cleanly on top.

```xml
<field name="Watermark" x="32mm" y="0.05mm" w="30mm" h="20mm" access="readOnly">
   <ui><textEdit><border presence="hidden"/></textEdit></ui>
   <font typeface="Meiryo UI" size="55pt">
      <fill><color value="192,192,192"/></fill>
   </font>
   <bind match="dataRef" ref="$.FLOATING_TEXT"/>
</field>
```

---

## 4. Barcodes & QR Codes

**QR Code (`TMM_RE002/004/005/008`, `REP01/02/07/08/10`):**
```xml
<field name="QRCodeBarcode1" x="108mm" y="1.5mm" w="25mm" h="20mm" access="readOnly">
   <ui>
      <barcode type="QRCode" dataLength="200" moduleWidth="0.0167in" moduleHeight="0.0167in" errorCorrectionLevel="1"/>
   </ui>
   <bind match="dataRef" ref="$.QR_CODE"/>
</field>
```
- Use `moduleWidth`/`moduleHeight` `0.012in`–`0.013in` for dense 250–300 byte payloads, `0.0167in`–`0.0215in` for shorter payloads.
- `errorCorrectionLevel`: `"1"` (M) or `"2"` (Q).

**Code 128 (`REP01/03/04/06/08/09/11/12/17`, `TMM_RE004`):**
```xml
<field name="Code128BarCode1" x="3mm" y="4.5mm" w="41mm" h="5mm" access="readOnly">
   <ui>
      <barcode type="code128" wideNarrowRatio="fixed" checksum="auto" textLocation="none" dataLength="10"/>
   </ui>
   <font typeface="Courier New"/>
   <bind match="dataRef" ref="$.MAT_ID_BR"/>
</field>
```
- Set `textLocation="none"` when human-readable text is printed in a separate field below.
- Use `type="code128B"` when strict Code128-B subset is required (`REP05_IPC`).
- For variable-length codes (15–40 chars), attach the dynamic `dataLength` FormCalc script from `scripts-and-pagination.md`.

**Codabar (`TMM_RE005/006/007`):**
```xml
<field name="CodabarBarCode1" x="0mm" y="83mm" w="59mm" h="13mm" access="readOnly">
   <ui>
      <barcode type="codabar" dataLength="0" startChar="*" endChar="*" wideNarrowRatio="3.0"/>
   </ui>
   <font typeface="Courier New"/>
   <margin leftInset="1mm"/>
   <bind match="dataRef" ref="$.BR_CODE"/>
</field>
```

---

## 5. Rich Text + Floating Fields (`exData` + `xfa:embed`)

Used for inline dynamic values such as `印刷日 2026-11-27` or `1/3 ページ` (`TMM_RE010`, `TMM_RE001`).

```xml
<field name="CurrentSheetNumber" x="0mm" y="0mm" w="20mm" h="5mm" id="floatingField01" access="readOnly" presence="hidden">
   <ui><textEdit/></ui>
   <font typeface="Meiryo UI" size="9pt"/>
   <event activity="ready" ref="$layout" name="event__layout_ready">
      <script contentType="application/x-javascript">this.rawValue = xfa.layout.sheet(this) + 1;</script>
   </event>
   <calculate override="error"/>
   <bind match="none"/>
</field>
<field name="NumberofSheets" x="0mm" y="0mm" w="20mm" h="5mm" id="floatingField02" access="readOnly" presence="hidden">
   <ui><textEdit/></ui>
   <font typeface="Meiryo UI" size="9pt"/>
   <event activity="ready" ref="$layout" name="event__layout_ready">
      <script contentType="application/x-javascript">this.rawValue = xfa.layout.sheetCount();</script>
   </event>
   <calculate override="error"/>
   <bind match="none"/>
</field>
<draw name="PageText" x="174mm" y="12mm" w="28mm" h="5mm">
   <ui><textEdit/></ui>
   <font typeface="Meiryo UI" size="9pt"/>
   <value>
      <exData contentType="text/html">
         <body xmlns="http://www.w3.org/1999/xhtml" xmlns:xfa="http://www.xfa.org/schema/xfa-data/1.0/"><p><span xfa:embedType="uri" xfa:embedMode="raw" xfa:embed="#floatingField01"/>/<span xfa:embedType="uri" xfa:embedMode="raw" xfa:embed="#floatingField02"/> ページ</p></body>
      </exData>
   </value>
   <para vAlign="middle" hAlign="right"/>
</draw>
```

---

## 6. Embedded Images & Graphics

**Embedded JPEG/PNG Logo (`REP13`/`REP14`):**
```xml
<draw name="Logo" x="3mm" y="3mm" w="35mm" h="10mm">
   <value>
      <image contentType="image/jpeg" aspect="fit">BASE64_DATA_HERE</image>
   </value>
</draw>
```

**Horizontal / Vertical Line:**
```xml
<draw name="Line1" x="0mm" y="18mm" w="203.2mm" h="0mm">
   <value><line><edge thickness="0.25mm"/></line></value>
</draw>
```

---

## 7. Font Mapping Table (`<config><psMap>`)

Always declare non-standard CJK/Windows fonts in `<psMap>` so SAP ADS resolves font metrics consistently:

```xml
<psMap>
   <font typeface="Meiryo UI" psName="MeiryoUI" weight="normal" posture="normal"/>
   <font typeface="Meiryo UI" psName="MeiryoUI-Bold" weight="bold" posture="normal"/>
   <font typeface="Meiryo" psName="Meiryo-Bold" weight="bold" posture="normal"/>
   <font typeface="宋体" psName="SimSun" weight="normal" posture="normal"/>
   <font typeface="等线" psName="DengXian" weight="normal" posture="normal"/>
   <font typeface="等线" psName="DengXian-Bold" weight="bold" posture="normal"/>
</psMap>
```
