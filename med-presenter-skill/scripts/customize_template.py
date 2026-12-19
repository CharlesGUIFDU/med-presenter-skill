#!/usr/bin/env python3
"""
customize_template.py — Batch-customize med-presenter-skill PPTX master layouts.

Supports both master variants:
  - refined (default): Clean wide-canvas layout (bottom institute bar + top-right cover/closing logos, centered Cover & Closing)
  - classic          : Signature left-rail identity & vertical timeline spine + Closing QR/banners
  - all              : Generate customized copies of BOTH classic and refined templates in one run

Losslessly updates presenter identity, affiliations, emails, AI declaration text,
theme accent color, and branding images across all 9 slide layouts and Slide 1
using direct OOXML manipulation (no PowerPoint installation required).

Usage:
    python scripts/customize_template.py --config config/presenter.local.yaml --output my_refined.pptx
    python scripts/customize_template.py --variant classic --config config/presenter.local.yaml --output my_classic.pptx
    python scripts/customize_template.py --variant all --config config/presenter.local.yaml --output my_templates/
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, Tuple

from lxml import etree

try:
    import yaml
except ImportError:
    yaml = None

try:
    from PIL import Image
except ImportError:
    Image = None

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR.parent / "assets"
VARIANT_TEMPLATES = {
    "refined": ASSETS_DIR / "template_refined.pptx",
    "classic": ASSETS_DIR / "template_classic.pptx",
}

# Media slots in templates (classic-only slots are automatically skipped when not present in refined)
IMAGE_SLOTS = {
    "avatar": [("ppt/media/image1.jpeg", "JPEG"), ("ppt/media/image5.jpeg", "JPEG")],
    "bottom_emblem": [("ppt/media/image2.png", "PNG")],
    "top_logo_right": [("ppt/media/image3.png", "PNG")],
    "top_logo_left": [("ppt/media/image4.png", "PNG")],
    "closing_qr": [("ppt/media/image6.png", "PNG")],
    "closing_banner_1": [("ppt/media/image7.png", "PNG")],
    "closing_banner_2": [("ppt/media/image8.png", "PNG")],
}


def load_config(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    if yaml is None:
        raise RuntimeError("PyYAML is required to read .yaml files. Install via: pip install PyYAML")
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError(f"Invalid config format in {path}")
    return data


def detect_variant(zin: zipfile.ZipFile) -> str:
    """Detect whether the input PPTX is 'classic' (has left-rail presenter box) or 'refined'."""
    if "ppt/slideLayouts/slideLayout1.xml" in zin.namelist():
        raw = zin.read("ppt/slideLayouts/slideLayout1.xml").decode("utf-8", errors="ignore")
        if "文本框 15" in raw or "直接连接符 18" in raw:
            return "classic"
    return "refined"


def set_paragraph_text(p_elem: etree._Element, new_text: str) -> None:
    """Replace all text in an <a:p> while preserving the first run's styling."""
    runs = p_elem.findall(f"{{{A_NS}}}r")
    if not runs:
        return
    for r in runs[1:]:
        p_elem.remove(r)
    t_elem = runs[0].find(f"{{{A_NS}}}t")
    if t_elem is not None:
        t_elem.text = new_text


def hex_lighten(hex_code: str, factor: float = 0.42) -> str:
    """Create a lighter tint of a 6-char hex color for the secondary timeline dot."""
    hc = hex_code.lstrip("#").upper()
    if len(hc) != 6:
        return "91ACE0"
    r, g, b = int(hc[0:2], 16), int(hc[2:4], 16), int(hc[4:6], 16)
    lr = int(r + (255 - r) * factor)
    lg = int(g + (255 - g) * factor)
    lb = int(b + (255 - b) * factor)
    return f"{lr:02X}{lg:02X}{lb:02X}"


def convert_image_bytes(img_path: Path, target_fmt: str) -> bytes:
    raw = img_path.read_bytes()
    if Image is None:
        return raw
    im = Image.open(io.BytesIO(raw))
    buf = io.BytesIO()
    if target_fmt == "JPEG":
        if im.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            im_rgba = im.convert("RGBA")
            bg.paste(im_rgba, mask=im_rgba.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        im.save(buf, format="JPEG", quality=92)
    else:
        im.save(buf, format="PNG")
    return buf.getvalue()


def update_theme_xml(xml_bytes: bytes, cfg: Dict[str, Any]) -> bytes:
    accent = str(cfg.get("preferences", {}).get("accent_hex", "")).lstrip("#").upper()
    if len(accent) != 6:
        return xml_bytes
    root = etree.fromstring(xml_bytes)
    acc1 = root.find(f".//{{{A_NS}}}clrScheme/{{{A_NS}}}accent1/{{{A_NS}}}srgbClr")
    if acc1 is not None:
        acc1.attrib["val"] = accent
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def update_layout_xml(xml_bytes: bytes, layout_num: int, cfg: Dict[str, Any]) -> bytes:
    root = etree.fromstring(xml_bytes)
    pres = cfg.get("presenter", {})
    aff = cfg.get("affiliation", {})
    contact = cfg.get("contact", {})
    ai_cfg = cfg.get("ai_declaration", {})
    pref = cfg.get("preferences", {})

    name_en_full = pres.get("name_en_full")
    name_en_short = pres.get("name_en_short")
    name_zh = pres.get("name_zh")
    degree = pres.get("degree")

    accent = str(pref.get("accent_hex", "")).lstrip("#").upper()
    if len(accent) == 6 and accent != "4874CB":
        light_tint = hex_lighten(accent)
        for clr in root.findall(f".//{{{A_NS}}}srgbClr[@val='91ACE0']"):
            clr.attrib["val"] = light_tint

    for sp in root.findall(f".//{{{P_NS}}}sp"):
        txBody = sp.find(f"{{{P_NS}}}txBody")
        if txBody is None:
            continue
        ps = txBody.findall(f"{{{A_NS}}}p")
        full_box_text = "\n".join("".join(t.text or "" for t in p.findall(f".//{{{A_NS}}}t")) for p in ps)

        # 1. Left-rail presenter box (Classic variant only)
        if "桂润山" in full_box_text or "Runshan Gui" in full_box_text or "R. Gui" in full_box_text:
            for p in ps:
                ptxt = "".join(t.text or "" for t in p.findall(f".//{{{A_NS}}}t")).strip()
                if ptxt == "Runshan Gui" and name_en_full:
                    set_paragraph_text(p, name_en_full)
                elif ptxt == "R. Gui" and name_en_short:
                    set_paragraph_text(p, name_en_short)
                elif ptxt == "桂润山" and name_zh is not None:
                    set_paragraph_text(p, name_zh)
                elif ptxt == "M.D." and degree is not None:
                    set_paragraph_text(p, degree)

        # 2. Bottom affiliation box (Both Classic & Refined)
        elif "Fudan University Shanghai Cancer Center" in full_box_text:
            if layout_num in (1, 9):
                if len(ps) >= 1 and aff.get("cover_line1") is not None:
                    set_paragraph_text(ps[0], aff["cover_line1"])
                if len(ps) >= 2 and aff.get("cover_line2") is not None:
                    set_paragraph_text(ps[1], aff["cover_line2"])
            else:
                if len(ps) >= 1 and aff.get("body_line1") is not None:
                    set_paragraph_text(ps[0], aff["body_line1"])
                if len(ps) >= 2 and aff.get("body_line2") is not None:
                    set_paragraph_text(ps[1], aff["body_line2"])

        # 3. Closing contact emails (Layout 9, Both variants)
        elif layout_num == 9 and "Contact me:" in full_box_text:
            p_primary = contact.get("email_primary")
            p_secondary = contact.get("email_secondary")
            for t in sp.findall(f".//{{{A_NS}}}t"):
                if not t.text:
                    continue
                if "your.name@institution.edu" in t.text and p_primary:
                    t.text = t.text.replace("your.name@institution.edu", p_primary)
                if "your.email@example.com" in t.text and p_secondary is not None:
                    if p_secondary.strip() == "":
                        t.text = t.text.replace("your.email@example.com", "")
                    else:
                        t.text = t.text.replace("your.email@example.com", p_secondary)
                if p_secondary is not None and p_secondary.strip() == "" and t.text.strip() == "or":
                    t.text = ""

        # 4. AI declaration models & tasks (Layout 8, Both variants)
        elif layout_num == 8 and "Large Language Model (LLM)" in full_box_text:
            m1 = ai_cfg.get("model_1")
            m2 = ai_cfg.get("model_2")
            tasks = ai_cfg.get("assisted_tasks")
            for t in sp.findall(f".//{{{A_NS}}}t"):
                if not t.text:
                    continue
                if "Gemini 4 Neon" in t.text and m1:
                    t.text = t.text.replace("Gemini 4 Neon", m1)
                if "DeepSeek-V4.1-Flash" in t.text and m2:
                    t.text = t.text.replace("DeepSeek-V4.1-Flash", m2)
            if tasks and ps:
                p0_txt = "".join(t.text or "" for t in ps[0].findall(f".//{{{A_NS}}}t"))
                if "experimental design, statistical analysis, and manuscript writing" in p0_txt:
                    for t in ps[0].findall(f".//{{{A_NS}}}t"):
                        if t.text == "experimental design":
                            t.text = tasks
                        elif t.text in (", ", "statistical analysis", ", and ", "manuscript writing"):
                            t.text = ""

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def update_slide1_xml(xml_bytes: bytes, cfg: Dict[str, Any], variant: str) -> bytes:
    root = etree.fromstring(xml_bytes)
    pres = cfg.get("presenter", {})
    cov = cfg.get("cover_defaults", {})

    name_en_full = pres.get("name_en_full", "Runshan Gui")
    name_zh = pres.get("name_zh", "桂润山")
    degree = pres.get("degree", "M.D.")
    is_refined = variant == "refined"

    for sp in root.findall(f".//{{{P_NS}}}sp"):
        txBody = sp.find(f"{{{P_NS}}}txBody")
        if txBody is None:
            continue
        ps = txBody.findall(f"{{{A_NS}}}p")
        for p in ps:
            ptxt = "".join(t.text or "" for t in p.findall(f".//{{{A_NS}}}t"))
            if "Main Title of Your Clinical or Biomedical Study" in ptxt and cov.get("title_line1"):
                set_paragraph_text(p, cov["title_line1"])
            elif "Subtitle / Study Cohort or Mechanistic Focus" in ptxt and cov.get("title_line2") is not None:
                set_paragraph_text(p, cov["title_line2"])
            elif "Runshan Gui" in ptxt and "Collaborator" not in ptxt:
                zh_part = f" ({name_zh})" if name_zh else ""
                deg_part = f" {degree}" if degree else ""
                set_paragraph_text(p, f"{name_en_full}{deg_part}{zh_part}")
            elif "Collaborator:" in ptxt and cov.get("collaborator") is not None:
                val = cov["collaborator"].strip()
                prefix = "Collaborator: " if is_refined else "                   Collaborator: "
                set_paragraph_text(p, f"{prefix}{val}" if val else "")
            elif "Supervisor:" in ptxt and cov.get("supervisor_1") is not None:
                val = cov["supervisor_1"].strip()
                prefix = "Supervisor: " if is_refined else "                     Supervisor:  "
                set_paragraph_text(p, f"{prefix}{val}" if val else "")
            elif "Co-Supervisor Name" in ptxt and cov.get("supervisor_2") is not None:
                val = cov["supervisor_2"].strip()
                prefix = "" if is_refined else "                                           "
                set_paragraph_text(p, f"{prefix}{val}" if val else "")

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def customize_pptx(template_path: Path, config_path: Path, output_path: Path) -> None:
    cfg = load_config(config_path)
    cfg_dir = config_path.resolve().parent
    branding = cfg.get("branding_images", {}) or {}

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(template_path, "r") as zin:
        variant = detect_variant(zin)
        zip_entries = set(zin.namelist())

        media_overrides: Dict[str, bytes] = {}
        for slot, targets in IMAGE_SLOTS.items():
            val = str(branding.get(slot, "") or "").strip()
            if not val:
                continue
            active_targets = [(zt, fmt) for (zt, fmt) in targets if zt in zip_entries]
            if not active_targets:
                print(f"[INFO] Slot '{slot}' is not used in '{variant}' variant (skipped).")
                continue
            img_path = Path(val)
            if not img_path.is_absolute():
                img_path = (cfg_dir / img_path).resolve()
            if not img_path.exists():
                print(f"[WARN] Image not found for slot '{slot}': {img_path} (keeping template default)", file=sys.stderr)
                continue
            for zip_target, fmt in active_targets:
                media_overrides[zip_target] = convert_image_bytes(img_path, fmt)
                print(f"[OK] ({variant}) Replaced {zip_target} from {img_path.name}")

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                name = item.filename
                data = zin.read(name)
                if name in media_overrides:
                    data = media_overrides[name]
                elif name == "ppt/theme/theme1.xml":
                    data = update_theme_xml(data, cfg)
                elif name.startswith("ppt/slideLayouts/slideLayout") and name.endswith(".xml"):
                    lnum = int(name.split("slideLayout")[-1].split(".")[0])
                    data = update_layout_xml(data, lnum, cfg)
                elif name == "ppt/slides/slide1.xml":
                    data = update_slide1_xml(data, cfg, variant)
                zout.writestr(name, data)

    print(f"[DONE] Customized '{variant}' template written to: {output_path}")


def resolve_jobs(args: argparse.Namespace, cfg: Dict[str, Any]) -> Tuple[Tuple[Path, Path], ...]:
    if args.template is not None:
        return ((args.template, args.output),)

    variant = args.variant or str(cfg.get("preferences", {}).get("template_variant", "refined")).lower()
    if variant == "all":
        if args.output.suffix.lower() == ".pptx":
            stem = args.output.stem
            parent = args.output.parent
            return (
                (VARIANT_TEMPLATES["classic"], parent / f"{stem}_classic.pptx"),
                (VARIANT_TEMPLATES["refined"], parent / f"{stem}_refined.pptx"),
            )
        return (
            (VARIANT_TEMPLATES["classic"], args.output / "my_template_classic.pptx"),
            (VARIANT_TEMPLATES["refined"], args.output / "my_template_refined.pptx"),
        )

    if variant not in VARIANT_TEMPLATES:
        sys.exit(f"[ERROR] Unknown variant '{variant}'. Choose from: refined, classic, all")
    return ((VARIANT_TEMPLATES[variant], args.output),)


def main() -> None:
    parser = argparse.ArgumentParser(description="Customize med-presenter-skill PPTX master from YAML/JSON config.")
    parser.add_argument("--variant", choices=["refined", "classic", "all"], default=None,
                        help="Master variant to customize (defaults to config preferences.template_variant or 'refined')")
    parser.add_argument("--template", type=Path, default=None, help="Explicit base PPTX template path (overrides --variant)")
    parser.add_argument("--config", type=Path, required=True, help="Path to presenter YAML or JSON config")
    parser.add_argument("--output", type=Path, required=True, help="Output PPTX path (or directory when using --variant all)")
    args = parser.parse_args()

    if not args.config.exists():
        sys.exit(f"[ERROR] Config not found: {args.config}")

    cfg = load_config(args.config)
    jobs = resolve_jobs(args, cfg)
    for tpl, out in jobs:
        if not tpl.exists():
            sys.exit(f"[ERROR] Template not found: {tpl}")
        customize_pptx(tpl, args.config, out)


if __name__ == "__main__":
    main()
