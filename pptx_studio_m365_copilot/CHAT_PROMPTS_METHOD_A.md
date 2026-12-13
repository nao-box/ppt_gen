# やり方A：M365 Copilot チャット用プロンプト集

エージェントを作らず、通常の Microsoft 365 Copilot チャットにファイルを添付して実行する場合のコピペ用プロンプトです。

---

## 0. 初回動作確認プロンプト（まずはこれから）

**添付するファイル（5つ）：**
- `build_pptx_copilot.py`
- `tech_proposal.pptx`
- `sample_test/resolved_sample.md`
- `sample_test/loss_comparison_sample.png`
- `sample_test/efficiency_curve_sample.png`

**送信するプロンプト：**
```text
必ずコード インタープリター（Python）を実行してください。
添付した `build_pptx_copilot.py` を使い、以下のコマンド相当の処理を実行して `.pptx` を生成し、ダウンロードリンクを出力してください。

python build_pptx_copilot.py resolved_sample.md -t tech_proposal.pptx -o sample_check.pptx --strict
```

---

## 1. 新規資料の生成プロンプト（メモ＋CSV → グラフ作図＋パワポ生成）

**添付するファイル：**
- `build_pptx_copilot.py`
- `tech_proposal.pptx`
- `tech_proposal.catalog.md`
- 自分のメモ（例：`tech_memo.md`）とデータ（例：`loss_comparison.csv`, `efficiency_curve.csv`）

**送信するプロンプト（【 】を書き換え）：**
```text
必ずコード インタープリター（Python）を使って作業し、最終的に `.pptx` のダウンロードリンクを出力してください。

【条件】
- 聞き手：【例：事業部長（非専門）】
- 目的：【例：FY2027 Q1試作予算の承認を得る】
- 枚数目安：【例：5枚（2枚目は two_charts_compare で2つのCSVを並列比較）】
- 禁止ワード：革新的、劇的、圧倒的、抜本的、画期的、シナジー、ゲームチェンジャー、加速させる、〜の最大化、飛躍的、シームレス
- 添付資料にない数値・主張は創作せず `[要根拠]` と書くこと。

【手順】
1. 添付の `tech_proposal.catalog.md` にある `layout` とスロット名だけを使い、確定原稿 `resolved.md` を作成する。
2. 添付のCSVから統一配色（濃紺 #1B365D、青緑 #007A87、灰 #64748B、dpi=220）でPNGグラフを作成する（日本語フォントがなければ英語ラベル）。
3. 添付の `build_pptx_copilot.py` を `--strict` 付きで実行して `output_v1.pptx` を生成する。
4. `output_v1.pptx` と `resolved.md` の両方のダウンロードリンクを提示する。
```

---

## 2. ピンポイント修正プロンプト（修正ガチャ防止）

**添付するファイル：**
- `build_pptx_copilot.py`、`tech_proposal.pptx`、前回の `resolved.md`（同じチャット内なら再添付不要な場合あり）

**送信するプロンプト：**
```text
必ずコード インタープリターで `build_pptx_copilot.py --strict` を再実行してください。
`resolved.md` の以下の箇所だけ修正し、指定箇所以外のスライドや文章は1文字も変更しないでください。

- 対象スライド：【例：2枚目（two_charts_compare）】
- 修正箇所：【例：list_bottom の2項目目】
- 修正指示：【例：「部分負荷稼働が多い」を「24時間待機が多い」に変更し、40字以内に収める】

修正後、`output_v2.pptx` と更新版 `resolved.md` のダウンロードリンクを出力してください。
```

---

## 3. 順番入れ替え・A/B案作成プロンプト

```text
必ずコード インタープリターで `build_pptx_copilot.py --strict` を再実行してください。
`resolved.md` の文章は1文字も変えず、3枚目と4枚目のスライド順だけを入れ替えて `output_v2_reordered.pptx` を生成し、ダウンロードリンクを出力してください。
```
