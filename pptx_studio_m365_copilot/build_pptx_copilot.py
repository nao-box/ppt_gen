"""M365 Copilot Code Interpreter optimized deterministic PPTX builder.

Features:
- Flat-folder & auto-discovery: automatically finds template .pptx and chart images
  even when uploaded flat into a cloud sandbox (/mnt/data or current working dir).
- Prefix-based generic slot mapping: txt_*, list_*, img_*, tbl_*, chrome_*.
- Quality guardrails (--strict): blocks unresolved `instruction:` and banned AI-cliche words.
"""
import argparse
import copy
import glob
import json
import os
import re
import sys
from PIL import Image
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

NAVY = RGBColor(0x1B, 0x36, 0x5D)
LIGHT_ROW = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x37)
FONT_NAME = "Meiryo UI"

BANNED_WORDS = [
    "革新的", "劇的", "圧倒的", "抜本的", "画期的",
    "シナジー", "ゲームチェンジャー", "加速させる", "の最大化", "飛躍的", "シームレス",
]


def resolve_file_flat(ref_path: str, search_dirs: list) -> str:
    """Resolve a path in either nested local dirs or flat Copilot sandbox dirs."""
    if not ref_path:
        return ref_path
    if os.path.isabs(ref_path) and os.path.exists(ref_path):
        return ref_path

    # 1. Try relative to each search dir
    for d in search_dirs:
        if not d:
            continue
        cand = os.path.normpath(os.path.join(d, ref_path))
        if os.path.exists(cand):
            return cand

    # 2. Try basename directly in each search dir (flat Copilot upload mode)
    base = os.path.basename(ref_path)
    for d in search_dirs:
        if not d:
            continue
        cand = os.path.join(d, base)
        if os.path.exists(cand):
            return cand

    # 3. Try recursive walk in search dirs for basename
    for d in search_dirs:
        if not d or not os.path.isdir(d):
            continue
        for root, _, files in os.walk(d):
            if base in files:
                return os.path.join(root, base)

    return ref_path


def auto_discover_template(search_dirs: list) -> str:
    """Find a template .pptx automatically if not explicitly provided."""
    for d in search_dirs:
        if not d or not os.path.isdir(d):
            continue
        for p in sorted(glob.glob(os.path.join(d, "*.pptx"))):
            bn = os.path.basename(p).lower()
            if bn.startswith(("output", "deck", "result", "test_", "v1", "v2", "v3", "~$")):
                continue
            try:
                prs = Presentation(p)
                for s in prs.slides:
                    if s.has_notes_slide and "layout:" in s.notes_slide.notes_text_frame.text:
                        return p
            except Exception:
                continue
    return None


def simple_yaml_parse(block: str) -> dict:
    """Fallback YAML parser when PyYAML is not installed."""
    lines = [l.rstrip() for l in block.splitlines() if l.strip() and not l.strip().startswith("#")]
    data = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.startswith(" ") and ":" in line:
            key, val = line.split(":", 1)
            key, val = key.strip(), val.strip()
            if val:
                data[key] = val.strip('"').strip("'")
                i += 1
            else:
                i += 1
                sub_list, sub_dict, mode = [], {}, None
                while i < len(lines) and lines[i].startswith("  "):
                    sub = lines[i].strip()
                    if sub.startswith("- ") and not lines[i].startswith("    "):
                        mode = "list"
                        item = sub[2:].strip()
                        sub_list.append(json.loads(item) if item.startswith("[") and item.endswith("]") else item.strip('"').strip("'"))
                        i += 1
                    elif ":" in sub and not lines[i].startswith("    "):
                        mode = "dict"
                        sk, sv = sub.split(":", 1)
                        sk, sv = sk.strip(), sv.strip()
                        if sv:
                            sub_dict[sk] = sv.strip('"').strip("'")
                            i += 1
                        else:
                            i += 1
                            nested = []
                            while i < len(lines) and lines[i].startswith("    "):
                                ns = lines[i].strip()
                                if ns.startswith("- "):
                                    item = ns[2:].strip()
                                    nested.append(json.loads(item) if item.startswith("[") and item.endswith("]") else item.strip('"').strip("'"))
                                i += 1
                            sub_dict[sk] = nested
                    else:
                        i += 1
                data[key] = sub_list if mode == "list" else sub_dict
        else:
            i += 1
    return data


def parse_markdown_deck(md_path: str) -> tuple:
    with open(md_path, "r", encoding="utf-8") as f:
        text = f.read()

    raw_blocks = re.split(r"^---\s*$", text, flags=re.MULTILINE)
    deck_meta, slides = {}, []
    for block in raw_blocks:
        block = block.strip()
        if not block:
            continue
        parsed = yaml.safe_load(block) if HAS_YAML else simple_yaml_parse(block)
        if not isinstance(parsed, dict):
            continue
        if "layout" in parsed:
            slides.append(parsed)
        elif not slides and "template" in parsed:
            deck_meta.update(parsed)
    return deck_meta, slides


def check_quality(slides_spec: list, strict: bool = False):
    unresolved, banned_hits = [], []

    def scan(slide_idx, key, val):
        if isinstance(val, dict):
            if "instruction" in val:
                unresolved.append(f"Slide {slide_idx} `{key}` に未解決の `instruction:` が残っています")
            for v in val.values():
                scan(slide_idx, key, v)
        elif isinstance(val, list):
            for item in val:
                scan(slide_idx, key, item)
        elif isinstance(val, str):
            for w in BANNED_WORDS:
                if w in val:
                    banned_hits.append(f"Slide {slide_idx} `{key}` に禁止ワード「{w}」を検出")

    for idx, spec in enumerate(slides_spec, start=1):
        for k, v in spec.items():
            if k not in ("layout", "template"):
                scan(idx, k, v)

    if unresolved:
        for m in unresolved:
            print(f"[ERROR] {m}", file=sys.stderr)
        raise ValueError("未解決の instruction が残っています。先に resolved.md を確定させてください。")

    if banned_hits:
        for m in banned_hits:
            print(f"[WARNING] {m}", file=sys.stderr)
        if strict:
            raise ValueError("--strict モードで禁止ワードが検出されました。文言を修正してください。")


def index_template_slides(prs: Presentation) -> dict:
    mapping = {}
    for slide in prs.slides:
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            for line in slide.notes_slide.notes_text_frame.text.splitlines():
                if line.strip().startswith("layout:"):
                    mapping[line.split(":", 1)[1].strip()] = slide
                    break
    return mapping


def clone_template_slide(prs: Presentation, template_slide):
    new_slide = prs.slides.add_slide(prs.slide_layouts[6])
    for shape in template_slide.shapes:
        el = copy.deepcopy(shape._element)
        new_slide.shapes._spTree.insert_element_before(el, "p:extLst")
    return new_slide


def delete_slide(prs: Presentation, index: int):
    sldIdLst = prs.slides._sldIdLst
    sldId = list(sldIdLst)[index]
    prs.part.drop_rel(sldId.rId)
    sldIdLst.remove(sldId)


def find_shape(slide, name: str):
    for shape in slide.shapes:
        if shape.name == name:
            return shape
    return None


def set_shape_text(shape, value, as_list: bool = False):
    tf = shape.text_frame
    base_font, base_align = None, PP_ALIGN.LEFT
    if tf.paragraphs and tf.paragraphs[0].runs:
        r0 = tf.paragraphs[0].runs[0]
        rgb = r0.font.color.rgb if r0.font.color and r0.font.color.type == 1 else DARK_TEXT
        base_font = (r0.font.name, r0.font.size, r0.font.bold, rgb)
        base_align = tf.paragraphs[0].alignment

    tf.clear()
    items = value if isinstance(value, list) else [str(value)]
    is_bullet = as_list or isinstance(value, list)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = base_align
        if is_bullet:
            p.space_after = Pt(8)
            s = str(item)
            text_str = s if s.startswith(("・", "•", "- ")) else f"・{s}"
        else:
            text_str = str(item)
        run = p.add_run()
        run.text = text_str
        if base_font:
            run.font.name = base_font[0] or FONT_NAME
            run.font.size = base_font[1]
            run.font.bold = base_font[2]
            if base_font[3]:
                run.font.color.rgb = base_font[3]


def insert_image_in_frame(slide, frame_shape, img_path: str):
    if not img_path or not os.path.exists(img_path):
        print(f"[WARNING] Image not found: {img_path}", file=sys.stderr)
        set_shape_text(frame_shape, f"[画像未検出: {img_path}]", as_list=False)
        return

    left, top, box_w, box_h = frame_shape.left, frame_shape.top, frame_shape.width, frame_shape.height
    with Image.open(img_path) as im:
        iw, ih = im.size

    scale = min(box_w / iw, box_h / ih)
    disp_w, disp_h = int(iw * scale), int(ih * scale)
    pos_x = int(left + (box_w - disp_w) / 2)
    pos_y = int(top + (box_h - disp_h) / 2)

    sp = frame_shape._element
    sp.getparent().remove(sp)
    slide.shapes.add_picture(img_path, pos_x, pos_y, width=disp_w, height=disp_h)


def insert_table_in_frame(slide, frame_shape, table_data: dict):
    headers = table_data.get("headers", [])
    rows = table_data.get("rows", [])
    if not headers:
        return

    left, top, width, height = frame_shape.left, frame_shape.top, frame_shape.width, frame_shape.height
    sp = frame_shape._element
    sp.getparent().remove(sp)

    table = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, height).table
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = str(h_text)
        r.font.name = FONT_NAME; r.font.size = Pt(12.5); r.font.bold = True; r.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        bg = LIGHT_ROW if r_idx % 2 == 1 else WHITE
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid(); cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx in (0, len(headers) - 1) else PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(val)
            r.font.name = FONT_NAME; r.font.size = Pt(12); r.font.bold = (c_idx == 0); r.font.color.rgb = DARK_TEXT


def build_presentation(md_path: str, template_path: str = None, output_path: str = "output_deck.pptx", strict: bool = False):
    cwd = os.getcwd()
    mnt_data = "/mnt/data" if os.path.isdir("/mnt/data") else None
    search_dirs = [os.path.dirname(os.path.abspath(md_path)), cwd, mnt_data]

    md_resolved = resolve_file_flat(md_path, search_dirs)
    if not os.path.exists(md_resolved):
        raise FileNotFoundError(f"Markdown not found: {md_path}")

    search_dirs[0] = os.path.dirname(os.path.abspath(md_resolved))
    deck_meta, slides_spec = parse_markdown_deck(md_resolved)
    if not slides_spec:
        raise ValueError(f"No valid slides found in {md_resolved}")

    check_quality(slides_spec, strict=strict)

    tpl_resolved = None
    if template_path:
        tpl_resolved = resolve_file_flat(template_path, search_dirs)
    elif "template" in deck_meta:
        tpl_resolved = resolve_file_flat(deck_meta["template"], search_dirs)

    if not tpl_resolved or not os.path.exists(tpl_resolved):
        tpl_resolved = auto_discover_template(search_dirs)

    if not tpl_resolved or not os.path.exists(tpl_resolved):
        raise FileNotFoundError("テンプレート .pptx が見つかりません。tech_proposal.pptx を添付してください。")

    prs = Presentation(tpl_resolved)
    template_map = index_template_slides(prs)
    initial_slide_count = len(prs.slides)

    for idx, spec in enumerate(slides_spec, start=1):
        layout_name = spec["layout"]
        if layout_name not in template_map:
            raise ValueError(f"Slide {idx}: unknown layout '{layout_name}'. Available: {list(template_map.keys())}")

        new_slide = clone_template_slide(prs, template_map[layout_name])
        for key, value in spec.items():
            if key in ("layout", "template") or key.startswith("chrome_"):
                continue
            shape = find_shape(new_slide, key)
            if shape is None:
                print(f"[WARNING] Slide {idx} ({layout_name}): slot '{key}' not found.", file=sys.stderr)
                continue

            if key.startswith("img_"):
                img_rel = value["path"] if isinstance(value, dict) else str(value)
                img_abs = resolve_file_flat(img_rel, search_dirs)
                insert_image_in_frame(new_slide, shape, img_abs)
            elif key.startswith("tbl_"):
                if isinstance(value, dict):
                    insert_table_in_frame(new_slide, shape, value)
            elif key.startswith("list_"):
                set_shape_text(shape, value, as_list=True)
            elif key.startswith("txt_"):
                set_shape_text(shape, value, as_list=False)
            else:
                if isinstance(value, dict) and "headers" in value:
                    insert_table_in_frame(new_slide, shape, value)
                else:
                    set_shape_text(shape, value, as_list=isinstance(value, list))

    for _ in range(initial_slide_count):
        delete_slide(prs, 0)

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    prs.save(output_path)
    print(f"Generated {output_path} ({len(slides_spec)} slides) using {os.path.basename(tpl_resolved)}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="M365 Copilot flat-folder PPTX builder")
    parser.add_argument("markdown", help="Path to resolved Markdown file")
    parser.add_argument("-t", "--template", default=None, help="Optional template .pptx path")
    parser.add_argument("-o", "--output", default="output_deck.pptx", help="Output .pptx path")
    parser.add_argument("--strict", action="store_true", help="Fail build if banned AI-cliche words are detected")
    args = parser.parse_args()
    build_presentation(args.markdown, args.template, args.output, strict=args.strict)


if __name__ == "__main__":
    main()
