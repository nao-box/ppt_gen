# パワポ生成スタジオ（Microsoft 365 Copilot 最適化版）

外部ソフトのインストール制限がある会社PCでも、**Microsoft 365 Copilot のコード インタープリター（Python実行機能）**を使って、`template.pptx` ＋ `python-pptx` の決定論的スライド生成をそのまま動かすためのパッケージです。

---

## パッケージの中身（フラット配置）

M365 Copilotは添付ファイルをクラウド上の同一フォルダに展開するため、重要なファイルはすべてルート直下にフラット配置しています。`build_pptx_copilot.py` も同一フォルダ内のテンプレ・画像を自動検出する仕様です。

```text
pptx_studio_m365_copilot/
├── build_pptx_copilot.py            # M365 Copilot用フラット対応ビルドエンジン（--strict検査付き）
├── tech_proposal.pptx               # 5種の型入りテンプレート（2グラフ並列比較含む）
├── tech_proposal.catalog.md         # 使える型とスロット一覧（エージェント登録・添付用）
├── inspect_template.py              # テンプレ更新時にカタログを再生成するスクリプト
├── COPILOT_AGENT_INSTRUCTIONS.txt   # 【やり方B】エージェントビルダーの「指示」欄にそのまま貼るテキスト
├── CHAT_PROMPTS_METHOD_A.md         # 【やり方A】通常チャット用のコピペプロンプト集
├── README_COPILOT.md                # 本マニュアル
└── sample_test/                     # 動作確認用のサンプル素材一式
    ├── resolved_sample.md           # 解決済み原稿サンプル
    ├── tech_memo.md                 # 検討メモ（ダミー）
    ├── loss_comparison.csv          # 損失比較CSV
    ├── efficiency_curve.csv         # 効率カーブCSV
    ├── loss_comparison_sample.png   # サンプルグラフ1
    └── efficiency_curve_sample.png  # サンプルグラフ2
```

---

## やり方A：通常の M365 Copilot チャットで使う（準備ゼロ・すぐ試せる）

1. Microsoft 365 Copilot（Web版 または Teams版）のチャットを開きます。
2. まずは動作確認として、以下の5ファイルをチャットにドラッグ＆ドロップで添付します。
   - `build_pptx_copilot.py`
   - `tech_proposal.pptx`
   - `sample_test/resolved_sample.md`
   - `sample_test/loss_comparison_sample.png`
   - `sample_test/efficiency_curve_sample.png`
3. `CHAT_PROMPTS_METHOD_A.md` の「0. 初回動作確認プロンプト」をコピペして送信します。
4. 生成された `sample_check.pptx` のダウンロードリンクをクリックしてPowerPointで開ければ成功です。

---

## やり方B：専用「Copilotエージェント」を作って毎回ラクにする（おすすめ）

毎回ルールを貼る手間を省くため、M365 Copilot のエージェントビルダーで自分専用エージェントを1つ作ります。

1. M365 Copilot 左メニューの **「エージェントを作成（Create agent）」** を開きます。
2. **「構成（Configure）」** タブを開き、以下を設定します。
   - **名前：** 例 `技術・企画パワポ生成スタジオ`
   - **指示（Instructions）：** `COPILOT_AGENT_INSTRUCTIONS.txt` の中身をそのまま全文コピペ
   - **ナレッジ（Knowledge）：** `tech_proposal.catalog.md` をアップロード（社内OneDrive/SharePoint上のファイル参照も可）
   - **機能（Capabilities）：** **「コード インタープリター（Code Interpreter）」を ON** にする（※これが最重要です）
3. 右上の **「作成（Create）」** を押して保存します。
4. 使うときは、そのエージェントのチャットに **`build_pptx_copilot.py`、`tech_proposal.pptx`、自分のメモ・CSV** を添付して「聞き手・目的・枚数」を伝えるだけで、`--strict` 検査済みの `.pptx` と `resolved.md` のダウンロードリンクが返ってきます。

---

## 運用上の注意点（M365 Copilot特有）

- **生成ファイルはその場でダウンロードする：** チャットセッションが終わるとクラウド上の作業ファイル（`resolved.md` や `.pptx`）は消えるため、必ずローカル（またはOneDrive）に保存してください。
- **Pythonを実行せずテキストだけ返ってきたら：** 「テキスト案ではなく、コード インタープリターで添付の `build_pptx_copilot.py` を実行して `.pptx` のダウンロードリンクを出してください」と追い指示を出してください。
- **自社テンプレートに差し替えたい場合：** `tech_proposal.pptx` の代わりに自社テンプレ（スピーカーノートに `layout: xxx`、各枠に `Alt + F10` で `txt_xxx` / `list_xxx` / `img_xxx` / `tbl_xxx` を設定）を使い、Copilotに「添付の `inspect_template.py` を実行してカタログを作って」と頼めば、PCにPythonがなくてもカタログ更新まで完結します。
