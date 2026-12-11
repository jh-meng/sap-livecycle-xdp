# XDP 布局原型参考手册

从 31 个 SAP / 东洋生产环境 Adobe Forms（`.xdp`）模板提炼出的 XFA 3.3 标准结构骨架。

---

## 标准 XDP 外壳（所有原型通用）

```xml
<?xml version="1.0" encoding="UTF-8"?>
<?xfa generator="AdobeLiveCycleDesigner_V11.0.9.20240701.1.52" APIVersion="3.6.24183.0"?>
<xdp:xdp xmlns:xdp="http://ns.adobe.com/xdp/" timeStamp="2026-01-01T00:00:00Z" uuid="替换为UUID4">
<template xmlns="http://www.xfa.org/schema/xfa-template/3.3/">
   <?formServer defaultPDFRenderFormat acrobat10.0dynamic?>
   <subform name="form1" layout="tb" locale="zh_CN" restoreState="auto">
      <pageSet>
         <pageArea name="Page1" id="Page1">
            <contentArea x="3.175mm" y="3.175mm" w="203.2mm" h="288.925mm"/>
            <medium stock="a4" short="210mm" long="297mm"/>
         </pageArea>
      </pageSet>
      <!-- 在此处放置正文 Subform -->
      <proto/>
      <desc>
         <text name="version">11.0.9.20240701.1.52.2</text>
      </desc>
   </subform>
   <?templateDesigner DefaultPreviewDynamic 1?>
   <?templateDesigner DefaultRunAt client?>
   <?templateDesigner DefaultCaptionFontSettings face:Meiryo UI;size:10;weight:normal;style:normal?>
   <?templateDesigner DefaultValueFontSettings face:Meiryo UI;size:10;weight:normal;style:normal?>
   <?templateDesigner DefaultLanguage JavaScript?>
   <?acrobat JavaScript strictScoping?>
   <?templateDesigner FormTargetVersion 33?>
</template>
<config xmlns="http://www.xfa.org/schema/xci/3.0/">
   <agent name="designer"><destination>pdf</destination><pdf><fontInfo/></pdf></agent>
   <present>
      <destination>pdf</destination>
      <pdf>
         <fontInfo><embed>0</embed></fontInfo>
         <tagged>0</tagged><version>1.7</version><adobeExtensionLevel>8</adobeExtensionLevel>
      </pdf>
      <xdp><packets>*</packets></xdp>
   </present>
   <psMap>
      <font typeface="Meiryo UI" psName="MeiryoUI" weight="normal" posture="normal"/>
      <font typeface="Meiryo UI" psName="MeiryoUI-Bold" weight="bold" posture="normal"/>
      <font typeface="宋体" psName="SimSun" weight="normal" posture="normal"/>
   </psMap>
</config>
<localeSet xmlns="http://www.xfa.org/schema/xfa-locale-set/2.7/">
   <locale name="zh_CN" desc="简体中文(中国大陆)">
      <datePatterns>
         <datePattern name="full">YYYY'年'M'月'D'日'EEEE</datePattern>
         <datePattern name="long">YYYY'年'M'月'D'日'</datePattern>
         <datePattern name="med">YYYY-M-D</datePattern>
         <datePattern name="short">YY-M-D</datePattern>
      </datePatterns>
      <numberPatterns>
         <numberPattern name="numeric">z,zz9.zzz</numberPattern>
         <numberPattern name="currency">$z,zz9.99</numberPattern>
         <numberPattern name="percent">z,zz9%</numberPattern>
      </numberPatterns>
      <numberSymbols>
         <numberSymbol name="decimal">.</numberSymbol>
         <numberSymbol name="grouping">,</numberSymbol>
         <numberSymbol name="percent">%</numberSymbol>
         <numberSymbol name="minus">-</numberSymbol>
         <numberSymbol name="zero">0</numberSymbol>
      </numberSymbols>
      <currencySymbols>
         <currencySymbol name="symbol">￥</currencySymbol>
         <currencySymbol name="isoname">CNY</currencySymbol>
         <currencySymbol name="decimal">.</currencySymbol>
      </currencySymbols>
   </locale>
</localeSet>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
   <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
      <rdf:Description xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmlns:pdf="http://ns.adobe.com/pdf/1.3/" xmlns:xmpMM="http://ns.adobe.com/xap/1.0/mm/" rdf:about="">
         <xmp:CreatorTool>Adobe LiveCycle Designer 11.0</xmp:CreatorTool>
         <pdf:Producer>Adobe LiveCycle Designer 11.0</pdf:Producer>
         <xmpMM:DocumentID>uuid:替换为UUID4</xmpMM:DocumentID>
      </rdf:Description>
   </rdf:RDF>
</x:xmpmeta>
</xdp:xdp>
```

---

## 原型 1：分页清单报表（Paginated List / Report Table）

适用模板：`TAM_MM007`、`TMM_RE010`、`RE003`、`RE007`、`REP03_PICKLIST_WO`、`REP04_PICKLIST - heads`、`REP06_VMI_PICKLIST`。

**设计原理：** 将表头 `hhead`（`role="TH"`）、明细行 `iitem` 和表尾 `footer`（`role="TF"`）作为外层单列表格 `table`（`columnWidths="203.2mm"`）的三个行节点，配合 `<overflow leader="hhead"/>`，即可在单个分组数据跨页溢出时自动重复打印完整的「标题 + 抬头字段 + 列头」。

```xml
<subform w="203.2mm" name="PAGE1" layout="tb">
   <subform layout="table" columnWidths="203.2mm" name="table">
      <!-- 可跨页重复的表头行（TH） -->
      <subform layout="row" name="hhead" id="hhead_ID">
         <assist role="TH"/>
         <subform name="hhead" h="30.5mm">
            <!-- 绝对定位的标题、印刷日期、抬头字段（y=0..23mm） -->
            <!-- 列头表格紧贴底部：y=24mm + h=6.5mm = 30.5mm，与下方明细行无缝衔接 -->
            <subform name="Table1" layout="table" columnWidths="...各列宽之和=203.2mm..." y="24mm">
               <subform layout="row" name="Row1">
                  <assist role="TR"/>
                  <!-- <draw h="6.5mm" name="Cell1"> ... -->
               </subform>
               <keep intact="contentArea"/>
            </subform>
            <bind match="none"/>
         </subform>
         <border><edge presence="hidden"/></border>
         <bind match="none"/>
      </subform>

      <!-- 循环明细行 -->
      <subform layout="row" name="iitem">
         <keep intact="none"/>
         <bind match="dataRef" ref="$.results[*]"/>
         <subform name="Subform1" layout="tb">
            <subform name="Table1" layout="table" columnWidths="...与表头完全一致的列宽...">
               <subform layout="row" name="Row1">
                  <assist role="TR"/>
                  <!-- <field name="..." minH="6mm" access="readOnly"> ... -->
                  <bind match="none"/>
               </subform>
               <keep intact="contentArea"/>
               <bind match="none"/>
            </subform>
            <bind match="none"/>
         </subform>
         <occur max="-1"/>
      </subform>

      <!-- 分组表尾行（TF） -->
      <subform layout="row" name="footer">
         <subform name="Subform1" layout="tb">
            <!-- 合计行 / 当前分组行数 / 签收栏 -->
            <bind match="none"/>
         </subform>
         <assist role="TF"/>
         <border><edge presence="hidden"/></border>
         <bind match="none"/>
      </subform>

      <overflow leader="hhead"/>
      <bind match="none"/>
   </subform>

   <!-- 若为单分组报表（如 TMM_RE010），可省略下方 occur / bind / breakAfter -->
   <occur max="-1"/>
   <bind match="dataRef" ref="$.PrintData[*]"/>
   <breakAfter targetType="pageArea" startNew="1">
      <script>form1.PAGE1.instanceManager.count ne form1.PAGE1.instanceIndex + 1</script>
   </breakAfter>
</subform>
```

---

## 原型 2：多级主从报表（Multi-Level Master-Detail）

适用模板：`TMM_RE001`（`results[*]` → `mats[*]` → `items[*]`）、`RE001`/`RE002`（每页固定 12 行，配 `leader="hd" trailer="ft"`）、`REP13`/`REP14`（`results[*]` → `list[*]`，每页固定 16 或 29 行）。

- 外层 `page1` 绑定 `$.results[*]`，并配带末页保护的 `<breakAfter>`，实现每张单据/分组独立分页。
- 内层 `iitem` 绑定 `$.mats[*]`（或 `$.items[*]` / `$.list[*]`），内部可再嵌套子表或二级循环。
- 母版页 `<pageArea>` 底部（`<contentArea>` 之外）可放置每页固定的免责条款、法律说明或公司 Logo。

---

## 原型 3：A4 多联看板卡 / 网格标签（Multi-Up Kanban Grid，`lr-tb`）

适用模板：`TMM_RE002`（A4 横版 2×3 = 每页 6 张）、`TMM_RE004/005/006/007`（A4 竖版 2×3 = 每页 6 张）、`TMM_RE008`（A4 横版 3×3 = 每页 9 张）、`RE015`。

**尺寸计算公式：** `每行列数 × 单卡宽度 ≤ contentArea.w` 且 `每页行数 × 单卡高度 ≤ contentArea.h`。

| 网格规格 | 纸张方向 | `contentArea` 尺寸 | 单卡 Subform 尺寸（宽 × 高） |
|---|---|---|---|
| 2×3 横版（`TMM_RE002`） | A4 横向 | `w="288.927mm" h="203.2mm"` | `w="144.3mm" h="67.5mm"`（2×144.3=288.6，3×67.5=202.5） |
| 2×3 竖版（`TMM_RE005/007`） | A4 纵向 | `w="204mm" h="292mm"` | `w="102mm" h="97mm"`（2×102=204，3×97=291） |
| 3×3 横版（`TMM_RE008`） | A4 横向 | `w="292.1mm" h="200.025mm"` | `w="97mm" h="66.675mm"`（3×97=291，3×66.675=200.025） |

```xml
<subform name="bodymain" layout="lr-tb" w="289.56mm">
   <bind match="dataRef" ref="$.PrintData[*]"/>
   <subform name="card" w="144.3mm" h="67.5mm">
      <bind match="dataRef" ref="$.results[*]"/>
      <!-- 图层顺序：水印 draw 放最前面（最底层），其次是格子边框 draw，最后是数据 field 与条码 -->
      <occur max="-1"/>
   </subform>
   <overflow target="Page1"/>
   <occur max="-1"/>
   <breakAfter targetType="pageArea" startNew="1">
      <script>form.bodymain.instanceManager.count ne form.bodymain.instanceIndex + 1</script>
   </breakAfter>
</subform>
```

---

## 原型 4：热敏条码贴纸 / 小尺寸标签（Thermal Barcode Label）

适用模板：`REP01_UPN`（`85×36mm`）、`REP02_LOC`（`85×35mm`）、`REP07_SHIFT`（`85×35mm`）、`REP08_TH`（`70×50mm`）、`REP10_VN`（`65×20mm`）、`REP11_UWMS_RES`（`80×60mm`）、`REP12_COUNT_LABEL`（`65×20mm`）、`REP17_UWMS_RES_CN`（`80×60mm`）。

```xml
<pageSet>
   <pageArea name="Page1" id="Page1">
      <contentArea x="1mm" y="1mm" w="78mm" h="58mm"/>
      <medium stock="custom" short="80mm" long="60mm"/>
   </pageArea>
</pageSet>
<subform name="page1" w="78mm" h="58mm">
   <!-- 绝对定位布局（省略 layout 属性）；$.results[*] 中每条记录打印一张标签 -->
   <bind match="dataRef" ref="$.results[*]"/>
   <occur max="-1"/>
</subform>
```

---

## 原型 5：母版固定页眉 + 正文流式表（Master-Page Header Report）

适用模板：`REP04_PICKLIST`、`REP05_IPC`、`RE007`。

- 将每页固定的页眉图形、标题、页码等直接放在 `<pageArea name="Page1">` 内（位于 `contentArea/@y` 上方）。
- 将 `<contentArea x="3.175mm" y="45mm" w="203.2mm" h="245mm"/>` 下移，避免正文表格与母版页眉重叠。
- 母版页中需要随当前页动态变化的抬头字段（如单号、仓位、页次），通过 `xfa.layout.pageContent(...)` 从正文提取并回填（详见 `scripts-and-pagination.md`）。
