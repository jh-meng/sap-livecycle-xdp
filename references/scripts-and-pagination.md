# XFA Scripts, Pagination & Picture Formats Reference

Verified FormCalc and JavaScript recipes from 31 production SAP/Toyo XDP templates.

> **Critical Rule:** In XFA, `<script>` with **no `contentType`** runs **FormCalc** (`eq`, `ne`, `if(...) then ... endif`, `$.rawValue`). `<script contentType="application/x-javascript">` runs **JavaScript** (`===`, `!==`, `if (...) { ... }`, `this.rawValue`). Never mix syntax and `contentType`.

---

## 1. Pagination & Page Breaks

### A. One Group per Page (No Blank Last Page)
Place inside the repeating outer page subform (`PAGE1` / `page1` / `bodymain`):
```xml
<occur max="-1"/>
<bind match="dataRef" ref="$.PrintData[*]"/>
<breakAfter targetType="pageArea" startNew="1">
   <script>form1.PAGE1.instanceManager.count ne form1.PAGE1.instanceIndex + 1</script>
</breakAfter>
```

### B. Fixed N Rows per Page (`breakAfter` with Header/Footer Repeat)
Used in `REP03` (16 rows), `REP06` (21 rows), `REP13` (29 rows), `REP14` (16 rows).
Replace `16` and the SOM path to match your repeating row:
```xml
<breakAfter startNew="1" targetType="pageArea" leader="hhead" trailer="footer">
   <script>(Mod(form1.PAGE1.table.iitem.instanceIndex + 1, 16) eq 0) &amp; (form1.PAGE1.table.iitem.instanceIndex + 1 ne form1.PAGE1.table.iitem.instanceManager.count)</script>
</breakAfter>
```
- The second clause (`ne instanceManager.count`) prevents a blank extra page when row count is an exact multiple of `N`.
- Remember to XML-escape `&` as `&amp;`, `<` as `&lt;`, `>` as `&gt;` inside `<script>`.

### C. Fixed N Rows OR Group Flag Break (`breakBefore`)
Used in `RE001`/`RE002` (break when `dno == 1` OR every 12 rows, skipping index 0):
```xml
<breakBefore startNew="1" targetType="pageArea" leader="hd" trailer="ft">
   <script>((form1.page1.table.im.iitem.Table3.HeaderRow.dno.rawValue eq 1) | (Mod(form1.page1.table.im.instanceIndex, 12) eq 0)) &amp; (form1.page1.table.im.instanceIndex ne 0)</script>
</breakBefore>
```

### D. Repeat Header Automatically on Natural Overflow
Inside the outer `table`:
```xml
<overflow leader="hhead"/>
```
Requires the leader row subform to have matching `name="hhead"` (and `<assist role="TH"/>`).

---

## 2. Date, Time & Page Numbers (`event__layout_ready`)

**Current Date (`YYYY/MM/DD` or `YYYY-MM-DD`, FormCalc):**
```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script>$.rawValue = Num2Date(Date(), "YYYY/MM/DD")</script>
</event>
```

**Current Date + Time with JST Timezone Offset (+9h = `32400000` ms, FormCalc):**
Used when SAP ADS server runs in UTC (`REP03`, `REP04`):
```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script>$.rawValue = Concat(Num2Date(Date(), "YYYY/MM/DD"), " ", Num2Time(Time() + 32400000, "HH:MM:SS"))</script>
</event>
```
*(Use `+ 28800000` for CST UTC+8; omit offset if server is already in local time.)*

**Current Page / Total Pages (JavaScript):**
```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script contentType="application/x-javascript">this.rawValue = xfa.layout.page(this);</script>
</event>
```
```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script contentType="application/x-javascript">this.rawValue = xfa.layout.pageCount();</script>
</event>
```
*(Use `xfa.layout.sheet(this) + 1` and `xfa.layout.sheetCount()` when counting physical sheets as in `TMM_RE010`.)*

---

## 3. Current Group Row Count (Scoped to Enclosing Table)

Counts only the `iitem` rows belonging to the current `PAGE1` group (safe across multi-group paginated PDFs):
```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script contentType="application/x-javascript">var node = this.parent;
while (node &amp;&amp; node.name !== "table") {
   node = node.parent;
}
var cnt = node ? node.resolveNodes("iitem[*]").length : 0;
this.rawValue = "計　" + cnt;</script>
</event>
```

---

## 4. Sync Master Page Fields from Body Content (`pageContent`)

Master Page fields cannot directly bind to per-page repeating body rows. Read the field rendered on the current page via `xfa.layout.pageContent(...)` (`REP03`, `REP04`, `REP06`, `RE001`, `RE007`):

```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script contentType="application/x-javascript">var oFields = xfa.layout.pageContent(xfa.layout.page(this) - 1, "field");
for (var i = 0; i &lt; oFields.length; ++i) {
   var child = oFields.item(i);
   if (child.name === "resno") {
      this.rawValue = child.rawValue;
      break;
   }
}</script>
</event>
```

---

## 5. Dynamic Barcode Density (`code128` `dataLength`)

Prevents long alphanumeric codes from clipping or overflowing barcode bounds (`REP01_UPN`, `REP08_TH`, `REP11_UWMS_RES`):

```xml
<event activity="initialize" name="event__initialize">
   <script>var str = Len($.rawValue)
if (str &gt;= 15 &amp; str &lt; 20) then
   $.ui.#barcode.dataLength = "15"
elseif (str &gt;= 20 &amp; str &lt; 25) then
   $.ui.#barcode.dataLength = "16"
elseif (str &gt;= 25 &amp; str &lt; 30) then
   $.ui.#barcode.dataLength = "17"
elseif (str &gt;= 30 &amp; str &lt; 35) then
   $.ui.#barcode.dataLength = "21"
elseif (str &gt;= 35 &amp; str &lt;= 40) then
   $.ui.#barcode.dataLength = "25"
endif</script>
</event>
```

---

## 6. Formatting, Shrink-to-Fit & Conditional Visibility (`initialize`)

- **Auto-shrink font for long strings (`REP14`):**
  ```javascript
  if (this.rawValue !== null && this.rawValue.length >= 30) {
     this.font.size = "6pt";
  }
  ```
- **Conditional label prefix (`REP08_TH`, `REP09`):**
  ```javascript
  if (!this.isNull) {
     this.rawValue = "Customer:" + this.rawValue;
  }
  ```
- **Conditional visibility / subform switching (`RE007`, `REP08_TH`):**
  ```javascript
  if (bpno.rawValue === null) {
     this.presence = "hidden";
  }
  ```
- **OK/NG → `√`/`×` symbols (FormCalc, `REP13`/`REP14`):**
  ```formcalc
  if ($.rawValue eq "OK") then
     $.rawValue = "√"
  elseif ($.rawValue eq "NG") then
     $.rawValue = "×"
  endif
  ```
- **Null fallback to empty string or zero (FormCalc, `RE001`):**
  ```formcalc
  if ($.isNull) then
     $.rawValue = ""
  endif
  ```

---

## 7. Standard `<format><picture>` Patterns

```xml
<!-- Numeric with thousands separator and up to 3 decimals -->
<format><picture>num{z,zzz,zzz,zz9.zzz}</picture></format>

<!-- Integer/decimal without separator -->
<format><picture>num{zzzz9.zzz}</picture></format>

<!-- Dates -->
<format><picture>date{YYYY/MM/DD}</picture></format>
<format><picture>date{YYYY-MM-DD}</picture></format>
<format><picture>date{YYYYMMDD}</picture></format>
```
