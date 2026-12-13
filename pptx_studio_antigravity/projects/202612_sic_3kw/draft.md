---
template: ../../templates/tech_proposal.pptx
---
layout: cover
txt_title: 次世代3kW電源ユニット 小型・高効率化テーマ提案
txt_subtitle: SiC適用＋高周波化による体積30%削減のフィージビリティ検討
txt_meta: 2026年12月 ｜ 電源開発研究部（汎用スタジオ検証サンプル）
---
layout: two_charts_compare
txt_title: 損失内訳と負荷率別効率の比較（Si-IGBT vs SiC）
txt_lead: 定格損失を約30%低減し、特に軽負荷域（10〜20%）で＋1.3〜1.9ptの効率改善を確認
txt_left_caption: ① 定格3kW時の損失内訳比較
img_left:
  path: charts/loss_comparison.png
  instruction: data/loss_comparison.csv から従来(Si-IGBT)と提案(SiC)の積み上げ棒グラフを生成せよ（合計値ラベル付き、figsize=(5.9, 3.55)）。
txt_right_caption: ② 負荷率別の変換効率カーブ比較
img_right:
  path: charts/efficiency_curve.png
  instruction: data/efficiency_curve.csv から負荷率(10〜100%)に対する変換効率の折れ線グラフを生成せよ（マーカー・主要点ラベル付き、figsize=(5.9, 3.55)）。
list_bottom:
  instruction: notes/tech_memo.md と2つのCSVに基づき、定格損失低減と軽負荷効率改善の2点から設計・顧客価値の要点を箇条書き2点でまとめよ。
txt_footnote: 出典：社内シミュレーション試算（定格3kW・Ta=40℃条件）
---
layout: left_chart_right_3points
txt_title: 提案方式による小型化と熱設計マージンの見込み
txt_lead: 放熱フィンとリアクトルの小型化により、顧客要求（-25%以上）を上回る体積30%減を実現
img_left: charts/loss_comparison.png
list_right:
  instruction: notes/tech_memo.md の「提案方式の優位性」から体積削減・熱設計上の要点を3つ抽出せよ（各45字以内、数値を含めること）。
txt_footnote: 出典：社内シミュレーション試算（定格3kW・Ta=40℃条件）
---
layout: three_columns
txt_title: 事業化に向けた課題・トレードオフと対策
txt_lead: BOM増とEMIノイズ増加が主要課題であり、部品削減とQ1試作評価で吸収する
txt_col1_title: コスト（BOM影響）
list_col1:
  instruction: notes/tech_memo.md からコスト面の数値と相殺要因を箇条書き3点で整理せよ。
txt_col2_title: 技術リスク（EMI・損失）
list_col2:
  instruction: notes/tech_memo.md から高周波化に伴う技術的懸念と対策を箇条書き3点で整理せよ。
txt_col3_title: 調達・検証計画
list_col3:
  instruction: notes/tech_memo.md から調達リスクとFY2027 Q1〜Q2の検証ステップを箇条書き3点で整理せよ。
txt_footnote: 備考：コスト試算は年産5,000台想定の概算値
---
layout: table_summary
txt_title: 従来方式と提案方式の総合比較
txt_lead: 正味BOMは＋700円増となるが、顧客要求（体積-25%以上）を満たす唯一の現実解
tbl_main:
  instruction: notes/tech_memo.md と data/loss_comparison.csv に基づき、「比較項目」「従来(Si-IGBT)」「提案(SiC 60kHz)」「差分・評価」の4列で5行の比較表を作成せよ。
txt_takeaway:
  instruction: notes/tech_memo.md に基づき、事業部長に向けたQ1試作着手の承認依頼メッセージを1文（60字以内）で作成せよ。
txt_footnote: 決定事項：FY2027 Q1試作1号機の予算承認可否
