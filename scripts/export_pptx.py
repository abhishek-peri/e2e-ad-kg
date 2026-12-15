#!/usr/bin/env python3
"""Pure-Python 16:9 PowerPoint (.pptx) exporter for e2e-ad-kg 6-slide decks.

Converts any decks/<slug>.json (+ local figures in assets/decks/<slug>/) into a
clean, editable Apple-inspired 16:9 OOXML .pptx file — zero external packages
required (uses only Python stdlib zipfile + xml).

Usage:
  python3 scripts/export_pptx.py paper/diffusiondrive
  python3 scripts/export_pptx.py --all
"""

from __future__ import annotations

import argparse
import html
import json
import struct
import sys
import zipfile
from pathlib import Path
from typing import Any

from kg_lib import kg_root
from math_fmt import parse_math_runs

# 16:9 widescreen slide dimensions in EMU (13.333 in x 7.5 in)
SLIDE_W = 12192000
SLIDE_H = 6858000
EMU_PER_IN = 914400


def _esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def _image_dimensions(path: Path) -> tuple[int, int]:
    """Read pixel (width, height) natively for PNG, JPEG, or WebP without Pillow."""
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        return max(1, w), max(1, h)
    if data.startswith(b"\xff\xd8"):
        idx = 2
        while idx < len(data) - 9:
            if data[idx] != 0xFF:
                idx += 1
                continue
            marker = data[idx + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[idx + 5 : idx + 9])
                return max(1, w), max(1, h)
            if marker == 0xD9:
                break
            if idx + 4 > len(data):
                break
            seg_len = struct.unpack(">H", data[idx + 2 : idx + 4])[0]
            idx += 2 + seg_len
    return 1600, 900


def _textbox(
    sp_id: int,
    x: int,
    y: int,
    w: int,
    h: int,
    paragraphs: list[tuple[Any, ...]],
    fill_hex: str | None = None,
    border_hex: str | None = None,
) -> str:
    """Create a DrawingML text box with native auto-fit and rich math runs.

    Each paragraph tuple:
      (text, font_pt, bold, color_hex, is_bullet)
      or optional 6th element math_mode in {False, "inline", "equation"}.
    """
    p_xml: list[str] = []
    for para in paragraphs:
        text, pt, bold, color, is_bullet = para[:5]
        math_mode = para[5] if len(para) > 5 else False
        if not text:
            continue
        sz = pt * 100
        b_attr = ' b="1"' if bold else ""
        if is_bullet:
            ppr = '<a:pPr marL="228600" indent="-171450"><a:spcBef><a:spcPts val="350"/></a:spcBef><a:buChar char="•"/></a:pPr>'
        else:
            ppr = '<a:pPr><a:spcBef><a:spcPts val="250"/></a:spcBef></a:pPr>'

        typeface = "Cambria Math" if math_mode == "equation" else "Helvetica Neue"
        if math_mode:
            runs = parse_math_runs(str(text), full_equation=(math_mode == "equation"))
        else:
            runs = [(str(text), "normal")]

        r_xml: list[str] = []
        for rtxt, rstyle in runs:
            if not rtxt:
                continue
            baseline = ""
            if rstyle == "sup":
                baseline = ' baseline="30000"'
            elif rstyle == "sub":
                baseline = ' baseline="-25000"'
            r_xml.append(
                f'<a:r><a:rPr lang="en-US" sz="{sz}"{b_attr}{baseline} dirty="0">'
                f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
                f'<a:latin typeface="{typeface}"/></a:rPr>'
                f"<a:t>{_esc(rtxt)}</a:t></a:r>"
            )
        p_xml.append(f"<a:p>{ppr}{''.join(r_xml)}</a:p>")
    if not p_xml:
        p_xml.append("<a:p/>")

    fill_xml = f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>' if fill_hex else "<a:noFill/>"
    ln_xml = (
        f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{border_hex}"/></a:solidFill></a:ln>'
        if border_hex
        else "<a:ln><a:noFill/></a:ln>"
    )
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{sp_id}" name="Box {sp_id}"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 4000"/></a:avLst></a:prstGeom>'
        f"{fill_xml}{ln_xml}</p:spPr>"
        f'<p:txBody><a:bodyPr wrap="square" lIns="114300" tIns="76200" rIns="114300" bIns="76200">'
        f'<a:normAutofit/></a:bodyPr><a:lstStyle/>{"".join(p_xml)}</p:txBody></p:sp>'
    )


def _picture(sp_id: int, rel_id: str, x: int, y: int, max_w: int, max_h: int, img_w: int, img_h: int) -> str:
    scale = min(max_w / img_w, max_h / img_h)
    w = int(img_w * scale)
    h = int(img_h * scale)
    ox = x + (max_w - w) // 2
    oy = y + (max_h - h) // 2
    return (
        f'<p:pic><p:nvPicPr><p:cNvPr id="{sp_id}" name="Image {sp_id}"/>'
        f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
        f'<p:blipFill><a:blip r:embed="{rel_id}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
        f'<p:spPr><a:xfrm><a:off x="{ox}" y="{oy}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
    )


def _table(sp_id: int, x: int, y: int, w: int, h: int, headers: list[str], rows: list[list[str]]) -> str:
    ncols = max(1, len(headers))
    col_w = w // ncols
    grid_cols = "".join(f'<a:gridCol w="{col_w}"/>' for _ in range(ncols))

    def make_row(cells: list[str], is_header: bool) -> str:
        row_h = 360000 if is_header else 320000
        fill = "1D1D1F" if is_header else "FFFFFF"
        txt_col = "FFFFFF" if is_header else "1D1D1F"
        bold = ' b="1"' if is_header else ""
        tcs = []
        for idx in range(ncols):
            val = cells[idx] if idx < len(cells) else ""
            tcs.append(
                f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p>'
                f'<a:r><a:rPr lang="en-US" sz="1200"{bold}><a:solidFill><a:srgbClr val="{txt_col}"/></a:solidFill>'
                f'<a:latin typeface="Helvetica Neue"/></a:rPr><a:t>{_esc(val)}</a:t></a:r>'
                f'</a:p></a:txBody><a:tcPr><a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>'
                f'<a:lnB w="6350"><a:solidFill><a:srgbClr val="D2D2D7"/></a:solidFill></a:lnB></a:tcPr></a:tc>'
            )
        return f'<a:tr h="{row_h}">{"".join(tcs)}</a:tr>'

    all_rows = [make_row(headers, True)] + [make_row(r, False) for r in rows[:7]]
    return (
        f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{sp_id}" name="Table {sp_id}"/>'
        f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
        f'<p:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></p:xfrm>'
        f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
        f'<a:tbl><a:tblPr firstRow="1"/><a:tblGrid>{grid_cols}</a:tblGrid>{"".join(all_rows)}</a:tbl>'
        f"</a:graphicData></a:graphic></p:graphicFrame>"
    )


def _slide_xml(shapes_xml: str, footer_text: str, slide_num: int) -> str:
    footer = _textbox(
        990,
        int(0.55 * EMU_PER_IN),
        int(6.95 * EMU_PER_IN),
        int(10.5 * EMU_PER_IN),
        int(0.38 * EMU_PER_IN),
        [(footer_text, 10, False, "86868B", False)],
    )
    num_box = _textbox(
        991,
        int(11.6 * EMU_PER_IN),
        int(6.95 * EMU_PER_IN),
        int(1.2 * EMU_PER_IN),
        int(0.38 * EMU_PER_IN),
        [(f"{slide_num} / 6", 10, True, "86868B", False)],
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="F5F5F7"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
        f'<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f"{shapes_xml}{footer}{num_box}</p:spTree></p:cSld>"
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
    )


def export_deck_to_pptx(root: Path, deck_path: Path, out_path: Path) -> Path:
    deck = json.loads(deck_path.read_text(encoding="utf-8"))
    slides = deck["slides"]
    s1 = slides["title"]
    s2 = slides["motivation"]
    s3 = slides["method_overview"]
    s4 = slides["method_details"]
    s5 = slides["experiments"]
    s6 = slides["takeaways"]

    footer = f"{s1.get('venue') or deck['node_id']}  ·  {s1.get('title', '')[:70]}"
    media_files: list[tuple[str, bytes]] = []  # (ppt/media/imgN.ext, bytes)
    slide_rels: list[list[tuple[str, str]]] = [[] for _ in range(6)]
    slide_xmls: list[str] = []

    def attach_fig(slide_idx: int, fig: dict[str, Any] | None, sp_id: int, x: int, y: int, w: int, h: int) -> str:
        if not isinstance(fig, dict) or not fig.get("path"):
            return ""
        img_path = root / fig["path"]
        if not img_path.exists() or img_path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            return ""
        ext = ".jpg" if img_path.suffix.lower() in (".jpg", ".jpeg") else ".png"
        m_idx = len(media_files) + 1
        media_name = f"image{m_idx}{ext}"
        media_files.append((f"ppt/media/{media_name}", img_path.read_bytes()))
        rel_id = f"rId{len(slide_rels[slide_idx]) + 2}"
        slide_rels[slide_idx].append((rel_id, f"../media/{media_name}"))
        iw, ih = _image_dimensions(img_path)
        pic_xml = _picture(sp_id, rel_id, x, y, w, h - int(0.35 * EMU_PER_IN), iw, ih)
        cap_xml = _textbox(
            sp_id + 1, x, y + h - int(0.32 * EMU_PER_IN), w, int(0.32 * EMU_PER_IN),
            [(str(fig.get("caption") or "")[:120], 9, False, "6E6E73", False)],
        )
        return pic_xml + cap_xml

    # Slide 1 — Title & Guiding Question
    sh1 = (
        _textbox(10, int(0.8 * EMU_PER_IN), int(0.9 * EMU_PER_IN), int(11.7 * EMU_PER_IN), int(0.5 * EMU_PER_IN),
                 [(s1.get("venue") or "E2E Autonomous Driving Brief", 14, True, "007AFF", False)])
        + _textbox(11, int(0.8 * EMU_PER_IN), int(1.5 * EMU_PER_IN), int(11.7 * EMU_PER_IN), int(1.7 * EMU_PER_IN),
                   [(s1["title"], 32, True, "1D1D1F", False), (s1.get("subtitle", ""), 18, False, "424245", False)])
        + _textbox(12, int(0.8 * EMU_PER_IN), int(3.4 * EMU_PER_IN), int(11.7 * EMU_PER_IN), int(0.6 * EMU_PER_IN),
                   [(s1.get("authors", ""), 13, False, "6E6E73", False)])
        + _textbox(13, int(0.8 * EMU_PER_IN), int(4.4 * EMU_PER_IN), int(11.7 * EMU_PER_IN), int(1.8 * EMU_PER_IN),
                   [("GUIDING QUESTION", 11, True, "007AFF", False), (s1["guiding_question"], 20, True, "1D1D1F", False)],
                   fill_hex="FFFFFF")
    )
    slide_xmls.append(_slide_xml(sh1, footer, 1))

    # Slide 2 — Motivation
    has_f2 = bool(s2.get("figure") and (root / s2["figure"].get("path", "")).exists())
    text_w2 = int(6.4 * EMU_PER_IN) if has_f2 else int(11.7 * EMU_PER_IN)
    p2 = [("Why It Matters", 15, True, "007AFF", False)]
    p2 += [(b, 14, False, "1D1D1F", True) for b in s2.get("why_important", [])]
    p2 += [("Where Prior Work Breaks", 15, True, "FF3B30", False)]
    p2 += [(b, 14, False, "1D1D1F", True) for b in s2.get("prior_limitations", [])]
    p2 += [("What's Different Here", 15, True, "34C759", False)]
    p2 += [(b, 14, False, "1D1D1F", True) for b in s2.get("key_difference", [])]
    sh2 = (
        _textbox(20, int(0.65 * EMU_PER_IN), int(0.45 * EMU_PER_IN), int(12.0 * EMU_PER_IN), int(0.6 * EMU_PER_IN),
                 [("Motivation", 26, True, "1D1D1F", False)])
        + _textbox(21, int(0.65 * EMU_PER_IN), int(1.15 * EMU_PER_IN), text_w2, int(5.5 * EMU_PER_IN), p2, fill_hex="FFFFFF")
        + (attach_fig(1, s2.get("figure"), 22, int(7.25 * EMU_PER_IN), int(1.15 * EMU_PER_IN), int(5.4 * EMU_PER_IN), int(5.5 * EMU_PER_IN)) if has_f2 else "")
    )
    slide_xmls.append(_slide_xml(sh2, footer, 2))

    # Slide 3 — Method Overview (with dedicated full-width Core Formulation card)
    has_f3 = bool(s3.get("figure") and (root / s3["figure"].get("path", "")).exists())
    has_eq3 = bool(str(s3.get("core_equation") or "").strip())
    body_h3 = int(4.55 * EMU_PER_IN) if has_eq3 else int(5.55 * EMU_PER_IN)
    p3: list[tuple[Any, ...]] = [
        (s3.get("one_liner", ""), 14, True, "1D1D1F", False),
        (f"Input: {s3.get('inputs', '')}", 12, False, "424245", False),
        (f"Output: {s3.get('outputs', '')}", 12, False, "424245", False),
        ("Key Modules", 13, True, "007AFF", False),
    ] + [(m, 12, False, "1D1D1F", True, "inline") for m in s3.get("modules", [])]
    sh3 = (
        _textbox(30, int(0.65 * EMU_PER_IN), int(0.45 * EMU_PER_IN), int(12.0 * EMU_PER_IN), int(0.6 * EMU_PER_IN),
                 [("Method Overview", 26, True, "1D1D1F", False)])
        + _textbox(31, int(0.65 * EMU_PER_IN), int(1.12 * EMU_PER_IN),
                   int(5.65 * EMU_PER_IN) if has_f3 else int(12.0 * EMU_PER_IN), body_h3, p3, fill_hex="FFFFFF")
        + (attach_fig(2, s3.get("figure"), 32, int(6.5 * EMU_PER_IN), int(1.12 * EMU_PER_IN), int(6.15 * EMU_PER_IN), body_h3) if has_f3 else "")
    )
    if has_eq3:
        eq_str = str(s3["core_equation"]).strip()
        eq_pt = 14 if len(eq_str) <= 78 else (12 if len(eq_str) <= 125 else 11)
        sh3 += _textbox(
            34,
            int(0.65 * EMU_PER_IN),
            int(5.82 * EMU_PER_IN),
            int(12.0 * EMU_PER_IN),
            int(0.95 * EMU_PER_IN),
            [
                ("CORE FORMULATION", 9, True, "007AFF", False),
                (eq_str, eq_pt, False, "1D1D1F", False, "equation"),
            ],
            fill_hex="F0F5FF",
            border_hex="C5D9FF",
        )
    slide_xmls.append(_slide_xml(sh3, footer, 3))

    # Slide 4 — Method Details & Training
    has_f4 = bool(s4.get("figure") and (root / s4["figure"].get("path", "")).exists())
    p4: list[tuple[Any, ...]] = [("Core Mechanism", 15, True, "007AFF", False)]
    p4 += [(b, 13, False, "1D1D1F", True, "inline") for b in s4.get("key_mechanism", [])]
    p4 += [("Pre / Mid / Post-Training Stages", 15, True, "AF52DE", False)]
    p4 += [(b, 13, False, "1D1D1F", True, "inline") for b in s4.get("training_stages", [])]
    if s4.get("losses"):
        p4 += [("Losses & Supervision", 14, True, "FF9500", False)]
        p4 += [(b, 12, False, "424245", True, "inline") for b in s4.get("losses", [])]
    sh4 = (
        _textbox(40, int(0.65 * EMU_PER_IN), int(0.45 * EMU_PER_IN), int(12.0 * EMU_PER_IN), int(0.6 * EMU_PER_IN),
                 [("Method Details & Training", 26, True, "1D1D1F", False)])
        + _textbox(41, int(0.65 * EMU_PER_IN), int(1.15 * EMU_PER_IN),
                   int(6.2 * EMU_PER_IN) if has_f4 else int(12.0 * EMU_PER_IN), int(5.55 * EMU_PER_IN), p4, fill_hex="FFFFFF")
        + (attach_fig(3, s4.get("figure"), 42, int(7.05 * EMU_PER_IN), int(1.15 * EMU_PER_IN), int(5.6 * EMU_PER_IN), int(5.55 * EMU_PER_IN)) if has_f4 else "")
    )
    slide_xmls.append(_slide_xml(sh4, footer, 4))

    # Slide 5 — Experiments & Insights
    has_f5 = bool(s5.get("figure") and (root / s5["figure"].get("path", "")).exists())
    tbl = s5.get("table")
    p5 = [(f"Benchmarks: {', '.join(s5.get('benchmarks', []))}", 13, True, "007AFF", False)]
    p5 += [(b, 13, False, "1D1D1F", True) for b in s5.get("key_insights", [])]
    sh5 = _textbox(50, int(0.65 * EMU_PER_IN), int(0.45 * EMU_PER_IN), int(12.0 * EMU_PER_IN), int(0.6 * EMU_PER_IN),
                   [("Experimental Design & Insights", 26, True, "1D1D1F", False)])
    if tbl and tbl.get("headers") and tbl.get("rows"):
        tbl_w = int(6.4 * EMU_PER_IN) if has_f5 else int(12.0 * EMU_PER_IN)
        sh5 += _textbox(51, int(0.65 * EMU_PER_IN), int(1.15 * EMU_PER_IN), tbl_w, int(2.3 * EMU_PER_IN), p5, fill_hex="FFFFFF")
        sh5 += _table(52, int(0.65 * EMU_PER_IN), int(3.6 * EMU_PER_IN), tbl_w, int(3.1 * EMU_PER_IN), tbl["headers"], tbl["rows"])
        if has_f5:
            sh5 += attach_fig(4, s5.get("figure"), 53, int(7.25 * EMU_PER_IN), int(1.15 * EMU_PER_IN), int(5.4 * EMU_PER_IN), int(5.55 * EMU_PER_IN))
    else:
        sh5 += _textbox(51, int(0.65 * EMU_PER_IN), int(1.15 * EMU_PER_IN),
                        int(6.2 * EMU_PER_IN) if has_f5 else int(12.0 * EMU_PER_IN), int(5.55 * EMU_PER_IN), p5, fill_hex="FFFFFF")
        if has_f5:
            sh5 += attach_fig(4, s5.get("figure"), 53, int(7.05 * EMU_PER_IN), int(1.15 * EMU_PER_IN), int(5.6 * EMU_PER_IN), int(5.55 * EMU_PER_IN))
    slide_xmls.append(_slide_xml(sh5, footer, 5))

    # Slide 6 — Strengths, Limitations & Discussion
    p6_left = [("Key Takeaways & Strengths", 16, True, "34C759", False)]
    p6_left += [(b, 14, False, "1D1D1F", True) for b in s6.get("strengths", [])]
    if s6.get("engineering_verdict"):
        p6_left += [("Engineering Verdict", 14, True, "007AFF", False), (s6["engineering_verdict"], 13, False, "424245", False)]
    p6_right = [("Limitations & Failure Modes", 16, True, "FF3B30", False)]
    p6_right += [(b, 14, False, "1D1D1F", True) for b in s6.get("limitations", [])]
    sh6 = (
        _textbox(60, int(0.65 * EMU_PER_IN), int(0.45 * EMU_PER_IN), int(12.0 * EMU_PER_IN), int(0.6 * EMU_PER_IN),
                 [("Strengths, Limitations & Discussion", 26, True, "1D1D1F", False)])
        + _textbox(61, int(0.65 * EMU_PER_IN), int(1.15 * EMU_PER_IN), int(5.85 * EMU_PER_IN), int(4.15 * EMU_PER_IN), p6_left, fill_hex="FFFFFF")
        + _textbox(62, int(6.8 * EMU_PER_IN), int(1.15 * EMU_PER_IN), int(5.85 * EMU_PER_IN), int(4.15 * EMU_PER_IN), p6_right, fill_hex="FFFFFF")
        + _textbox(63, int(0.65 * EMU_PER_IN), int(5.5 * EMU_PER_IN), int(12.0 * EMU_PER_IN), int(1.25 * EMU_PER_IN),
                   [("DISCUSSION QUESTION", 11, True, "007AFF", False), (s6.get("discussion_question", ""), 16, True, "1D1D1F", False)],
                   fill_hex="FFFFFF")
    )
    slide_xmls.append(_slide_xml(sh6, footer, 6))

    # Assemble minimal valid OOXML .pptx package
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        slide_ct = "".join(
            f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            for i in range(1, 7)
        )
        zf.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Default Extension="png" ContentType="image/png"/>'
            '<Default Extension="jpg" ContentType="image/jpeg"/>'
            '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
            '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
            '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
            '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
            f"{slide_ct}</Types>",
        )
        zf.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
            "</Relationships>",
        )
        sld_id_lst = "".join(f'<p:sldId id="{256 + i}" r:id="rId{i + 2}"/>' for i in range(6))
        zf.writestr(
            "ppt/presentation.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
            f'<p:sldIdLst>{sld_id_lst}</p:sldIdLst>'
            f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}" type="screen16x9"/>'
            f'<p:notesSz cx="{SLIDE_H}" cy="{SLIDE_W}"/></p:presentation>',
        )
        pres_rels = (
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
            + "".join(
                f'<Relationship Id="rId{i + 2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i + 1}.xml"/>'
                for i in range(6)
            )
        )
        zf.writestr(
            "ppt/_rels/presentation.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{pres_rels}</Relationships>',
        )
        zf.writestr(
            "ppt/slideMasters/slideMaster1.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr/></p:spTree></p:cSld>'
            '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
            '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>',
        )
        zf.writestr(
            "ppt/slideMasters/_rels/slideMaster1.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
            "</Relationships>",
        )
        zf.writestr(
            "ppt/slideLayouts/slideLayout1.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank">'
            '<p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr/></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>',
        )
        zf.writestr(
            "ppt/slideLayouts/_rels/slideLayout1.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
            "</Relationships>",
        )
        zf.writestr(
            "ppt/theme/theme1.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="AppleMinimal">'
            '<a:themeElements><a:clrScheme name="AppleMinimal">'
            '<a:dk1><a:srgbClr val="1D1D1F"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
            '<a:dk2><a:srgbClr val="424245"/></a:dk2><a:lt2><a:srgbClr val="F5F5F7"/></a:lt2>'
            '<a:accent1><a:srgbClr val="007AFF"/></a:accent1><a:accent2><a:srgbClr val="AF52DE"/></a:accent2>'
            '<a:accent3><a:srgbClr val="34C759"/></a:accent3><a:accent4><a:srgbClr val="FF9500"/></a:accent4>'
            '<a:accent5><a:srgbClr val="FF3B30"/></a:accent5><a:accent6><a:srgbClr val="8E8E93"/></a:accent6>'
            '<a:hlink><a:srgbClr val="007AFF"/></a:hlink><a:folHlink><a:srgbClr val="AF52DE"/></a:folHlink>'
            "</a:clrScheme>"
            '<a:fontScheme name="AppleMinimal"><a:majorFont><a:latin typeface="Helvetica Neue"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
            '<a:minorFont><a:latin typeface="Helvetica Neue"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
            '<a:fmtScheme name="AppleMinimal"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
            '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
            '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
            '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>'
            "</a:themeElements></a:theme>",
        )
        for idx, sxml in enumerate(slide_xmls):
            zf.writestr(f"ppt/slides/slide{idx + 1}.xml", sxml)
            rels_xml = (
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                + "".join(
                    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{tgt}"/>'
                    for rid, tgt in slide_rels[idx]
                )
            )
            zf.writestr(
                f"ppt/slides/_rels/slide{idx + 1}.xml.rels",
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rels_xml}</Relationships>',
            )
        for mpath, mbytes in media_files:
            zf.writestr(mpath, mbytes)

    return out_path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Export 6-slide JSON decks to editable 16:9 .pptx files")
    parser.add_argument("node_id", nargs="?", default="", help="Node ID e.g. paper/diffusiondrive")
    parser.add_argument("--all", action="store_true", help="Export all decks/*.json")
    parser.add_argument("--out-dir", default="", help="Output directory (default: built/pptx/)")
    args = parser.parse_args(argv)

    root = kg_root()
    out_dir = Path(args.out_dir) if args.out_dir else (root / "built" / "pptx")

    deck_paths: list[Path] = []
    if args.all:
        deck_paths = sorted((root / "decks").glob("*.json")) if (root / "decks").exists() else []
    elif args.node_id:
        slug = args.node_id.split("/")[-1]
        cand = root / "decks" / f"{slug}.json"
        if not cand.exists():
            print(f"Deck not found: {cand}", file=sys.stderr)
            sys.exit(1)
        deck_paths = [cand]
    else:
        parser.print_help()
        sys.exit(1)

    for dp in deck_paths:
        out_p = export_deck_to_pptx(root, dp, out_dir / f"{dp.stem}.pptx")
        print(f"Exported {out_p}")


if __name__ == "__main__":
    main()
