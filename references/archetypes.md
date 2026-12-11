# XDP Layout Archetypes

Production-proven XFA 3.3 skeletons extracted from 31 SAP/Toyo Adobe Forms templates.

---

## Standard XDP Envelope (Shared by All Archetypes)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<?xfa generator="AdobeLiveCycleDesigner_V11.0.9.20240701.1.52" APIVersion="3.6.24183.0"?>
<xdp:xdp xmlns:xdp="http://ns.adobe.com/xdp/" timeStamp="2026-01-01T00:00:00Z" uuid="REPLACE-WITH-UUID4">
<template xmlns="http://www.xfa.org/schema/xfa-template/3.3/">
   <?formServer defaultPDFRenderFormat acrobat10.0dynamic?>
   <subform name="form1" layout="tb" locale="zh_CN" restoreState="auto">
      <pageSet>
         <pageArea name="Page1" id="Page1">
            <contentArea x="3.175mm" y="3.175mm" w="203.2mm" h="288.925mm"/>
            <medium stock="a4" short="210mm" long="297mm"/>
         </pageArea>
      </pageSet>
      <!-- BODY SUBFORMS HERE -->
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
         <xmpMM:DocumentID>uuid:REPLACE-WITH-UUID4</xmpMM:DocumentID>
      </rdf:Description>
   </rdf:RDF>
</x:xmpmeta>
</xdp:xdp>
```

---

## Archetype 1: Paginated List / Report Table

Used for `TAM_MM007`, `TMM_RE010`, `RE003`, `RE007`, `REP03_PICKLIST_WO`, `REP04_PICKLIST - heads`, `REP06_VMI_PICKLIST`.

**Why this pattern works:** Wrapping `hhead` (`role="TH"`), `iitem`, and `footer` (`role="TF"`) as rows of a single-column outer `table` (`columnWidths="203.2mm"`) lets `<overflow leader="hhead"/>` automatically repeat the entire title + metadata + column header block whenever a single group overflows across pages.

```xml
<subform w="203.2mm" name="PAGE1" layout="tb">
   <subform layout="table" columnWidths="203.2mm" name="table">
      <!-- Repeating Page Header (TH) -->
      <subform layout="row" name="hhead" id="hhead_ID">
         <assist role="TH"/>
         <subform name="hhead" h="30.5mm">
            <!-- Positioned title, date, header fields (y=0..23mm) -->
            <!-- Column header table flush at bottom: y=24mm + h=6.5mm = 30.5mm -->
            <subform name="Table1" layout="table" columnWidths="...sum=203.2mm..." y="24mm">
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

      <!-- Repeating Detail Row -->
      <subform layout="row" name="iitem">
         <keep intact="none"/>
         <bind match="dataRef" ref="$.results[*]"/>
         <subform name="Subform1" layout="tb">
            <subform name="Table1" layout="table" columnWidths="...same widths...">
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

      <!-- Group Footer (TF) -->
      <subform layout="row" name="footer">
         <subform name="Subform1" layout="tb">
            <!-- Totals / Group count / Signature block -->
            <bind match="none"/>
         </subform>
         <assist role="TF"/>
         <border><edge presence="hidden"/></border>
         <bind match="none"/>
      </subform>

      <overflow leader="hhead"/>
      <bind match="none"/>
   </subform>

   <!-- Omit occur/bind/breakAfter below for single-group forms like TMM_RE010 -->
   <occur max="-1"/>
   <bind match="dataRef" ref="$.PrintData[*]"/>
   <breakAfter targetType="pageArea" startNew="1">
      <script>form1.PAGE1.instanceManager.count ne form1.PAGE1.instanceIndex + 1</script>
   </breakAfter>
</subform>
```

---

## Archetype 2: Multi-Level Master-Detail Report

Used for `TMM_RE001` (`results[*]` → `mats[*]` → `items[*]`), `RE001`/`RE002` (12 rows/page with `leader="hd" trailer="ft"`), `REP13`/`REP14` (`results[*]` → `list[*]`, 16 or 29 rows/page).

- Outer `page1` binds `$.results[*]` with guarded `<breakAfter>` per document/group.
- Inner `iitem` binds `$.mats[*]` (or `$.items[*]` / `$.list[*]`), optionally containing nested tables or sub-loops.
- Master Page `<pageArea>` can host persistent bottom legal disclaimers or company logos (`<draw>` outside `<contentArea>`).

---

## Archetype 3: Multi-Up Kanban / Card Grid (`lr-tb`)

Used for `TMM_RE002` (A4 Landscape 2×3 = 6 cards/page), `TMM_RE004/005/006/007` (A4 Portrait 2×3 = 6 cards/page), `TMM_RE008` (A4 Landscape 3×3 = 9 cards/page), `RE015`.

**Geometry math:** `cards_per_row × card_w ≤ contentArea.w` and `cards_per_col × card_h ≤ contentArea.h`.

| Grid | Paper | `contentArea` | Card Subform `w × h` |
|---|---|---|---|
| 2×3 Landscape (`TMM_RE002`) | A4 Landscape | `w="288.927mm" h="203.2mm"` | `w="144.3mm" h="67.5mm"` (2×144.3=288.6, 3×67.5=202.5) |
| 2×3 Portrait (`TMM_RE005/007`) | A4 Portrait | `w="204mm" h="292mm"` | `w="102mm" h="97mm"` (2×102=204, 3×97=291) |
| 3×3 Landscape (`TMM_RE008`) | A4 Landscape | `w="292.1mm" h="200.025mm"` | `w="97mm" h="66.675mm"` (3×97=291, 3×66.675=200.025) |

```xml
<subform name="bodymain" layout="lr-tb" w="289.56mm">
   <bind match="dataRef" ref="$.PrintData[*]"/>
   <subform name="card" w="144.3mm" h="67.5mm">
      <bind match="dataRef" ref="$.results[*]"/>
      <!-- Watermark draw FIRST (bottom z-order), then grid draws, then data fields & barcodes -->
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

## Archetype 4: Thermal / Small Barcode Label

Used for `REP01_UPN` (`85×36mm`), `REP02_LOC` (`85×35mm`), `REP07_SHIFT` (`85×35mm`), `REP08_TH` (`70×50mm`), `REP10_VN` (`65×20mm`), `REP11_UWMS_RES` (`80×60mm`), `REP12_COUNT_LABEL` (`65×20mm`), `REP17_UWMS_RES_CN` (`80×60mm`).

```xml
<pageSet>
   <pageArea name="Page1" id="Page1">
      <contentArea x="1mm" y="1mm" w="78mm" h="58mm"/>
      <medium stock="custom" short="80mm" long="60mm"/>
   </pageArea>
</pageSet>
<subform name="page1" w="78mm" h="58mm">
   <!-- Positioned layout (omit layout attr); each $.results[*] item prints one sticker -->
   <bind match="dataRef" ref="$.results[*]"/>
   <occur max="-1"/>
</subform>
```

---

## Archetype 5: Master-Page Fixed Header + Body Flow

Used for `REP04_PICKLIST`, `REP05_IPC`, `RE007`.

- Place repeating header graphics, titles, and page numbers directly inside `<pageArea name="Page1">` (above `contentArea/@y`).
- Offset `<contentArea x="3.175mm" y="45mm" w="203.2mm" h="245mm"/>` so body tables never collide with the Master Page header.
- Pull dynamic per-page field values from body rows into Master Page fields using `xfa.layout.pageContent(...)` (see `scripts-and-pagination.md`).
