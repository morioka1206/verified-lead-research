# 証拠付き営業リスト

国内・海外の取引先を探したい人のために、**実在する会社を公式サイトの証拠付きで探すSkill**です。特定の商材がなくても、地域と業種を指定した会社一覧を作れます。

抹茶や和牛などの食品に限らず、機械、化粧品、日用品、素材、法人向けサービスなどでも、商材・市場・営業目的を変えて使えます。 [和牛・抹茶・海外展開パートナーの調査例](https://morioka1206.github.io/verified-lead-research/#research-examples)では、対象ごとに何を聞き、公式サイトで何を確かめるかを紹介しています。

詳しい導入・利用手順は [公開マニュアル](https://morioka1206.github.io/verified-lead-research/) をご覧ください。Claude Codeを既に利用している方向けに、Mac／Windowsの準備、起動、次回利用、更新、困ったときを案内しています。手元では [GUIDE.html](GUIDE.html) をブラウザで開けます。両方とも同じHTMLです。

Claude Codeでは、部品の準備後に配布フォルダから `claude --plugin-dir .` で読み込み、`/verified-lead-research:verifying-sales-leads` で呼び出します。この読み込みは起動中だけです。CodexやClaude Codeの個人用Skill登録とは別の方法なので、詳しくはマニュアルで確認してください。

Codexの方は [Codex専用の導入手順](https://morioka1206.github.io/verified-lead-research/#install-codex) をご覧ください。Mac／Windowsの準備、同梱スクリプトでの登録、読み込み確認、更新、アプリの版による配置先の違いを説明しています。実行はローカルPC向けです。スマホ・iPadではマニュアルや完成した表を閲覧できますが、端末上でこのSkillを直接実行する構成ではありません。

PCに何も入れずにクラウド版Claude Code（claude.ai/code）で実行する方法は [クラウド版の手順](docs/cloud-claude-code.md) にあります。

配布ZIPのリンクはmainの現在の内容を取得します。本番へ更新をプッシュすると同じリンクから新しいZIPを取得できますが、すでに展開したフォルダは自動更新されません。

更新方法はアプリと導入方式で異なります。Claude CodeのPlugin方式は、新しいフォルダで準備・診断してから起動します。Codex用Skillを別のZIPフォルダへ移す場合は、新しいフォルダの登録スクリプトで `--codex-only --show-source` を実行し、自分の以前の登録元を確認してから `--codex-only --previous-source "以前のSkillフォルダの絶対パス"` を指定します。旧Skillは `skill-backups/` へ退避し、失敗時は復元します。既存の調査データや無関係なSkillを削除して進めないでください。OS別の入力例は公開マニュアルのCodex欄にあります。

このSkill自体は外部AI APIキーを要求しません。利用するAI環境側の契約・費用・上限は別です。Googleスプレッドシートへの直接書き込みにも、利用環境側の接続・認証が必要です。

別業種へ広げる前に、[業種・サイト別の難しさと実地メモ](skills/verifying-sales-leads/references/industry-risks.md)も確認してください。対応済みの問題、まだ難しい対象、新業種を10社で試す手順を記録しています。

## 何ができるの？

最初に選択式のヒアリングで、次の条件を一緒に決めます。

- 何を売りたいか
- どの国・地域へ売りたいか
- 輸入会社、卸会社、販売店、ホテル、工場など、誰とつながりたいか
- 現地事業所を必須にするか、現地販売や配送実績でもよいか
- 入れたくない会社と必要な件数

海外展開パートナーを探す場合は、先に「現地の会社に何を任せたいか」を決めます。商材が未定でも、輸入・卸、販売代理、規制対応や進出支援を調べられます。会社の拠点と対応国を分けて記録し、国別のExcelを商材ジャンルごとのタブにまとめます。Googleスプレッドシートでの出力を依頼された場合も、同じ構成で作ります。

条件が固まったら、候補企業の公式サイトを確認して次を作ります。

- `leads.xlsx`：判定欄などを入れない、営業にそのまま使える見やすい表
- `leads.csv`：他のシステムへ渡しやすい日本語データ
- `audit.json`：全候補の判定、公式サイトの原文証拠、証拠URL、確認日時

リスト完成後に、品質チェックをするか選べます。既定は10社の抜き取り確認です。確認用の表は営業リストと分け、Googleスプレッドシートまたは `quality-review.xlsx` から選びます。Google Sheetsなら複数人で同時に確認でき、Excelなら手元やオフラインで確認できます。共有相手や公開範囲は自動変更しません。

確認する10社は先頭10社ではありません。判断が難しい会社と、異なる会社種別の代表例を混ぜます。10社中9社以上が正しければ簡易チェックは合格です。8社以下なら20社または全件へ確認を広げます。これは全件の正確さを証明する検査ではなく、大きな問題を早く見つけるための抜き取り検査です。

### 少量と大量、どちらにも対応

- 標準モード：合格5〜50社を一度に調査
- 大量モード：50候補ずつ処理し、合格500社などの大きな依頼を途中保存しながら継続

大量モードは `runs/<日時>/research.sqlite3` に進み具合を保存します。CodexやClaude Codeを閉じても、次回は未完了のバッチから再開できます。候補は全バッチを通して公式ドメイン単位で重複除去されます。

## 普通のAIリストと何が違うの？

普通のAIへ「アメリカの抹茶卸会社を30社」と頼むだけでは、AIの記憶や推測から、存在しない会社名・古いURL・推測メールが混ざることがあります。

このSkillは次の順で確認します。

1. Web検索で候補を見つける
2. 公式サイトを実際に取得する
3. 「商材」「会社の役割」「対象市場での活動」の3種類の証拠を探す
4. 証拠文が取得ページに本当にあるか、プログラムでもう一度確かめる
5. AIが対象企業として `accepted` と判定し、3種類すべてがそろい、除外条件を1項目ずつ確認した会社だけを合格にする

分からない会社は無理に合格にせず、`review` または `blocked` にします。会社名、URL、メールアドレスを想像で補いません。

証拠確認プログラムは、証拠不足や取得不能を見つけた時に判定を下げられます。一方、AIが競合・対象外などの理由で `review` または `rejected` にした企業を、証拠が3種類あるという理由だけで `accepted` へ格上げすることはありません。

たとえば「卸・販売会社を探し、自社製造メーカーは除外」という案件では、販売の証拠があってもメーカー該当の確認を省略できません。除外条件の確認がない会社や、製造と販売の境界が曖昧な会社は `review` になります。

## インストール

### Mac（かんたん）

### 先に用意するもの

- Mac
- CodexまたはClaude Code。両方でも大丈夫です
- インターネット接続
- Python 3

Pythonが入っているか分からなくても、インストーラーが確認して案内します。

### 手順

1. 受け取った `verified-lead-research` フォルダを開きます。
2. 中にある **`INSTALL.command`** をダブルクリックします。
3. 黒い画面が開いたら、そのまま待ちます。必要なブラウザ部品も自動で準備します。
4. 「インストールが完了しました」と表示されたら、Enterキーを押します。
5. CodexまたはClaude Codeをいったん閉じ、もう一度開きます。

macOSの警告が出た場合は、保護機能を無効化せず、配布元とファイルの内容を確認してください。警告を無理に解除する必要はありません。マニュアルの手動準備とPlugin方式も選べます。

### Windows + Claude Code

Windowsでは、PowerShellからClaude Code Pluginとして起動します。Python環境とChromiumを最初の1回だけ準備します。

詳しい画面ごとの手順は [Windows版Claude Codeセットアップ](docs/windows-claude-code.md) を参照してください。基本のコマンドは次のとおりです。

```powershell
cd "C:\保存した場所\verified-lead-research"
py -3 -m venv .venv
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
.\.venv\Scripts\python.exe -m pip install --requirement .\skills\verifying-sales-leads\requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
claude --plugin-dir .
```

Claude Codeが開いたら、`/verified-lead-research:verifying-sales-leads` を選び、売りたい商材と対象国を伝えます。

## 最初の使い方

新しい会話で、たとえば次のように依頼します。

> 日本産の業務用抹茶をアメリカへ売りたいです。輸入会社と卸会社の候補を、公式サイトの証拠付きで探してください。

Skillがいきなり検索を始めることはありません。選択式の質問で条件を整理し、最後に調査条件を一枚で見せます。そこで「この条件で調査を開始」を選ぶと検索が始まります。

別の例：

- 和牛をヨーロッパへ販売するため、食肉輸入会社を探す
- 包装機械を東南アジアへ販売するため、販売代理店を探す
- 日本の化粧品原料を韓国へ販売するため、メーカーと卸会社を探す
- 法人向けサービスの現地パートナー候補を探す

## 大事な注意

- 公式サイトで確認できる公開情報だけを扱います。
- 問い合わせフォームは補助情報です。通常の確認中にフォームだと明確に分かった場合だけ保存し、見つからなくても会社の合否には影響しません。
- フォーム送信、営業メール送信、CAPTCHA回避は行いません。
- 公式サイトを確認できても、法人登記まで証明したことにはなりません。
- 対象サイトや通信状態によって、目標件数に届かないことがあります。その場合も合格条件はゆるめません。
- 大量モードでも1社最大5ページと3証拠の合格条件は変わりません。
- クロール結果は1社ごとに保存します。途中で通信エラーや中断が起きても、それまでに確認した会社は残り、同じコマンドを再実行すると未完了の会社から再開します。

## 大量調査の例

500社を依頼した場合、既定では最大2,500候補を50候補ずつ処理します。

```text
500社を依頼
  ↓
50候補を調査して途中保存
  ↓
全バッチ共通で重複を除去
  ↓
次の50候補を調査
  ↓
合格500社または候補上限まで繰り返す
```

各バッチの完了後に `leads.xlsx`、`leads.csv`、`audit.json`、`summary.json` が更新されます。`leads.xlsx` は営業用のきれいな一覧です。品質確認を選んだ場合だけ、別に `quality-review.xlsx` またはGoogleスプレッドシートを作ります。候補上限まで確認しても目標に届かない場合は、品質を下げずに不足数を報告します。

## うまくいかない時

### `python3 が見つかりません` と出る

[Python公式サイト](https://www.python.org/downloads/macos/)からPython 3をインストールし、もう一度 `INSTALL.command` を開きます。

### CodexやClaude CodeでSkillが見つからない

アプリを完全に終了してから開き直し、新しい会話で試してください。

### インストールをやり直したい

同じ元フォルダの `INSTALL.command` をもう一度開けば、管理対象のSkillを更新できます。旧Codex用Skillはバックアップに残ります。自分で作った同名フォルダや、別フォルダから導入した登録は自動上書きせず停止します。ZIPを新しいフォルダへ展開した場合は、上の明示的なCodex移行手順を使ってください。

### Windowsでブラウザが動くか確認したい

PowerShellでリポジトリへ移動し、次を実行します。画面を出さずにChromiumを起動し、JavaScriptで表示される文章を取得できれば `OK` と表示されます。

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
.\.venv\Scripts\python.exe -m unittest tests\test_playwright_dynamic.py -v
```

### 調査前にブラウザの状態を確かめたい

フォルダを開いたターミナルで、Macは次を実行します。

```bash
.venv/bin/python skills/verifying-sales-leads/scripts/check_browser.py --output runs/browser-diagnostic.json
```

WindowsのPowerShellでは次を実行します。

```powershell
.\.venv\Scripts\python.exe skills\verifying-sales-leads\scripts\check_browser.py --output runs\browser-diagnostic.json
```

`"status": "ok"` なら、ブラウザの起動とJavaScript表示を確認できています。`environment_error` は、会社のサイトではなくPC側のブラウザ実行環境の確認が必要という意味です。この診断は企業サイトへアクセスしません。失敗した場合は診断ファイルを添えてAIに相談してください。失敗を理由に会社が存在しないとは判断しません。

通常の固定版Chromiumを裏側で動かします。軽量版を明示的に選ぶ場合だけ環境変数 `VLR_BROWSER_CHANNEL=headless-shell` を指定できます。どちらも証明書やアクセス制限を回避しません。

### 古い会社サイト・共用ホームページへの対応

会社案内の先の所在地、画像ボタン、フレームも、1社最大5取得先の範囲で確認します。失敗した取得先も上限に含めます。日本語の古い文字コードにも対応していますが、すべてのサイトが読める保証ではありません。

NNS/FRUITSの会社別ページ、`r.goope.jp`、`yamanashi-machitsukuri.jp` は会社別のURL部分を区別します。同じ会社の別ページは重複にし、隣の会社の情報は混ぜません。未知の共用サービスや別ドメインの同一会社は、会社名・所在地の追加確認が必要です。合格基準や最大件数は変えていません。

## 手動インストール（詳しい人向け）

```bash
cd /受け取った場所/verified-lead-research
python3 skills/verifying-sales-leads/scripts/bootstrap.py
.venv/bin/python skills/verifying-sales-leads/scripts/install_skill.py
```

Claude CodeでPluginとして直接試す場合：

```bash
claude --plugin-dir /受け取った場所/verified-lead-research
```

## 開発・確認

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Windowsでの確認：

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.playwright-browsers"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

調査結果は `runs/<日時>/` に保存され、Gitには追加されません。設計判断は `docs/`、現在地は `STATUS.md` にあります。
