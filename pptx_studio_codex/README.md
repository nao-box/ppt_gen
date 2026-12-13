# パワポ生成スタジオ（pptx-studio for Codex）

「共通エンジン（`engine/`）」「テンプレート群（`templates/`）」「案件フォルダ（`projects/`）」を分離し、**OpenAI Codex** でAI臭を遮断しながら構成の試行錯誤を高速に回すための運用キットです。

Codexは起動時にルートの `AGENTS.md` を自動で読み込むため、毎回細かい文体ルールや禁止ワードを指示し直す必要がありません。

---

## フォルダ構成

```text
pptx_studio_codex/
├── AGENTS.md                        # Codexが自動読み込みする文体ルール・禁止ワード・検証手順
├── README.md                        # 本運用マニュアル
├── requirements.txt                 # 依存Pythonパッケージ
├── prompts/                         # Codexへそのまま貼れる定型プロンプト集（01〜05）
├── engine/
│   ├── build_pptx.py                # 汎用ビルドエンジン（--strict で禁止語・未解決指示を自動検査）
│   ├── inspect_template.py          # テンプレを解析し .catalog.md を自動生成
│   └── create_sample_template.py    # サンプルテンプレ再生成用（参考）
├── templates/
│   ├── tech_proposal.pptx           # 5種の型（2グラフ並列比較 two_charts_compare 入り）
│   └── tech_proposal.catalog.md     # 自動生成された「使える型とスロット一覧」
└── projects/
    └── 202612_sic_3kw/              # 動作確認用サンプル案件
        ├── data/                    # CSV（loss_comparison.csv / efficiency_curve.csv）
        ├── notes/                   # 検討メモ（tech_memo.md）
        ├── charts/                  # 生成グラフ・手持ち画像
        ├── draft.md                 # 指示入り原稿
        ├── resolved_sample.md       # 解決済みサンプル（即ビルド確認用）
        └── output/                  # .pptx 出力先
```

---

## 0. 初回セットアップ（Codex起動＆動作確認）

1. 本フォルダを解凍し、**Codex**（VS Code拡張 / Codexデスクトップアプリ / Codex CLI）でこの `pptx_studio_codex` フォルダを開きます。
2. Codexに以下を送信して、依存ライブラリの導入とサンプルビルドを確認します。

> `requirements.txt` のパッケージをインストールした上で、`python engine/build_pptx.py projects/202612_sic_3kw/resolved_sample.md -o projects/202612_sic_3kw/output/sample_check.pptx --strict` を実行してください。

3. `projects/202612_sic_3kw/output/sample_check.pptx` をPowerPointで開き、5枚のスライド（2枚目に2グラフ並列比較）が編集可能な状態で出力されていれば準備完了です。

---

## 新規資料の作成フロー（Step 1 〜 Step 5）

定型プロンプトは `prompts/` フォルダにも保存してあるため、コピーまたは `@prompts/01_new_project_draft.md` のように参照して使えます。

### Step 1：案件フォルダを作成し、一次情報を入れる
Codexに以下を送信します（案件名は適宜変更）。

> `projects/202612_new_theme` フォルダを作成し、中に `data`、`notes`、`charts`、`output` の4つのサブフォルダを用意してください。

エクスプローラーでフォルダを開き、手元の素材を入れます。
- `notes/`：箇条書きの検討メモ（Markdown / テキスト）
- `data/`：グラフ化したい実験・試算データ（CSV）
- `charts/`：そのまま貼りたい波形スクショや回路図画像（任意）

### Step 2：構成案（`draft.md`）を作らせる
`prompts/01_new_project_draft.md` を使い、聞き手・目的・枚数目安を伝えて `draft.md` のたたき台を作らせます。構成に違和感があれば「3枚目を `two_charts_compare` にして」などこの段階で調整します。

### Step 3：原稿解決・グラフ生成・初回ビルド
`prompts/02_resolve_and_build.md` を使い、以下を一括実行させます。
1. `charts/` へのグラフPNG生成
2. 確定原稿 `resolved.md` の保存
3. `--strict` 付きでの `output/v1.pptx` ビルド（禁止ワードと未解決 `instruction:` を自動検査）

### Step 4：検閲と高速修正ループ（修正ガチャ防止フォーマット）
生成された `resolved.md` と `v1.pptx` を確認し、以下の3パターンでピンポイント修正・構成変更を回します。

#### パターンA：特定スライドの文章・数値・グラフをピンポイント修正する
```text
projects/202612_new_theme/resolved.md について、以下の箇所だけ修正してください。
指定した箇所以外のスライドや文章は1文字も変更しないでください。

- 対象スライド：2枚目（two_charts_compare）
- 修正箇所：list_bottom の2項目目
- 修正指示：「部分負荷稼働が多い」を「24時間待機が多い」に変更し、40字以内に収める

修正後、output/v2.pptx として --strict 付きで再ビルドしてください。
```

#### パターンB：文章を変えずに順番入れ替え・A/B案を作成する
```text
projects/202612_new_theme/resolved.md の文章は1文字も変えず、以下の構成変更を行ってください。
- 3枚目と4枚目のスライド順を入れ替える
- 別案として resolved_planB.md に保存する

変更後、output/v2_planB.pptx として --strict 付きでビルドしてください。
```

#### パターンC：`resolved.md` を手動で直したあとにビルドだけ再実行する
```text
projects/202612_new_theme/resolved.md の内容は1文字も変更せず、
python engine/build_pptx.py projects/202612_new_theme/resolved.md -o projects/202612_new_theme/output/v3.pptx --strict
だけを実行してください。
```

### Step 5：PowerPoint上で最終仕上げ
最新の `.pptx` をPowerPointで開き、自動生成が苦手な要素（複雑な回路ブロック図やシステム構成図）を手動で貼り付け、文字あふれを目視調整して完成です。

---

## 新しいスライド型を追加する方法（コード改修不要）

1. `templates/tech_proposal.pptx`（または別名の社内テンプレ）をPowerPointで開き、スライドを1枚追加します。
2. そのスライドの**スピーカーノート**に `layout: 新しい型名` と `description: 用途の説明` を書きます。
3. PowerPointで **`Alt + F10`（オブジェクトの選択と表示）** を開き、各枠にプレフィックス付きの名前を付けて保存します。
   - 単文：`txt_xxx` / 箇条書き：`list_xxx` / 画像・グラフ：`img_xxx` / 表：`tbl_xxx` / 装飾：`chrome_xxx`
4. Codexに `prompts/05_update_catalog.md` を送信して `.catalog.md` を再生成すれば、その瞬間から新しい型が使えます。
