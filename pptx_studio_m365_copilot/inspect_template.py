"""Scan a template .pptx and auto-generate <template>.catalog.md."""
import argparse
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
        return f"推奨figsize=({round(w_in, 1)}, {round(h_in, 1)}), 縦横比={ratio:.2f}:1"
    if prefix == "tbl_":
        return f"表領域 ({w_in:.1f} x {h_in:.1f} inch) — headers + rows(4〜6行目安)"
    pt = get_base_font_pt(shape)
    usable_w = max(w_in - 0.28, 0.5)
    usable_h = max(h_in - 0.16, 0.3)
    chars_per_line = max(5, int((usable_w * 72.0) / (pt * 1.05)))
    max_lines = max(1, int((usable_h * 72.0) / (pt * 1.45)))
    if prefix == "list_":
        items = max(2, min(5, max_lines // 2))
        return f"目安: {items}項目程度 × 各{int(chars_per_line * 1.4)}字以内 (フォント{pt:.0f}pt)"
    return f"目安: {int(chars_per_line * min(max_lines, 2) * 0.9)}字以内 ({min(max_lines, 2)}行想定, フォント{pt:.0f}pt)"

def inspect_template(template_path: str, output_path: str = None):
    prs = Presentation(template_path)
    if output_path is None:
        output_path = os.path.splitext(template_path)[0] + ".catalog.md"
    lines = [
        f"# Template Catalog: `{os.path.basename(template_path)}`",
        "",
        "以下に記載された `layout` 名とスロット名（`txt_*`, `list_*`, `img_*`, `tbl_*`）のみを使用してください。",
        "",
    ]
    count = 0
    for slide in prs.slides:
        layout_name, desc = None, ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            for line in slide.notes_slide.notes_text_frame.text.splitlines():
                s = line.strip()
                if s.startswith("layout:"):
                    layout_name = s.split(":", 1)[1].strip()
                elif s.startswith("description:"):
                    desc = s.split(":", 1)[1].strip()
        if not layout_name:
            continue
        count += 1
        lines.append(f"## layout: `{layout_name}`")
        if desc:
            lines.append(f"- **用途:** {desc}")
        lines.append("- **利用可能スロット:**")
        slots = []
        for shape in slide.shapes:
            if shape.name.startswith("chrome_"):
                continue
            mp = next((p for p in PREFIX_DESC if shape.name.startswith(p)), None)
            if mp:
                slots.append((shape.top, shape.left, shape.name, PREFIX_DESC[mp], estimate_capacity(shape, mp)))
        slots.sort(key=lambda x: (x[0], x[1]))
        for _, _, name, kind, cap in slots:
            lines.append(f"  - `{name}` ({kind} / {cap})")
        lines.append("")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated catalog: {output_path} ({count} layouts)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("-o", "--output", default=None)
    args = ap.parse_args()
    inspect_template(args.template, args.output)
