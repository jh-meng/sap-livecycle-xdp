# XFA 组件与样式参考手册

可直接复用的 XML 代码片段，全部经过 31 个 SAP / 东洋实战模板验证。

---

## 1. 常用纸张与内容区预设

| 预设规格 | `<medium>` 配置 | 常用 `<contentArea>` 配置 |
|---|---|---|
| A4 纵向 | `<medium stock="a4" short="210mm" long="297mm"/>` | `x="3.175mm" y="3.175mm" w="203.2mm" h="288.925mm"` |
| A4 横向 | `<medium stock="a4" short="210mm" long="297mm" orientation="landscape"/>` | `x="3.175mm" y="3.175mm" w="292.1mm" h="200.025mm"`（或 `w="288.927mm"`） |
| 美标 Letter 纵向 | `<medium stock="default" short="612pt" long="792pt"/>` | `x="18pt" y="18pt" w="576pt" h="756pt"` |
| 热敏标签纸 | `<medium stock="custom" short="80mm" long="60mm"/>` | `x="1mm" y="1mm" w="78mm" h="58mm"` |

---

## 2. 边框写法（4 条 `<edge>` 顺时针顺序：上、右、下、左）

**四边细实线（表头单元格 / 普通网格）：**
```xml
<border>
   <edge thickness="0.1778mm"/>
   <corner thickness="0.1778mm"/>
</border>
```

**上下堆叠表格的明细行/表尾行（隐藏上边，避免相邻行出现双倍粗横线）：**
```xml
<border>
   <edge presence="hidden"/>
   <edge thickness="0.1778mm"/>
   <edge thickness="0.1778mm"/>
   <edge thickness="0.1778mm"/>
   <corner thickness="0.1778mm"/>
</border>
```

**仅底部下划线（签字栏 / 公司抬头下划线）：**
```xml
<border>
   <edge presence="hidden"/>
   <edge presence="hidden"/>
   <edge thickness="0.1778mm"/>
   <edge presence="hidden"/>
</border>
```

**圆角外框（如看板卡 QR 码圆角框）：**
```xml
<border>
   <edge thickness="0.35mm"/>
   <corner thickness="0.35mm" radius="5.08mm"/>
</border>
```

**无边框只读文本框：**
```xml
<ui>
   <textEdit>
      <border presence="hidden"/>
      <margin/>
   </textEdit>
</ui>
```

---

## 3. 黑底白字强调格与背景水印

**黑底白字加粗（如看板卡数量栏）：**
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

**背景水印 / 浮水印文字（`TMM_RE001` / `TMM_RE002`）：**
XFA 严格按 XML 节点先后顺序绘制图层。将灰色（`192,192,192`）水印 `<draw>` 或 `<field>` 放在父 Subform 的**最前面**，后续绘制的表格边框与正文文字就会自然覆盖在其上方。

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

## 4. 条形码与二维码（Barcodes & QR Codes）

**二维码 QRCode（`TMM_RE002/004/005/008`、`REP01/02/07/08/10`）：**
```xml
<field name="QRCodeBarcode1" x="108mm" y="1.5mm" w="25mm" h="20mm" access="readOnly">
   <ui>
      <barcode type="QRCode" dataLength="200" moduleWidth="0.0167in" moduleHeight="0.0167in" errorCorrectionLevel="1"/>
   </ui>
   <bind match="dataRef" ref="$.QR_CODE"/>
</field>
```
- 250–300 字节的高密度载荷建议设 `moduleWidth`/`moduleHeight` 为 `0.012in`–`0.013in`；较短内容可用 `0.0167in`–`0.0215in`。
- `errorCorrectionLevel`：`"1"`（M 级纠错）或 `"2"`（Q 级纠错）。

**一维码 Code 128（`REP01/03/04/06/08/09/11/12/17`、`TMM_RE004`）：**
```xml
<field name="Code128BarCode1" x="3mm" y="4.5mm" w="41mm" h="5mm" access="readOnly">
   <ui>
      <barcode type="code128" wideNarrowRatio="fixed" checksum="auto" textLocation="none" dataLength="10"/>
   </ui>
   <font typeface="Courier New"/>
   <bind match="dataRef" ref="$.MAT_ID_BR"/>
</field>
```
- 明文字符由下方单独文本字段显示时，设 `textLocation="none"`。
- 需强制 Code128-B 字符集时改用 `type="code128B"`（见 `REP05_IPC`）。
- 编码长度变化较大（15–40 位）时，需在 `initialize` 事件中挂接动态 `dataLength` 脚本（见 `scripts-and-pagination.md`）。

**库德巴码 Codabar（`TMM_RE005/006/007`）：**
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

## 5. 富文本内嵌浮动字段（`exData` + `xfa:embed`）

用于在一句话中混排固定文案与动态值，例如 `印刷日 2026-11-27` 或 `1/3 ページ`（`TMM_RE010`、`TMM_RE001`）。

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

## 6. 内嵌图片与直线图形

**Base64 内嵌 Logo（`REP13` / `REP14`）：**
```xml
<draw name="Logo" x="3mm" y="3mm" w="35mm" h="10mm">
   <value>
      <image contentType="image/jpeg" aspect="fit">在此填入BASE64编码</image>
   </value>
</draw>
```

**水平/垂直分隔线：**
```xml
<draw name="Line1" x="0mm" y="18mm" w="203.2mm" h="0mm">
   <value><line><edge thickness="0.25mm"/></line></value>
</draw>
```

---

## 7. 字体映射表（`<config><psMap>`）

使用非 Adobe 内置的中日文字体时，务必在 `<psMap>` 中声明对应的 PostScript 名称，避免 SAP ADS 渲染时回退错位：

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
