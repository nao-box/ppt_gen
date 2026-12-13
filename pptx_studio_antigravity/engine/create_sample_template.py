"""Generate templates/tech_proposal.pptx with 5 prefix-named generic layouts."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

NAVY = RGBColor(0x1B, 0x36, 0x5D)
TEAL = RGBColor(0x00, 0x7A, 0x87)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x37)
MUTED_TEXT = RGBColor(0x64, 0x74, 0x8B)
LIGHT_BG = RGBColor(0xF4, 0xF6, 0xF9)
TINT_TEAL = RGBColor(0xE6, 0xF4, 0xF5)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT_NAME = "Meiryo UI"


def add_box(slide, name, left, top, width, height, text, font_size,
            bold=False, color=DARK_TEXT, align=PP_ALIGN.LEFT,
            fill_color=None, border_color=None, v_anchor=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.name = name
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()

    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = v_anchor
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.06)
    tf.margin_bottom = Inches(0.06)

    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_NAME
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return shape


def add_header_chrome(slide):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.name = "chrome_top_bar"
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    add_box(slide, "txt_title", Inches(0.6), Inches(0.26), Inches(12.13), Inches(0.52),
            "スライドタイトル", 23, bold=True, color=NAVY)

    add_box(slide, "txt_lead", Inches(0.6), Inches(0.84), Inches(12.13), Inches(0.60),
            "ここに1スライド1主張のキーメッセージが入ります", 14, bold=True,
            color=DARK_TEXT, fill_color=LIGHT_BG, v_anchor=MSO_ANCHOR.MIDDLE)

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.84), Inches(0.08), Inches(0.60))
    accent.name = "chrome_lead_accent"
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    add_box(slide, "txt_footnote", Inches(0.6), Inches(6.98), Inches(12.13), Inches(0.32),
            "出典・注記", 10, bold=False, color=MUTED_TEXT)


def build_template(output_path=None):
    if output_path is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_path = os.path.join(base, "templates", "tech_proposal.pptx")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- 1. cover ---
    s1 = prs.slides.add_slide(blank)
    s1.notes_slide.notes_text_frame.text = "layout: cover\ndescription: 表紙スライド"
    side = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.45), Inches(7.5))
    side.name = "chrome_cover_side"
    side.fill.solid()
    side.fill.fore_color.rgb = NAVY
    side.line.fill.background()

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(2.25), Inches(1.4), Inches(0.08))
    accent.name = "chrome_cover_accent"
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    add_box(s1, "txt_title", Inches(1.1), Inches(2.5), Inches(11.0), Inches(1.4),
            "プレゼンテーションタイトル", 34, bold=True, color=NAVY)
    add_box(s1, "txt_subtitle", Inches(1.1), Inches(4.0), Inches(10.5), Inches(0.9),
            "サブタイトル・検討概要", 18, color=DARK_TEXT)
    add_box(s1, "txt_meta", Inches(1.1), Inches(5.8), Inches(10.5), Inches(0.6),
            "2026年12月 ｜ 部署名", 13, color=MUTED_TEXT)

    # --- 2. left_chart_right_3points ---
    s2 = prs.slides.add_slide(blank)
    s2.notes_slide.notes_text_frame.text = "layout: left_chart_right_3points\ndescription: 左にグラフ・図、右に要点3つを並べる基本型"
    add_header_chrome(s2)

    add_box(s2, "img_left", Inches(0.6), Inches(1.68), Inches(6.2), Inches(5.05),
            "[画像・グラフ挿入枠: img_left]", 12, color=MUTED_TEXT,
            align=PP_ALIGN.CENTER, fill_color=LIGHT_BG, border_color=BORDER_GRAY,
            v_anchor=MSO_ANCHOR.MIDDLE)
    add_box(s2, "list_right", Inches(7.1), Inches(1.68), Inches(5.63), Inches(5.05),
            "・要点1\n・要点2\n・要点3", 15, color=DARK_TEXT,
            fill_color=WHITE, border_color=BORDER_GRAY)

    # --- 3. two_charts_compare (User's requested layout!) ---
    s3 = prs.slides.add_slide(blank)
    s3.notes_slide.notes_text_frame.text = "layout: two_charts_compare\ndescription: 2つのグラフを左右に並べて比較し、下段に考察・要点をまとめる型"
    add_header_chrome(s3)

    # Left chart block
    add_box(s3, "txt_left_caption", Inches(0.6), Inches(1.64), Inches(5.9), Inches(0.42),
            "① 左グラフ見出し", 13, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, fill_color=NAVY, v_anchor=MSO_ANCHOR.MIDDLE)
    add_box(s3, "img_left", Inches(0.6), Inches(2.08), Inches(5.9), Inches(3.55),
            "[左グラフ挿入枠: img_left]", 12, color=MUTED_TEXT,
            align=PP_ALIGN.CENTER, fill_color=LIGHT_BG, border_color=BORDER_GRAY,
            v_anchor=MSO_ANCHOR.MIDDLE)

    # Right chart block
    add_box(s3, "txt_right_caption", Inches(6.83), Inches(1.64), Inches(5.9), Inches(0.42),
            "② 右グラフ見出し", 13, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, fill_color=TEAL, v_anchor=MSO_ANCHOR.MIDDLE)
    add_box(s3, "img_right", Inches(6.83), Inches(2.08), Inches(5.9), Inches(3.55),
            "[右グラフ挿入枠: img_right]", 12, color=MUTED_TEXT,
            align=PP_ALIGN.CENTER, fill_color=LIGHT_BG, border_color=BORDER_GRAY,
            v_anchor=MSO_ANCHOR.MIDDLE)

    # Bottom takeaway / comparison bullets
    add_box(s3, "list_bottom", Inches(0.6), Inches(5.78), Inches(12.13), Inches(1.08),
            "・比較から得られる考察1\n・比較から得られる考察2", 13, bold=False, color=DARK_TEXT,
            fill_color=TINT_TEAL, border_color=TEAL, v_anchor=MSO_ANCHOR.MIDDLE)

    # --- 4. three_columns ---
    s4 = prs.slides.add_slide(blank)
    s4.notes_slide.notes_text_frame.text = "layout: three_columns\ndescription: 3つの観点（コスト・リスク・計画など）を並列整理する型"
    add_header_chrome(s4)

    col_w = Inches(3.85)
    gap = Inches(0.29)
    start_x = Inches(0.6)
    for idx in range(3):
        x = start_x + idx * (col_w + gap)
        add_box(s4, f"txt_col{idx+1}_title", x, Inches(1.68), col_w, Inches(0.54),
                f"カラム{idx+1}見出し", 14.5, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, fill_color=NAVY, v_anchor=MSO_ANCHOR.MIDDLE)
        add_box(s4, f"list_col{idx+1}", x, Inches(2.22), col_w, Inches(4.5),
                "・項目1\n・項目2\n・項目3", 13.5, color=DARK_TEXT,
                fill_color=LIGHT_BG, border_color=BORDER_GRAY)

    # --- 5. table_summary ---
    s5 = prs.slides.add_slide(blank)
    s5.notes_slide.notes_text_frame.text = "layout: table_summary\ndescription: 比較表と意思決定向け結論バーを配置するまとめ型"
    add_header_chrome(s5)

    add_box(s5, "tbl_main", Inches(0.6), Inches(1.68), Inches(12.13), Inches(3.92),
            "[比較表挿入枠: tbl_main]", 12, color=MUTED_TEXT,
            align=PP_ALIGN.CENTER, fill_color=LIGHT_BG, border_color=BORDER_GRAY,
            v_anchor=MSO_ANCHOR.MIDDLE)
    add_box(s5, "txt_takeaway", Inches(0.6), Inches(5.82), Inches(12.13), Inches(0.95),
            "結論・ネクストアクション", 14, bold=True, color=NAVY,
            fill_color=TINT_TEAL, border_color=TEAL, v_anchor=MSO_ANCHOR.MIDDLE)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    print(f"Saved template: {output_path}")


if __name__ == "__main__":
    build_template()
