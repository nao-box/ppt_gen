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
img_left: charts/loss_comparison_sample.png
txt_right_caption: ② 負荷率別の変換効率カーブ比較
img_right: charts/efficiency_curve_sample.png
list_bottom:
  - 定格3kW時のスイッチング損失半減（24.0W→11.8W）により全損失を55.0W→38.5Wへ約30%低減
  - 軽負荷域（10〜20%）で＋1.3〜1.9ptの効率改善を達成し、部分負荷稼働が多い顧客装置の発熱・消費電力を抑制
txt_footnote: 出典：社内シミュレーション試算（定格3kW・Ta=40℃条件）
---
layout: left_chart_right_3points
txt_title: 提案方式による小型化と熱設計マージンの見込み
txt_lead: 放熱フィンとリアクトルの小型化により、顧客要求（-25%以上）を上回る体積30%減を実現
img_left: charts/loss_comparison_sample.png
list_right:
  - 全損失の約30%低減により、放熱フィン（ヒートシンク）体積を約35%削減可能
  - スイッチング周波数60kHz化によりリアクトル体積を約25%削減し、筐体全体で30%小型化
  - 熱設計マージンの拡大により、周囲温度50℃環境でのディレーティング条件を緩和可能
txt_footnote: 出典：社内シミュレーション試算（定格3kW・Ta=40℃条件）
---
layout: three_columns
txt_title: 事業化に向けた課題・トレードオフと対策
txt_lead: BOM増とEMIノイズ増加が主要課題であり、部品削減とQ1試作評価で吸収する
txt_col1_title: コスト（BOM影響）
list_col1:
  - SiCデバイス単価はSi-IGBT比約2.2倍（＋1,800円/台）
  - 放熱・磁性部品・筐体の小型化で-1,100円/台を相殺
  - 正味BOM増は＋700円/台に抑制できる見込み
txt_col2_title: 技術リスク（EMI・損失）
list_col2:
  - 高周波化に伴い磁気コア損失は9.5W→11.0Wへ微増
  - dV/dt上昇によるEMIノイズ悪化が最大の技術懸念
  - コモンモードチョーク強化と基板レイアウト最適化で対策
txt_col3_title: 調達・検証計画
list_col3:
  - 量産時のSiCデバイス供給リスクに対し2社購買を確保
  - Q1：試作1号機で損失実測およびEMI予備評価を実施
  - Q2：熱サイクル信頼性試験と主要顧客2社でサンプル評価
txt_footnote: 備考：コスト試算は年産5,000台想定の概算値
---
layout: table_summary
txt_title: 従来方式と提案方式の総合比較
txt_lead: 正味BOMは＋700円増となるが、顧客要求（体積-25%以上）を満たす唯一の現実解
tbl_main:
  headers:
    - 比較項目
    - 従来（Si-IGBT）
    - 提案（SiC 60kHz）
    - 差分・評価
  rows:
    - ["スイッチング周波数", "20 kHz", "60 kHz", "3倍（磁性部品小型化）"]
    - ["全損失（定格3kW）", "55.0 W", "38.5 W", "-16.5 W（約30%低減）"]
    - ["軽負荷効率（10%時）", "94.2 %", "96.1 %", "+1.9 pt（部分負荷に強い）"]
    - ["筐体体積", "基準（100%）", "約70%", "-30%（顧客要求-25%達成）"]
    - ["正味BOMコスト", "基準", "＋700円 / 台", "デバイス増を機構削減で相殺"]
txt_takeaway: 顧客の小型化要求を満たすため、FY2027 Q1の試作1号機による損失・EMI実測フェーズへの着手を承認いただきたい。
txt_footnote: 決定事項：FY2027 Q1試作1号機の予算承認可否
