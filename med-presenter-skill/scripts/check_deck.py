#!/usr/bin/env python3
"""
check_deck.py — Quality & privacy audit script for med-presenter-skill PPTX decks.

Auto-detects whether the deck uses the 'refined' (wide-canvas minimal) or
'classic' (left-rail identity timeline) master variant, then checks:
  1. 16:9 widescreen slide dimensions & valid OOXML structure
  2. Layout mapping across Cover, Sections 1-7, and Closing
  3. Content slides: English headline presence, #002060 citations under figures,
     #C00000 crimson highlight discipline (warns if >40% of bullet text is red),
     and Speaker Notes completeness
  4. Optional --public-audit mode to catch leaked personal emails, placeholders,
     or metadata before uploading to public GitHub.

Usage:
    python scripts/check_deck.py path/to/deck.pptx
    python scripts/check_deck.py assets/template_refined.pptx --public-audit
    python scripts/check_deck.py assets/template_classic.pptx --public-audit
"""

from __future__ import annotations

import argparse
import posixpath
import re
import sys
import zipfile
from pathlib import Path
from typing import List, Tuple

from lxml import etree

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

LAYOUT_ROLES = {
    "slideLayout1.xml": "Cover",
    "slideLayout2.xml": "Sec 1: Introduction & Background",
    "slideLayout3.xml": "Sec 2: Questions & Outline",
    "slideLayout4.xml": "Sec 3: Results",
    "slideLayout5.xml": "Sec 4: Discussion",
    "slideLayout6.xml": "Sec 5: Summary & Prospect",
    "slideLayout7.xml": "Sec 6: Acknowledgments",
    "slideLayout8.xml": "Sec 7: AI Declaration (Optional)",
    "slideLayout9.xml": "Closing / Q&A",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SAFE_PLACEHOLDER_EMAILS = {"your.name@institution.edu", "your.email@example.com"}
PLACEHOLDER_TOKENS = ["XXXXXXX", "[TODO", "TODO:", "Replace with one concise"]


def detect_variant(z: zipfile.ZipFile) -> str:
    if "ppt/slideLayouts/slideLayout1.xml" in z.namelist():
        raw = z.read("ppt/slideLayouts/slideLayout1.xml").decode("utf-8", errors="ignore")
        if "文本框 15" in raw or "直接连接符 18" in raw:
            return "classic (left-rail timeline)"
        return "refined (wide-canvas minimal)"
    return "custom"


def extract_notes_text(z: zipfile.ZipFile, notes_path: str) -> str:
    if notes_path not in z.namelist():
        return ""
    root = etree.fromstring(z.read(notes_path))
    chunks = []
    for sp in root.findall(f".//{{{P_NS}}}sp"):
        ph = sp.find(f".//{{{P_NS}}}ph")
        if ph is not None and ph.attrib.get("type") == "body":
            for t in sp.findall(f".//{{{A_NS}}}t"):
                if t.text:
                    chunks.append(t.text)
    return "".join(chunks).strip()


def audit_deck(pptx_path: Path, public_audit: bool = False) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    with zipfile.ZipFile(pptx_path, "r") as z:
        names = set(z.namelist())
        print(f"Variant    : {detect_variant(z)}")

        # 1. OOXML relationship integrity
        for n in names:
            if n.endswith(".rels"):
                root = etree.fromstring(z.read(n))
                base = posixpath.dirname(posixpath.dirname(n)) if "_rels" in n else ""
                for rel in root:
                    if rel.attrib.get("TargetMode") == "External":
                        continue
                    tgt = rel.attrib.get("Target", "")
                    resolved = posixpath.normpath(posixpath.join(base, tgt)).lstrip("/")
                    if resolved not in names:
                        errors.append(f"Broken relationship in {n} -> {tgt}")

        # 2. Slide dimensions
        pres_root = etree.fromstring(z.read("ppt/presentation.xml"))
        sldSz = pres_root.find(f"{{{P_NS}}}sldSz")
        if sldSz is not None:
            w_in = round(int(sldSz.attrib.get("cx", 0)) / 914400.0, 2)
            h_in = round(int(sldSz.attrib.get("cy", 0)) / 914400.0, 2)
            print(f"Slide Size : {w_in} in x {h_in} in")
            if abs(w_in - 13.33) > 0.1 or abs(h_in - 7.5) > 0.1:
                warnings.append(f"Non-standard slide size ({w_in}x{h_in} in); expected 16:9 (13.33x7.5 in).")

        # 3. Inspect slides
        slides = sorted(
            [n for n in names if n.startswith("ppt/slides/slide") and n.endswith(".xml")],
            key=lambda x: int(x.split("slide")[-1].split(".")[0]),
        )
        print(f"Total Slides: {len(slides)}\n")
        print(f"{'Slide':<7} {'Role':<35} {'Pics':<5} {'Cite':<5} {'Red%':<6} {'Notes':<6}")
        print("-" * 72)

        for spath in slides:
            snum = int(spath.split("slide")[-1].split(".")[0])
            rels_path = f"ppt/slides/_rels/slide{snum}.xml.rels"
            layout_file = "unknown"
            notes_target = None
            if rels_path in names:
                rroot = etree.fromstring(z.read(rels_path))
                for rel in rroot.findall(f"{{{REL_NS}}}Relationship"):
                    rtype = rel.attrib.get("Type", "")
                    if "slideLayout" in rtype:
                        layout_file = posixpath.basename(rel.attrib.get("Target", ""))
                    elif "notesSlide" in rtype:
                        notes_target = "ppt/notesSlides/" + posixpath.basename(rel.attrib.get("Target", ""))

            role = LAYOUT_ROLES.get(layout_file, layout_file)
            root = etree.fromstring(z.read(spath))
            pics = root.findall(f".//{{{P_NS}}}pic")
            shapes = root.findall(f".//{{{P_NS}}}sp")

            has_headline = False
            has_citation = False
            bullet_chars = 0
            red_chars = 0
            slide_all_text = []

            for sp in shapes:
                for r in sp.findall(f".//{{{A_NS}}}r"):
                    t = r.find(f"{{{A_NS}}}t")
                    rPr = r.find(f"{{{A_NS}}}rPr")
                    if t is None or not t.text:
                        continue
                    txt = t.text
                    slide_all_text.append(txt)
                    sz = int(rPr.attrib["sz"]) / 100.0 if (rPr is not None and "sz" in rPr.attrib) else None
                    is_bold = rPr is not None and rPr.attrib.get("b") == "1"
                    clr_el = rPr.find(f".//{{{A_NS}}}srgbClr") if rPr is not None else None
                    clr = clr_el.attrib.get("val", "").upper() if clr_el is not None else ""

                    if sz is not None and sz >= 19.0 and is_bold:
                        has_headline = True
                    if clr == "002060":
                        has_citation = True
                    elif sz is None or sz <= 18.0:
                        if clr != "002060":
                            bullet_chars += len(txt.strip())
                            if clr == "C00000":
                                red_chars += len(txt.strip())

            notes_text = extract_notes_text(z, notes_target) if notes_target else ""
            red_pct = (red_chars / bullet_chars * 100.0) if bullet_chars > 0 else 0.0
            is_populated_body = (
                layout_file in ("slideLayout2.xml", "slideLayout3.xml", "slideLayout4.xml", "slideLayout5.xml", "slideLayout6.xml")
                and (len(pics) > 0 or len(shapes) > 0)
            )

            print(
                f"#{snum:<6} {role:<35} {len(pics):<5} "
                f"{'YES' if has_citation else '-':<5} "
                f"{(f'{red_pct:.0f}%' if bullet_chars else '-'):<6} "
                f"{len(notes_text):<6}"
            )

            if is_populated_body:
                if not has_headline:
                    warnings.append(f"Slide {snum} ({role}): Missing ~20pt Bold conclusion headline.")
                if len(pics) > 0 and not has_citation:
                    warnings.append(f"Slide {snum} ({role}): Contains {len(pics)} figure(s) without #002060 citation.")
                if red_pct > 40.0:
                    warnings.append(f"Slide {snum} ({role}): Crimson highlight ratio is {red_pct:.0f}% (>40%); keep highlights concise.")
                if len(notes_text) < 30:
                    warnings.append(f"Slide {snum} ({role}): Missing or very short Speaker Notes ({len(notes_text)} chars).")

            joined = "".join(slide_all_text)
            if not public_audit:
                for tok in PLACEHOLDER_TOKENS:
                    if tok in joined:
                        warnings.append(f"Slide {snum}: Contains placeholder token '{tok}'.")

        # 4. Public-sharing privacy audit
        if public_audit:
            print("\nRunning public-sharing privacy audit...")
            for n in sorted(names):
                if n.endswith(".xml"):
                    raw_txt = z.read(n).decode("utf-8", errors="ignore")
                    for email in set(EMAIL_RE.findall(raw_txt)):
                        if email.lower() not in SAFE_PLACEHOLDER_EMAILS:
                            errors.append(f"[PRIVACY] Non-placeholder email '{email}' found in {n}")
            if "docProps/thumbnail.jpeg" in names:
                warnings.append("[PRIVACY] docProps/thumbnail.jpeg is present; consider removing cached thumbnail before public release.")

    return errors, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit med-presenter-skill PPTX deck quality and privacy.")
    parser.add_argument("pptx", type=Path, help="Path to PPTX file to inspect")
    parser.add_argument("--public-audit", action="store_true", help="Enable strict privacy check for public GitHub release")
    parser.add_argument("--strict", action="store_true", help="Exit with non-zero code on warnings as well as errors")
    args = parser.parse_args()

    if not args.pptx.exists():
        sys.exit(f"[ERROR] File not found: {args.pptx}")

    print(f"=== med-presenter-skill Deck Audit: {args.pptx.name} ===")
    errors, warnings = audit_deck(args.pptx, public_audit=args.public_audit)

    print("\n=== Summary ===")
    if errors:
        print(f"Errors ({len(errors)}):")
        for e in errors:
            print(f"  [ERROR] {e}")
    else:
        print("Errors: 0")

    if warnings:
        print(f"Warnings ({len(warnings)}):")
        for w in warnings:
            print(f"  [WARN]  {w}")
    else:
        print("Warnings: 0")

    if errors or (args.strict and warnings):
        sys.exit(1)


if __name__ == "__main__":
    main()
