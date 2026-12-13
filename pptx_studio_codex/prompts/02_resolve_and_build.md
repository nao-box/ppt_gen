# 原稿解決・グラフ生成・初回ビルドプロンプト

`draft.md` の構成が固まったら、以下をCodexに送信してください。

---
`AGENTS.md` と `templates/tech_proposal.catalog.md` を厳守し、`projects/【202612_new_theme】/draft.md` の `instruction:` をすべて解決してください。
1. グラフ指示があれば `projects/【202612_new_theme】/charts/` にPNGを生成
2. 確定原稿を `projects/【202612_new_theme】/resolved.md` に保存
3. `python engine/build_pptx.py projects/【202612_new_theme】/resolved.md -o projects/【202612_new_theme】/output/v1.pptx --strict` を実行してエラー・警告がないことを確認
