# sap-livecycle-xdp

Universal Agent Skill for **Antigravity** and **Claude Code** to author, adapt, debug, and validate **Adobe LiveCycle Designer 11.0 / AEM Forms / SAP Adobe Forms (`.xdp` / XFA 3.3)** templates.

Distilled from 31 production SAP/Toyo Adobe Forms templates covering paginated list reports, multi-level master-detail forms, A4 multi-up kanban cards, thermal barcode labels, and master-page header flows.

## Contents

```text
sap-livecycle-xdp/
├── SKILL.md                              # Core instructions, archetype selection, XFA rules & pitfalls
├── references/
│   ├── archetypes.md                     # 5 production XFA 3.3 structural skeletons
│   ├── components-and-styling.md         # Page presets, borders, QR/Code128/Codabar, rich text, psMap
│   └── scripts-and-pagination.md         # FormCalc & JS recipes (breaks, pageContent, counts, formats)
└── scripts/
    └── validate_xdp.py                   # Zero-dependency Python XDP/XFA validator
```

## Installation

### Antigravity (Global)
Clone or copy this repository into `~/.gemini/config/skills/sap-livecycle-xdp`:

```bash
git clone https://github.com/jh-meng/sap-livecycle-xdp.git ~/.gemini/config/skills/sap-livecycle-xdp
```

### Claude Code (Global)
Clone or copy this repository into `~/.claude/skills/sap-livecycle-xdp`:

```bash
git clone https://github.com/jh-meng/sap-livecycle-xdp.git ~/.claude/skills/sap-livecycle-xdp
```

## Validator Usage

```bash
python scripts/validate_xdp.py path/to/template.xdp
```

Checks XML well-formedness, `contentArea` vs `columnWidths` alignment, header overlaps, unguarded `breakAfter` (trailing blank page), FormCalc-in-JS mismatches, missing CJK `<psMap>` mappings, and stale `<?renderCache.*?>` processing instructions.
