# sap-livecycle-xdp

适用于 **Antigravity** 与 **Claude Code** 的通用专属 Skill，用于编写、改造、调试与校验 **Adobe LiveCycle Designer 11.0 / AEM Forms / SAP Adobe Forms（`.xdp` / XFA 3.3）** 表单模板。

内容提炼自 31 个 SAP / 东洋生产环境 Adobe Forms 模板，覆盖分页清单报表、多级主从报表、A4 多联看板卡、热敏条码贴纸以及母版固定页眉流式报表等常见工业单据场景。

## 目录结构

```text
sap-livecycle-xdp/
├── SKILL.md                              # 核心规范、5 类原型选型、XFA 铁律与踩坑清单
├── references/
│   ├── archetypes.md                     # 5 种生产级 XFA 3.3 布局骨架
│   ├── components-and-styling.md         # 纸张预设、边框、QR/Code128/Codabar、富文本、psMap
│   └── scripts-and-pagination.md         # FormCalc 与 JS 配方（分页、pageContent、行数统计、格式化）
└── scripts/
    └── validate_xdp.py                   # 零依赖 Python XDP/XFA 自动校验脚本
```

## 安装方式

### Antigravity（全局）
克隆或复制到 `~/.gemini/config/skills/sap-livecycle-xdp`：

```bash
git clone https://github.com/jh-meng/sap-livecycle-xdp.git ~/.gemini/config/skills/sap-livecycle-xdp
```

### Claude Code（全局）
克隆或复制到 `~/.claude/skills/sap-livecycle-xdp`：

```bash
git clone https://github.com/jh-meng/sap-livecycle-xdp.git ~/.claude/skills/sap-livecycle-xdp
```

## 自动校验脚本用法

```bash
python scripts/validate_xdp.py path/to/template.xdp
```

自动检查 XML 合法性、`contentArea` 与表格 `columnWidths` 总宽对齐、表头元素重叠、未加末页保护的 `breakAfter`、FormCalc 误标为 JS 脚本、CJK 字体缺失 `<psMap>` 映射，以及残留 `<?renderCache.*?>` 指令。
