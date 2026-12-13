"""Scan a template .pptx and auto-generate a <template>.catalog.md specification for AI & humans."""
import argparse
import math
import os
from pptx import Presentation

PREFIX_DESC = {
    "txt_": "単文テキスト",
    "list_": "箇条書きリスト",
    "img_": "画像・グラフ枠",
    "tbl_": "ネイティブ表枠",
}


def get_base_font_pt(shape, default_pt=14.0) -> float:
    if not shape.has_text_frame:
        return default_pt
    for p in shape.text_frame.paragraphs:
        for r in p.runs:
            if r.font.size:
                return r.font.size.pt
        if p.font.size:
            return p.font.size.pt
    return default_pt


def estimate_capacity(shape, prefix: str) -> str:
    w_in = shape.width / 914400.0
    h_in = shape.height / 914400.0

    if prefix == "img_":
        ratio = w_in / h_in if h_in > 0 else 1.0
        # Recommend matplotlib figsize proportional to box (width ~6.0 in)
        fig_w = round(w_in, 1)
        fig_h = round(h_in, 1)
        return f"推奨figsize=({fig_w}, {fig_h}), 縦横比={ratio:.2f}:1"

    if prefix == "tbl_":
        return f"表領域 ({w_in:.1f} x {h_in:.1f} inch) — headers + rows(4〜6行目安)"

    pt = get_base_font_pt(shape)
    # Full-width Japanese char is roughly pt/72 inches wide; leave margin for safety
    usable_w = max(w_in - 0.28, 0.5)
    usable_h = max(h_in - 0.16, 0.3)
    chars_per_line = max(5, int((usable_w * 72.0) / (pt * 1.05)))
    line_height_pt = pt * 1.45
    max_lines = max(1, int((usable_h * 72.0) / line_height_pt))

    if prefix == "list_":
        items = max(2, min(5, max_lines // 2))
        chars_per_item = int(chars_per_line * 1.4)
        return f"目安: {items}項目程度 × 各{chars_per_item}字以内 (フォント{pt:.0f}pt)"
    else:
        total_chars = int(chars_per_line * min(max_lines, 2) * 0.9)
        return f"目安: {total_chars}字以内 ({min(max_lines, 2)}行想定, フォント{pt:.0f}pt)"


def parse_notes_meta(slide) -> tuple:
    layout_name = None
    description = ""
    if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
        for line in slide.notes_slide.notes_text_frame.text.splitlines():
            s = line.strip()
            if s.startswith("layout:"):
                layout_name = s.split(":", 1)[1].strip()
            elif s.startswith("description:"):
                description = s.split(":", 1)[1].strip()
    return layout_name, description


def inspect_template(template_path: str, output_path: str = None):
    prs = Presentation(template_path)
    if output_path is None:
        stem, _ = os.path.splitext(template_path)
        output_path = stem + ".catalog.md"

    rel_name = os.path.basename(template_path)
    lines = [
        f"# Template Catalog: `{rel_name}`",
        "",
        "このファイルは `engine/inspect_template.py` によりテンプレートから自動生成されています。",
        "`draft.md` / `resolved.md` を作成する際は、以下に記載された `layout` 名とスロット名のみを使用してください。",
        "",
        "## スロット命名規則（プレフィックス）",
        "- `txt_*`: 単文テキスト（文字列）",
        "- `list_*`: 箇条書き（YAMLリスト `- 項目`）",
        "- `img_*`: 画像・グラフ（パス文字列、または `draft.md` では `path` + `instruction`）",
        "- `tbl_*`: 表（`headers` と `rows`）",
        "",
    ]

    found_layouts = 0
    for idx, slide in enumerate(prs.slides, start=1):
        layout_name, desc = parse_notes_meta(slide)
        if not layout_name:
            continue
        found_layouts += 1
        lines.append(f"## layout: `{layout_name}`")
        if desc:
            lines.append(f"- **用途:** {desc}")
        lines.append("- **利用可能スロット:**")

        slots = []
        for shape in slide.shapes:
            name = shape.name
            if name.startswith("chrome_"):
                continue
            matched_prefix = next((p for p in PREFIX_DESC if name.startswith(p)), None)
            if matched_prefix:
                cap = estimate_capacity(shape, matched_prefix)
                slots.append((shape.top, shape.left, name, PREFIX_DESC[matched_prefix], cap))

        slots.sort(key=lambda x: (x[0], x[1]))
        for _, _, name, kind, cap in slots:
            lines.append(f"  - `{name}` ({kind} / {cap})")
        lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated catalog: {output_path} ({found_layouts} layouts)")


def main():
    parser = argparse.ArgumentParser(description="Inspect template .pptx and generate .catalog.md")
    parser.add_argument("template", help="Path to template .pptx")
    parser.add_argument("-o", "--output", default=None, help="Output catalog .md path")
    args = parser.parse_args()
    inspect_template(args.template, args.output)


if __name__ == "__main__":
    main()
