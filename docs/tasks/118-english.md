# Task 118 英語化（String Catalog へ移し、英語を入れる）

- 状態: 指示書
- 日付: 2026-12-20

## なぜ
対象の一つが海外の愛好者（英語化とディスク表示の要望がある。`/docs/product.md` の想定ユーザーに足す）。作者（2026-12-20）:「英語化を始めよう。」
言葉の決め方は 3 節（作者「おすすめでいい」）。

## 0. 前提
- **枝:** 最新の `origin/main`（PR #71 まで）から `claude/task-118-english`。`claude/task-117-fix-delete-crash` が main に入っていなければ、それとは独立に切る（ホームの `HomeView` の削除ボタンは触らない）。
- **最初のコミット:** この指示書（docs だけ）。docs・Swift・文言（`.xcstrings`）のコミットは分ける。`git add -A` は使わない。
- **触れないもの:** `project.pbxproj` の署名、repo 直下の untracked。紐の形・手順の中身・試験の期待値（日本語の文の期待値も含む）。
- **日本語の画面は1文字も変えない。** 段階1 の前後で、日本語の画面のスクリーンショットが同じであること。
- 端末の言語に従う（アプリ内の言語切り替えは作らない）。日本語・英語以外の言語の端末では英語を出す。

## 段階1 String Catalog へ移す（見た目は変えない）
1. `Localizable.xcstrings` を作り、元の言語（`developmentRegion`）は日本語のまま。`knownRegions` に `en` を足す。
2. 画面に出る文字を、今の `*Strings`（`HomeStrings`・`ProjectEditorStrings`・`BraidChooserStrings`・`BraidStepsStrings`・`BraidingStrings`・`SheetButtons`）と、カタログの組みの名前・注記（`BraidMethodCatalog`・`BraidPreset`）、色の呼び名（`ThreadColor`）、書名（`BraidSource`）から、`String(localized:)`（または `LocalizedStringResource`）で引くようにする。**`*Strings` の入れ物はそのまま残し**、中身だけ引き方を変える（ビューは今どおり `*Strings` を読む）。
   - キーは意味の分かる英字（`home.title` など）にする。日本語の文をキーにしない。
   - 数と本数を含む文は、書式（`%lld本` など）と複数形の規則で持つ。
   - VoiceOver の文（`accessibilityLabel` など）も同じように移す。
   - Preview 用のデータ（`*PreviewData`）は移さなくてよい。
3. **手順の文（`BraidStepsStrings`）は、言語ごとに組み立てられる形にする。** 今は日本語の語順と助詞（「〜の糸を、〜に〜へ」）で組み立てている。
   - 1つの手を「何を（どの糸）」「どこから」「どちら回りに／中央を横切って」「どこへ」「どちらの手で」の部品で持ち、**文全体の書式**を言語ごとの書式文字列で持つ（例: `steps.carry.around = "%1$@の糸を、%2$@に%3$@へ"` と `"Move the %1$@ thread %2$@ to %3$@"`）。部品の名前（「場所5」「3面の左端」）も言語ごとに持つ。
   - 日本語の文は、今の試験の期待値どおりに組み上がること（既存の手順の文の試験がそのまま通ること）。
   - 部品の並べ替えで書けない文があれば、その手の種類ごとに書式を分ける。
4. Info.plist の表示名（`CFBundleDisplayName`）も `InfoPlist.xcstrings` に移す。
5. 段階1 で止めて、日本語の画面が変わっていないことを確かめてから段階2 へ進む（同じ枝、コミットを分ける）。

## 段階2 英語を入れる
### 言葉の決め方（作者 2026-12-20 決定）
| 日本語 | 英語 | 理由 |
|---|---|---|
| アプリ名「組ひも」 | **Kumihimo** | 海外でもこの名で通じる |
| 組みの名前（丸四つ組など） | **ローマ字を主に、短い英語の説明を添える**: 例 *Maru Yotsu* / Round 4-strand、*Yatsu Kongō S* / 8-strand spiral S、*Maru Genji* / Round Genji 16-strand、*Hira Genji* / Flat Genji 16-strand、*Kaku Yatsu* / Square 8-strand、*Yatsu Kongō Gaeshi* / 8-strand reversing spiral、*Jūroku Kongō Nejiri Z/S* / 16-strand flat spiral Z/S | 海外の愛好者も日本語の名で呼ぶ |
| 丸台・角台 | **marudai**・**kakudai** | 英語圏でもそのまま使う |
| 玉 | **tama** | 同上 |
| 1面〜4面 | **North・East・South・West** | 英語の丸台の本の呼び方 |
| 書名『かわいい組ひもの教科書』など | **日本語の書名はそのまま**、英語の仮訳を括弧で添える | 工房の手順へ差し替える予定なので最小限 |
| 色の呼び名（オフホワイトなど） | 英語の名を新しく付ける（アプリ独自の呼び名と分かる注記も英語に） | ハマナカは番号だけで、呼び名はアプリのもの |
| 段・手 | *round*・*move*（「12 段目 3 / 4 手目」→ "Round 12 · Move 3 of 4"） | 英語の丸台の本でよく使う |

- 組みの名前の長音（ō・ū）は付ける。一覧の幅で切れる組みがあれば、短い案を書いて止める。
- **1面〜4面と North〜West の対応**: 台の絵の上（場所1の側）を North、時計回りに East・South・West とする。教科書の「1面」がどの辺かを図で確かめ、表にして docs に残す。食い違う組みがあれば止めて報告する。
- 英語の文の確かめ: 手順の文は、組みごとに全部の手を英語で書き出して docs に残し、1つずつ読んで不自然な文が無いかを見る（作者が読む）。

### やること
1. 3 節の表どおりに英語を入れる。英語の無い文字が残っていないこと（String Catalog の状態で「未翻訳」が0）。
2. 英語で文字が長くなって崩れる所（ボタン・組み方の一覧のカード・組みながらモードの文・台の縁の N/E/S/W）を直す。
3. `docs/product.md` の想定ユーザーに「海外の愛好者（英語）」を足す。言葉の表は `docs/specifications/` に置く（新しいファイルで良い）。

## 試験
- 足すのは最小限:
  - 手順の文: 日本語は今の期待値どおり。英語は組みを2つ以上（八つ金剛 S・丸源氏）で、全部の手の文の期待値
  - 英語で String Catalog に未翻訳が無い（試験で書けなければ、書き出した一覧を docs に残す）
- ユニット全件を1回走らせる（日本語の端末の設定で）。英語の手順の試験は言語を指定して走らせる。UI 試験は走らせない（AGENTS.md）。

## 見せてほしいもの
- iPhone 16・iPad (A16)（iOS 27.2）を英語にして: ホーム、組み方の一覧、編集画面、色のシート、組みながらモード（丸源氏の1段）。
- 同じ所の日本語の画面（段階1 の前と変わっていないこと）。
- 全部の組みの、英語の手順の文の一覧（docs）。
