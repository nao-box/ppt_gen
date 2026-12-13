# パワポ生成スタジオ（pptx-studio）運用マニュアル

「思考・原稿（Markdown）」「デザイン（`.pptx`テンプレート）」「流し込み（`python-pptx`）」を分離し、**AI臭（薄い内容＋誇張表現）を遮断しながら、構成の試行錯誤を高速に回す**ための資料作成環境です。

## 1. フォルダ構成と役割

共通基盤（`engine/`・`templates/`）と案件データ（`projects/`）を分離しているため、案件やスライドの型が増えてもスクリプトを書き換えずに使い回せます。

```
pptx_studio/
├── AGENTS.md                        # 全案件共通の文体ルール（禁止語・カタログ参照規定）
├── README.md                        # 本マニュアル
├── requirements.txt                 # 依存ライブラリ一覧
├── engine/
│   ├── build_pptx.py                # 汎用ビルドエンジン（図形名プレフィックスで自動判別）
│   ├── inspect_template.py          # テンプレを解析し .catalog.md を自動生成
│   └── create_sample_template.py    # サンプルテンプレ初期生成用（参考）
├── templates/
│   ├── tech_proposal.pptx           # デザインマスター（5種の型を収録、随時追加可能）
│   └── tech_proposal.catalog.md     # inspect_template.py で自動生成された仕様書
└── projects/
    └── 202612_sic_3kw/              # 案件フォルダ（新規案件はここにフォルダを増やす）
        ├── data/                    # グラフ生成元のCSVデータ
        ├── notes/                   # 検討メモ（箇条書きの一次情報）
        ├── charts/                  # 自動生成グラフ・手元の波形画像などの置き場
        ├── draft.md                 # レイアウト指定と抽出・作図指示（instruction:）
        ├── resolved.md              # AIが指示を解決した確定原稿（人間が検閲する正本）
        └── output/                  # 生成された編集可能な .pptx の出力先

```

## 2. 初回セットアップ（Antigravityでの開き方）

ターミナルを直接操作せず、Antigravityのチャット欄からセットアップと動作確認を行います。

1. Antigravityを起動し、上部メニューの **`Workspace` → `Create Project`** をクリックします。

2. **`This Computer`** タブで **`Add Folder`** を選び、この `pptx_studio` フォルダを登録します。

   * ※ファイル一覧を見ながら操作したい場合は、`Ctrl + E`（Macは `Cmd + E`）でエディタ画面に切り替えられます。

3. 左上の **`+ New Conversation`** をクリックし、登録したプロジェクトが選ばれていることを確認します。

4. チャット欄に以下をコピペして送信し、動作確認を行います（途中で実行許可ボタンが出たら承認します）。

> `requirements.txt` の依存パッケージを確認・インストールし、`python engine/build_pptx.py projects/202612_sic_3kw/resolved_sample.md -o projects/202612_sic_3kw/output/sample_check.pptx` を実行してください。

5. `projects/202612_sic_3kw/output/sample_check.pptx` をPowerPointで開き、テキストや表がネイティブ要素として普通に編集できれば準備完了です。

## 3. 新しい資料を作成する標準手順

### Step 1：新しい案件フォルダを作り、一次情報を入れる

Antigravityのチャット欄に以下を送って案件フォルダを作成します（`202612_new_theme` は任意の案件名に変更）。

> `projects/202612_new_theme` フォルダを作成し、中に `data`、`notes`、`charts`、`output` の4つのサブフォルダを用意してください。

エクスプローラーでフォルダを開き、手元の素材を配置します。

* **`notes/`**：検討メモ（箇条書きの雑なメモでOK）

* **`data/`**：グラフにしたい数値データ（CSV）

* **`charts/`**：そのまま貼りたい既存の波形スクショや回路図など（必要な場合のみ）

### Step 2：Antigravityに構成案（`draft.md`）を作らせる

チャット欄に以下をコピペし、`【 】` 内を書き換えて送信します。

> `AGENTS.md` と `templates/tech_proposal.catalog.md` を確認してください。
> `projects/202612_new_theme` の `notes/` と `data/` の内容をもとに、以下の条件で `projects/202612_new_theme/draft.md` を作成してください。
>
> * 聞き手：【例：事業部長（非専門）／チーム内の技術レビュー】
>
> * 目的：【例：次年度の試作予算の承認を得る／設計方針の合意を取る】
>
> * 枚数目安：【例：5〜6枚】
>
> * 使用テンプレート：`../../templates/tech_proposal.pptx`
>
> * まだビルドはせず、まずは `draft.md` の構成案だけを提示してください。

※既存画像を貼りたい場合は「2枚目の左枠には `charts/waveform.png` をそのまま使って」と1行足します。

### Step 3：原稿の解決・グラフ生成・初回ビルド

`draft.md` の構成（スライド順やレイアウト選択）に納得したら、チャット欄に以下を送信します。

> `AGENTS.md` のルールを厳守して、`projects/202612_new_theme/draft.md` の指示をすべて解決してください。
>
> 1. グラフ指示があれば `charts/` にPNGを生成
>
> 2. 確定原稿を `projects/202612_new_theme/resolved.md` に保存
>
> 3. `projects/202612_new_theme/output/v1.pptx` をビルド

### Step 4：検閲と「構成組み替え」の高速ループ

生成された `resolved.md`（テキスト）と `output/v1.pptx`（スライド）を確認します。
チャットで修正を指示する場合は、**「指定した箇所以外は絶対に書き換えない」**制約を添えることで修正ガチャを防ぎます。

#### パターンA：特定スライドの文章・数値・グラフを修正したいとき

> `AGENTS.md` のルールを厳守し、`projects/202612_new_theme/resolved.md` を以下の通り修正したうえで、`output/v2.pptx` をビルドしてください。
> **※指定した箇所以外のスライド・文章は1文字も変更しないでください。**
>
> * 【例：2枚目】`txt_lead` を「〇〇」という趣旨に修正（50字以内）
> * 【例：3枚目】`list_right` の2点目に「〇〇」の数値を追記
> * 【例：2枚目】`charts/loss_comparison.png` のY軸上限を70に変更して再生成

#### パターンB：スライドの順番入れ替え・A/B案の比較をしたいとき

> `projects/202612_new_theme/resolved.md` をもとに、以下の構成変更のみを行って `resolved_planB.md` を作成し、`output/v2_planB.pptx` をビルドしてください。
> **※各スライドの文章は1文字も変更しないでください。**
>
> * 【例：3枚目と4枚目の順番を入れ替える】
> * 【例：5枚目を削除する】

#### パターンC：`resolved.md` を自分で直接編集したあとにビルドだけしたいとき

> `projects/202612_new_theme/resolved.md` の内容は1文字も変えず、`output/v2.pptx` として再ビルドしてください。

### Step 5：PowerPoint上での最終仕上げ

構成が固まったら、最新の `.pptx` をPowerPointで開き、自動生成が苦手な部分だけ手で仕上げます。

* 複雑な回路ブロック図やシステム構成図の配置

* 文字あふれや改行位置の目視微調整

## 4. 新しいスライド型（フォーマット）を追加する手順

図形名のプレフィックス規則を守れば、**スクリプト（`build_pptx.py`）を1行も書き換えずに**新しいスライド型を増やせます。

1. `templates/tech_proposal.pptx`（または社内テンプレート）をPowerPointで開き、新しいスライドを1枚追加します。

2. そのスライドの**スピーカーノート**に以下を記述します。

   ```
   layout: 新しい型名
   description: この型の用途（任意）
   
   ```

3. PowerPointの **「オブジェクトの選択と表示」（`Alt + F10`）** を開き、各枠に以下のプレフィックス付きの名前を付けて保存します。

| プレフィックス | 役割 | 枠名の例 | 自動処理の内容 | 
| ----- | ----- | ----- | ----- | 
| **`txt_`** | 単文テキスト | `txt_title`, `txt_lead` | 書式を維持してテキスト置換 | 
| **`list_`** | 箇条書き | `list_right`, `list_bottom` | 各項目に `・` と段落間隔を自動付与 | 
| **`img_`** | 画像・グラフ | `img_left`, `img_right` | 縦横比維持で中央配置しダミー枠を削除 | 
| **`tbl_`** | ネイティブ表 | `tbl_main` | 枠サイズに合わせてPowerPoint標準の表を生成 | 
| **`chrome_`** | 装飾（固定） | `chrome_top_bar`, `chrome_logo` | 流し込み対象外（そのまま維持） | 

4. Antigravityのチャット欄に以下を送り、カタログ（`.catalog.md`）を自動更新します。

> `templates/tech_proposal.pptx` を更新したので、`engine/inspect_template.py` でカタログを再生成してください。

## 5. 実務のコツ・トラブルシューティング

* **上流の壁打ちはChatGPTと分担する**
  「何をどう主張するか」が曖昧な段階では、まず手元のメモをChatGPTに投げて「技術メリットの事業価値への翻訳」や「事業部・財務視点からの批判的ツッコミ」を出し、整理できたメモを `notes/` に入れてからStep 1に進むと手戻りが減ります。

* **Python / pip が見つからないエラーが出た場合**
  PCにPython本体が未導入の状態です。Microsoft Storeから「Python 3.12」等をインストールするか、Antigravityのチャット欄にエラー文をそのまま貼って「Pythonのインストール手順を案内して」と指示してください。

* **その他のエラーが出た場合**
  表示されたエラーメッセージをそのままAntigravityのチャット欄に貼り付け、「このエラーの原因を直して続きを実行して」と依頼してください。
