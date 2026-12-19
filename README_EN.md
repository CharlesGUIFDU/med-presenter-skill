# med-presenter-skill

> An open-source Agent Skill and dual-variant 9-layout PowerPoint master system for clinical and biomedical research presentations.  
> [中文说明文档](README.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

`med-presenter-skill` packages a cohesive clinical/biomedical presentation master system, bilingual assertion-evidence slide conventions, figure-reuse fidelity rules, and spoken presenter-note workflows into a portable Agent Skill compatible with **Claude Code, Antigravity, Cursor, and Codex**.

Inspired by the modular architecture and source-fidelity philosophy of [hwzhou4a/scientific-presenter](https://github.com/hwzhou4a/scientific-presenter).

---

## Two Built-in Master Variants (Refined vs. Classic)

Install once and switch seamlessly between two 16:9 9-layout master designs:

| Feature | **Refined (Default, Wide-Canvas Minimal)** | **Classic (Left-Rail Identity Timeline)** |
|---|---|---|
| Template file | `assets/template_refined.pptx` | `assets/template_classic.pptx` |
| Left personal rail (avatar, name, spine) | Removed for a wider `12.43 in` content canvas | Preserved for strong personal/lab branding |
| Bottom institute bar | Emblem + 2-line affiliation, cleanly left-aligned | Emblem + 2-line affiliation |
| Top-right dual logos | Cover & Closing slides only | Cover & Closing slides only |
| Cover & Closing alignment | Centered titles, presenter/supervisor lines, and contact email; QR/social banners removed | Original asymmetric cover; QR & lab banner slots on Closing |
| Best for | International conferences, symposium talks, universal reuse | Thesis defenses, domestic seminars, lab meetings |

---

## Highlights

- **9-Layout Clinical Research Master**: Cover, 7 structured academic sections (`Introduction & Background`, `Questions & Outline`, `Results`, `Discussion`, `Summary & Prospect`, `Acknowledgments`, and optional `Declaration of generative AI and AI-assisted technologies`), plus Closing Q&A.
- **Scenario Presets**: Full 7-section research talk (`full-research`), streamlined `journal-club`, and `lab-progress` updates.
- **Bilingual Default + International Conference English Mode (`mode: en`)**:
  - Concise conclusion-driven English headlines (`20pt Bold Arial`)
  - Original high-resolution figures reused first; every text box, citation, and highlight remains natively editable
  - Hollow purple callout boxes (`#7030A0`) + white patches to mask orphaned source panel letters
  - Centered deep-navy citations (`#002060`, `12pt Arial`) directly beneath each figure
  - Concise Chinese takeaways with restrained crimson bold keywords (`#C00000`) — or full English via `mode: en`
  - Automatic conversational Speaker Notes on every body slide
- **One-Command Personalization**: Customize `refined`, `classic`, or `all` templates losslessly from a single YAML config via `scripts/customize_template.py`.

---

## Quick Start

### 1. Install the Skill
Copy the inner `med-presenter-skill/` directory into your agent's skills folder:
- **Antigravity**: `~/.gemini/config/skills/med-presenter-skill/`
- **Claude Code**: `~/.claude/skills/med-presenter-skill/`
- **Cursor / Codex**: `.cursor/skills/med-presenter-skill/` or `.codex/skills/med-presenter-skill/`

### 2. Customize Presenter Info & Branding
```bash
cd med-presenter-skill
pip install -r scripts/requirements.txt

cp config/presenter.example.yaml config/presenter.local.yaml
# Edit config/presenter.local.yaml with your own name, affiliation, emails, accent color, and logo paths

# Generate Refined (default), Classic, or BOTH:
python scripts/customize_template.py --variant refined --config config/presenter.local.yaml --output my_refined.pptx
python scripts/customize_template.py --variant classic --config config/presenter.local.yaml --output my_classic.pptx
python scripts/customize_template.py --variant all     --config config/presenter.local.yaml --output my_templates/
```

### 3. Run Deck Quality & Privacy Audit
```bash
python scripts/check_deck.py assets/template_refined.pptx --public-audit --strict
python scripts/check_deck.py assets/template_classic.pptx --public-audit --strict
```

---

## License

Released under the [MIT License](LICENSE). Contributions and institutional theme presets are welcome via Pull Request.
