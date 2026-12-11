# XFA 脚本、分页与格式化参考手册

从 31 个 SAP / 东洋生产模板提取并验证过的 FormCalc 与 JavaScript 常用配方。

> **重要铁律：** 在 XFA 中，**不写 `contentType`** 的 `<script>` 默认是 **FormCalc**（使用 `eq`、`ne`、`if(...) then ... endif`、`$.rawValue`）；写明 `contentType="application/x-javascript"` 的 `<script>` 才是 **JavaScript**（使用 `===`、`!==`、`if (...) { ... }`、`this.rawValue`）。严禁混用语法与类型声明。

---

## 1. 分页与强制换页

### A. 按分组换页（防止末尾多出空白页）
放在外层循环页面 Subform（`PAGE1` / `page1` / `bodymain`）中：
```xml
<occur max="-1"/>
<bind match="dataRef" ref="$.PrintData[*]"/>
<breakAfter targetType="pageArea" startNew="1">
   <script>form1.PAGE1.instanceManager.count ne form1.PAGE1.instanceIndex + 1</script>
</breakAfter>
```

### B. 固定每页 N 行换页（`breakAfter` 自动带出表头/表尾）
参考：`REP03`（16 行）、`REP06`（21 行）、`REP13`（29 行）、`REP14`（16 行）。
按实际行路径和每页行数替换 `16` 与 SOM 路径：
```xml
<breakAfter startNew="1" targetType="pageArea" leader="hhead" trailer="footer">
   <script>(Mod(form1.PAGE1.table.iitem.instanceIndex + 1, 16) eq 0) &amp; (form1.PAGE1.table.iitem.instanceIndex + 1 ne form1.PAGE1.table.iitem.instanceManager.count)</script>
</breakAfter>
```
- 后半段 `ne instanceManager.count` 必不可少，否则当总行数恰好是 `N` 的整数倍时会多打一张空白页。
- 注意在 XML 的 `<script>` 内必须将 `&`、`&lt;`、`&gt;` 转义为 `&amp;`、`&lt;`、`&gt;`。

### C. 固定每页 N 行或按标记字段换页（`breakBefore`）
参考：`RE001` / `RE002`（`dno == 1` 或每满 12 行换页，跳过第 0 行）：
```xml
<breakBefore startNew="1" targetType="pageArea" leader="hd" trailer="ft">
   <script>((form1.page1.table.im.iitem.Table3.HeaderRow.dno.rawValue eq 1) | (Mod(form1.page1.table.im.instanceIndex, 12) eq 0)) &amp; (form1.page1.table.im.instanceIndex ne 0)</script>
</breakBefore>
```

### D. 自然溢出跨页时自动重复表头
放在外层 `table` 内：
```xml
<overflow leader="hhead"/>
```
要求表头行 Subform 具有同名 `name="hhead"`（并配置 `<assist role="TH"/>`）。

---

## 2. 当前日期、时间与页码（`event__layout_ready`）

**当前日期（`YYYY/MM/DD` 或 `YYYY-MM-DD`，FormCalc）：**
```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script>$.rawValue = Num2Date(Date(), "YYYY/MM/DD")</script>
</event>
```

**当前日期 + 时间（含日本时区 UTC+9 偏移 `+32400000` 毫秒，FormCalc）：**
当 SAP BTP / ADS 服务器运行在 UTC 时区时使用（见 `REP03`、`REP04`）：
```xml
<event activity="ready" ref="$layout" name="event__layout_ready">
   <script>$.rawValue = Concat(Num2Date(Date(), "YYYY/MM/DD"), " ", Num2Time(Time() + 32400000, "HH:MM:SS"))</script>
</event>
```
*（北京时间 UTC+8 改为 `+ 28800000`；若服务器已是本地时区则不加偏移。）*

**当前页码 / 总页数（JavaScript）：**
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
*（如需按物理纸张页数统计，可改用 `xfa.layout.sheet(this) + 1` 与 `xfa.layout.sheetCount()`，参考 `TMM_RE010`。）*

---

## 3. 统计当前分组行数（作用域限定在当前表格）

仅统计当前 `PAGE1` 分组内所属 `table` 的 `iitem` 行数，多分组分页时互不干扰（参考 `TAM_MM007`）：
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

## 4. 母版页字段从正文动态回填（`pageContent`）

母版页（`<pageArea>`）中的字段无法直接绑定到跨页循环的正文字段，可通过 `xfa.layout.pageContent(...)` 读取当前页已渲染的字段值回填（参考 `REP03`、`REP04`、`REP06`、`RE001`、`RE007`）：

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

## 5. 一维码动态密度调节（`code128` `dataLength`）

防止较长的物料号/单号撑出条码框或导致扫码失败（参考 `REP01_UPN`、`REP08_TH`、`REP11_UWMS_RES`）：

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

## 6. 文本格式化、超长缩字号与条件显隐（`initialize`）

- **超长文本自动缩小字号（`REP14`）：**
  ```javascript
  if (this.rawValue !== null && this.rawValue.length >= 30) {
     this.font.size = "6pt";
  }
  ```
- **非空时拼接标签前缀（`REP08_TH`、`REP09`）：**
  ```javascript
  if (!this.isNull) {
     this.rawValue = "Customer:" + this.rawValue;
  }
  ```
- **条件隐藏或切换子表单（`RE007`、`REP08_TH`）：**
  ```javascript
  if (bpno.rawValue === null) {
     this.presence = "hidden";
  }
  ```
- **判定结果 `OK` / `NG` 转为 `√` / `×`（FormCalc，`REP13` / `REP14`）：**
  ```formcalc
  if ($.rawValue eq "OK") then
     $.rawValue = "√"
  elseif ($.rawValue eq "NG") then
     $.rawValue = "×"
  endif
  ```
- **空值兜底为空字符串或 `0`（FormCalc，`RE001`）：**
  ```formcalc
  if ($.isNull) then
     $.rawValue = ""
  endif
  ```

---

## 7. 常用 `<format><picture>` 显示格式

```xml
<!-- 千分位数字，最多保留 3 位小数 -->
<format><picture>num{z,zzz,zzz,zz9.zzz}</picture></format>

<!-- 无千分位数字 -->
<format><picture>num{zzzz9.zzz}</picture></format>

<!-- 日期格式 -->
<format><picture>date{YYYY/MM/DD}</picture></format>
<format><picture>date{YYYY-MM-DD}</picture></format>
<format><picture>date{YYYYMMDD}</picture></format>
```
