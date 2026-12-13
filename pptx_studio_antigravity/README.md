# パワポ生成スタジオ（pptx-studio）汎用構成キット

「共通エンジン（`engine/`）」「テンプレート群（`templates/`）」「案件フォルダ（`projects/`）」を分離した汎用構成です。
新しいスライドの型が増えても、**図形名プレフィックス規則＋カタログ自動生成**によりスクリプトを書き換えずに使い回せます。

## フォルダ構成

```text
pptx_studio/
├── AGENTS.md                        # 全案件共通の文体ルール・カタログ参照ルール
├── requirements.txt                 # 依存パッケージ一覧
├── engine/
│   ├── build_pptx.py                # 汎用ビルドスクリプト（txt_/list_/img_/tbl_自動判別）
│   ├── inspect_template.py          # テンプレを解析し .catalog.md を自動生成
│   └── create_sample_template.py    # サンプルテンプレ生成用（参考）
├── templates/
│   ├── tech_proposal.pptx           # 5種の型（2グラフ並列比較 two_charts_compare 入り）
│   └── tech_proposal.catalog.md     # inspect_template.py で自動生成された仕様書
└── projects/
    └── 202612_sic_3kw/              # 検証用案件フォルダ（案件ごとにコピーして増やす）
        ├── data/                    # CSV（loss_comparison.csv / efficiency_curve.csv）
        ├── notes/                   # 検討メモ（tech_memo.md）
        ├── charts/                  # グラフPNG出力先
        ├── draft.md                 # 指示入り原稿（2グラフ比較入り）
        ├── resolved_sample.md       # 解決済みサンプル（即ビルド確認用）
        └── output/                  # .pptx 出力先
```

## Antigravityでの検証手順

1. Antigravityの `Workspace` → `Create Project` → `This Computer` → `Add Folder` から、この `pptx_studio` フォルダを登録して新しい会話を始めます。
2. チャット欄に以下を送って動作確認します（初回のみ）。

> `python engine/build_pptx.py projects/202612_sic_3kw/resolved_sample.md -o projects/202612_sic_3kw/output/sample_check.pptx` を実行してください。

3. 次に、AIによる2グラフ自動作図〜ビルドをテストします。

> `AGENTS.md` と `templates/tech_proposal.catalog.md` を確認した上で、`projects/202612_sic_3kw/draft.md` の指示をすべて解決して `resolved.md` と2枚のグラフPNGを作成し、`output/test_v1.pptx` をビルドしてください。

## 新しいスライド型を追加したいとき（コード改修不要）

1. `templates/tech_proposal.pptx`（または別名の社内テンプレ）をPowerPointで開き、新しいスライドを1枚追加します。
2. そのスライドの**スピーカーノート**に `layout: 新しい型名` と書きます。
3. PowerPointの「オブジェクトの選択と表示（`Alt + F10`）」を開き、流し込みたい枠にプレフィックス付きの名前を付けて保存します。
   - 単文：`txt_xxx` / 箇条書き：`list_xxx` / 画像・グラフ：`img_xxx` / 表：`tbl_xxx` / 装飾：`chrome_xxx`
4. Antigravityに「`templates/tech_proposal.pptx` を更新したので `inspect_template.py` でカタログを再生成して」と伝えるだけで、即座に新しい型が使えるようになります。
