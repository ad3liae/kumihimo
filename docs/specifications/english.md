# 英語版の言葉

- 状態: 実装済み（Task 118、2026-12-20）
- 正本: 文言そのものは `Kumihimo/Resources/Localizable.xcstrings`（アプリの表示名は `InfoPlist.xcstrings`）。この文書は、言葉の選び方と、全部の手順の文の一覧である。

## 決まり

- 端末の言語に従う。アプリの中に言語の切り替えは無い。**日本語の端末では日本語、それ以外はどの言語でも英語を出す。**
- 元の言語は日本語（String Catalog の `sourceLanguage` とプロジェクトの `developmentRegion` は `ja`）。**ほかの言語の端末の落ち先だけを英語にするため、
  アプリのターゲットに `DEVELOPMENT_LANGUAGE = en` を置いた**（できた Info.plist の `CFBundleDevelopmentRegion` が `en` になる。理由は `architecture.md`）。
- 英語は米国の綴り（color、center、counterclockwise）。
- **台の名は、ラベルや見出しの頭では大文字（Marudai・Kakudai）、文の中では小文字（marudai・kakudai）で書く**（作者 2026-12-21）。
  「16 threads, marudai」のように途中に並ぶときも小文字。カタログには小文字で持ち、頭に出すときは `ProjectEditorStrings.standLabel` を使う。
- 画面の文は今までどおり `*Strings` に置き、キーは意味の分かる英字（`home.title`）にする。日本語の文をキーにしない。
- **保存する組みの名前は訳さない。** 作品には、どの言語でも日本語の名（`BraidPreset.savedName`）を書く。画面に出す名は `displayName`。日本語で保存した作品は英語でも開け、逆も同じ。
- 作品の名前は、使う人が付けたとおりに出す。アプリに無い組みの作品（いまは無い。前の版にあって外した組みなど）は、英語でも保存したときの日本語の名で出る。
- 文言を足すときは日英の両方を入れる。どちらかが欠けると `EnglishWordsTests.everyWordHasItsEnglish` が落ちる。

## 言葉の表

「作者」は指示書（[118](../tasks/118-english.md)）で決まったもの、「worker」は訳すときに選んだもの。
「worker」の行は、2026-12-20 に表と手順の文を読んでもらい、そのままで良いと確認を受けた（書名の仮訳と色の英語名も）。一覧の下のカードの見出しだけは、そのとき作者が決めた文言に替えた。

| 日本語 | 英語 | 決めた人・理由 |
|---|---|---|
| 組ひも（アプリ名） | Kumihimo | 作者 |
| 丸台・角台 | marudai・kakudai | 作者。ラベルや見出しの頭では Marudai・Kakudai（上の「決まり」。今は編集画面の右肩だけ、Task 121） |
| 玉 | tama | 作者。VoiceOver の文にだけ出る |
| 段・手（「12 段目 3 / 4 手目」） | round・move（"Round 12 · Move 3 of 4"） | 作者 |
| 1面・2面・3面・4面 | North・West・South・East（台の縁では N・W・S・E） | 作者。対応は次の節 |
| 組み・組み方 | braid | worker |
| 作品 | project | worker。iOS の書類の言い方にそろえた |
| 糸 | thread（組みの説明の中だけ strand） | worker。strand は作者の例（Round 4-strand）のまま |
| 紐 | cord（丸い紐 = Round cord） | worker |
| 左端・右端の糸 | leftmost・rightmost | worker |
| 奥・手前の糸 | farthest・nearest | worker。far だと "far East threads" が「極東」に読める |
| 左から2番目 | second-from-left | worker |
| 場所5、場所2の隣 | 5、the spot beside 2 | worker |
| 1つ寄せる | Slide … by one spot | worker（Task 124 追補1、125）。ほかの糸の上を通らない手だけ |
| 右回り・左回り（ディスク）、時計回り・反時計回り（丸台） | clockwise・counterclockwise | worker。英語では同じ語になる |
| 位置をそろえる | Line up the threads | worker |
| 持ち替え | Changeover | worker |
| Sの組み・Zの組み | S spiral・Z spiral | worker |
| 組みはじめる | Start Braiding | worker |
| 最初から | Start Over | worker |
| 台の種類と使用する糸の本数から選ぶ | Choose by Stand and Thread Count | 作者（2026-12-20）。はじめは最大の文字の iPhone で切れるので Start from a Stand と短くしていたが、本数の意味が抜けていた。カードの文字を頭打ちにしたので、最大の文字でも切れない |
| 使う色 | Colors | worker（Task 119）。見出しなので短く。すぐ下に色の行が並ぶ |
| 場所 3〜6・11〜14（使う色の行） | 3–6, 11–14 | 作者（Task 119、場所の語は書かない）。続く番号は en dash |
| 台で示す（読み上げの操作の説明） | Shows them on the stand | worker（Task 119） |
| タップで進む／自動 3秒 | Manual／Auto, 3 s | worker。右肩の札に入る短さで、対になる語 |
| ハマナカ アメリーエフ《合太》 | Hamanaka Amerry F (sport weight) | worker。**合太 = sport weight は毛糸の太さの目安としての訳で、ハマナカの英語の表記は確かめていない** |

### 1面〜4面と North〜West

台の絵の上（場所1の側）を North とし、時計回りに East・South・West とする（作者）。教科書の面の番号は、上から**反時計回り**に付いている。

| 教科書の面 | 台の絵 | 英語 | 台の縁 |
|---|---|---|---|
| 1面 | 上（組む人から見て奥） | North | N |
| 2面 | 左 | West | W |
| 3面 | 下（組む人の側） | South | S |
| 4面 | 右 | East | E |

**食い違う組みは無い。** 面の名で手順を言う組みは丸四つ・角八つ・丸源氏・平源氏の4つで、『かわいい組ひもの教科書』p.52・p.58・p.94・p.96 の図に刷られた面の番号が
どれもこの向きであることを見て確かめた。ほかの5つはディスクの番号で言うので、面の名は出ない。

**面と面の境**（鎖つなぎ組・八つ土筆組、Task 133）は、日本語では教科書の「1・2面の境界上」を縮めて「1・2面の境」、英語では台の絵の角の方角で言う。
2つの組みの面の番号が上の表の向きであることは、教科書 p.54〜57 の図で確かめた。英語は worker が当てたもので、作者の確認はまだ。

| 日本語 | 台の絵 | 英語 |
|---|---|---|
| 1・2面の境 | 左上 | Northwest |
| 2・3面の境 | 左下 | Southwest |
| 3・4面の境 | 右下 | Southeast |
| 4・1面の境 | 右上 | Northeast |

### 組みの名前

ローマ字を主に、短い英語の説明を下に添える（作者）。説明は一覧・ほかの組み方・編集画面の見出しに出て、VoiceOver も名前に続けて読む。ホームの行では名前だけ。

| 日本語 | 名前 | 説明 |
|---|---|---|
| 丸四つ | Maru Yotsu | Round 4-strand |
| 八つ金剛S | Yatsu Kongō S | 8-strand spiral S |
| 八つ金剛Z | Yatsu Kongō Z | 8-strand spiral Z |
| 八つ金剛返し | Yatsu Kongō Gaeshi | 8-strand reversing spiral |
| 角八つ | Kaku Yatsu | Square 8-strand |
| 江戸八つ | Edo Yatsu | Edo 8-strand |
| 八つ瀬 | Yatsuse | Flat 8-strand |
| 唐八つ | Kara Yatsu | Thick flat 8-strand |
| 変わり唐八つ | Kawari Kara Yatsu | Kara variant 8-strand |
| 鎖つなぎ | Kusari Tsunagi | Chain 8-strand |
| 八つ土筆 | Yatsu Tsukushi | Horsetail 8-strand |
| 江戸源氏 | Edo Genji | Thick flat 12-strand |
| 十二平唐 | Jūni Hirakara | Flat Kara 12-strand |
| 綾杉 | Ayasugi | Cedar-leaf 12-strand |
| 十二金剛S | Jūni Kongō S | 12-strand spiral S |
| 十二金剛Z | Jūni Kongō Z | 12-strand spiral Z |
| 十二金剛返し | Jūni Kongō Gaeshi | 12-strand reversing spiral |
| 丸源氏 | Maru Genji | Round Genji 16-strand |
| 平源氏 | Hira Genji | Flat Genji 16-strand |
| 丸唐 | Marukara | Round Kara 16-strand |
| 平唐 | Hirakara | Flat Kara 16-strand |
| 十六金剛S | Jūroku Kongō S | 16-strand spiral S |
| 十六金剛Z | Jūroku Kongō Z | 16-strand spiral Z |
| 十六金剛返し | Jūroku Kongō Gaeshi | 16-strand reversing spiral |
| 十六金剛ねじりZ | Jūroku Kongō Nejiri Z | 16-strand flat spiral Z |
| 十六金剛ねじりS | Jūroku Kongō Nejiri S | 16-strand flat spiral S |
| 内記 | Naiki | Flat 16-strand |

iPhone の2列の一覧では Yatsu Kongō Gaeshi と Jūroku Kongō Nejiri Z・S が2行に折り返す。**省略（…）で切れる組みは無い**ので、短い案は作っていない。

### 書名

日本語の書名を残し、仮訳を括弧で添える（作者）。仮訳は worker のもので、公式の英語名ではない。

| 書名 | 仮訳 |
|---|---|
| かわいい組ひもの教科書 | Cute Kumihimo Textbook |
| うつくしい組ひもと小物のレシピ | Beautiful Kumihimo and Accessory Recipes |
| ディスクで組紐、はじめませんか | Why Not Start Kumihimo on a Disk? |

### 色の呼び名

番号はハマナカのもの、呼び名は日英ともこのアプリのもの（画面の注記も英語にした）。

| 番号 | 日本語 | 英語 |
|---|---|---|
| 501 | オフホワイト | Off-White |
| 529 | ベージュ | Beige |
| 530 | 薄黄緑 | Pale Lime |
| 502 | レモン | Lemon |
| 503 | マスタード | Mustard |
| 504 | ピーチ | Peach |
| 505 | ローズ | Rose |
| 506 | オレンジ | Orange |
| 507 | 朱赤 | Vermilion |
| 508 | 赤 | Red |
| 509 | ワイン | Wine |
| 510 | ぶどう | Grape |
| 525 | 赤紫 | Red-Purple |
| 511 | 紫 | Purple |
| 512 | 水色 | Light Blue |
| 513 | 青 | Blue |
| 514 | 紺 | Navy |
| 527 | マリンブルー | Marine Blue |
| 515 | 青緑 | Teal |
| 528 | ターコイズ | Turquoise |
| 516 | 黄緑 | Lime Green |
| 517 | 薄緑 | Pale Green |
| 518 | 緑 | Green |
| 519 | 焦げ茶 | Dark Brown |
| 520 | キャメル | Camel |
| 521 | グレージュ | Greige |
| 522 | ライトグレー | Light Gray |
| 523 | グレー | Gray |
| 526 | チャコール | Charcoal |
| 524 | 黒 | Black |

## 手順の文

文の順と助詞は言語ごとに違うので、**手の種類ごとに文全体の書式をカタログに持ち**（`steps.disk.*`・`steps.stand.*`）、コードは部品（どの糸、どちら回り、どこへ、どちらの手）だけを入れる（`BraidStepsStrings`）。
英語の文は語の間で折り返し、終わりの「(left hand, right hand)」の前と、「S spiral (…):」のあとで必ず折る。

### 全部の組みの、全部の手

2026-12-20 に、アプリが組み立てた文を両方の言語で書き出したもの。同じ文がくり返す所は1度だけ載せた。

#### Maru Yotsu（丸四つ）

| 英語 | 日本語 |
|---|---|
| Move the North thread to South, and the South thread to North (clockwise, at the same time) | 1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に） |
| Move the West thread to East, and the East thread to West (counterclockwise, at the same time) | 2面の糸を4面へ、4面の糸を2面へ（反時計回り、同時に） |

#### Yatsu Kongō S（八つ金剛S）

| 英語 | 日本語 |
|---|---|
| Move the thread at 5 counterclockwise to the spot beside 2 | 場所5の糸を、左回りに場所2の隣へ |
| Move the thread at 1 counterclockwise to the spot beside 6 | 場所1の糸を、左回りに場所6の隣へ |
| Move the thread at 3 counterclockwise to the spot beside 8 | 場所3の糸を、左回りに場所8の隣へ |
| Move the thread at 7 counterclockwise to the spot beside 4 | 場所7の糸を、左回りに場所4の隣へ |
| Line up the threads | 位置をそろえる |

#### Yatsu Kongō Z（八つ金剛Z）

| 英語 | 日本語 |
|---|---|
| Move the thread at 2 clockwise to the spot beside 5 | 場所2の糸を、右回りに場所5の隣へ |
| Move the thread at 6 clockwise to the spot beside 1 | 場所6の糸を、右回りに場所1の隣へ |
| Move the thread at 8 clockwise to the spot beside 3 | 場所8の糸を、右回りに場所3の隣へ |
| Move the thread at 4 clockwise to the spot beside 7 | 場所4の糸を、右回りに場所7の隣へ |
| Line up the threads | 位置をそろえる |

#### Yatsu Kongō Gaeshi（八つ金剛返し）

| 英語 | 日本語 |
|---|---|
| S spiral (work these 4 moves 6 times): Move the thread at 5 counterclockwise to the spot beside 2 | Sの組み（この4手を6回くり返す）：場所5の糸を、左回りに場所2の隣へ |
| S spiral (work these 4 moves 6 times): Move the thread at 1 counterclockwise to the spot beside 6 | Sの組み（この4手を6回くり返す）：場所1の糸を、左回りに場所6の隣へ |
| S spiral (work these 4 moves 6 times): Move the thread at 7 counterclockwise to the spot beside 4 | Sの組み（この4手を6回くり返す）：場所7の糸を、左回りに場所4の隣へ |
| S spiral (work these 4 moves 6 times): Move the thread at 3 counterclockwise to the spot beside 8 | Sの組み（この4手を6回くり返す）：場所3の糸を、左回りに場所8の隣へ |
| Line up the threads | 位置をそろえる |
| Changeover: Move the thread at 2 over its neighbor to the spot beside 1 | 持ち替え：場所2の糸を、隣の糸を越えて場所1の隣へ |
| Changeover: Move the thread at 4 over its neighbor to the spot beside 3 | 持ち替え：場所4の糸を、隣の糸を越えて場所3の隣へ |
| Changeover: Move the thread at 6 over its neighbor to the spot beside 5 | 持ち替え：場所6の糸を、隣の糸を越えて場所5の隣へ |
| Changeover: Move the thread at 8 over its neighbor to the spot beside 7 | 持ち替え：場所8の糸を、隣の糸を越えて場所7の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 2 clockwise to the spot beside 5 | Zの組み（この4手を6回くり返す）：場所2の糸を、右回りに場所5の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 6 clockwise to the spot beside 1 | Zの組み（この4手を6回くり返す）：場所6の糸を、右回りに場所1の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 8 clockwise to the spot beside 3 | Zの組み（この4手を6回くり返す）：場所8の糸を、右回りに場所3の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 4 clockwise to the spot beside 7 | Zの組み（この4手を6回くり返す）：場所4の糸を、右回りに場所7の隣へ |
| Changeover: Move the thread at 1 over its neighbor to the spot beside 2 | 持ち替え：場所1の糸を、隣の糸を越えて場所2の隣へ |
| Changeover: Move the thread at 3 over its neighbor to the spot beside 4 | 持ち替え：場所3の糸を、隣の糸を越えて場所4の隣へ |
| Changeover: Move the thread at 5 over its neighbor to the spot beside 6 | 持ち替え：場所5の糸を、隣の糸を越えて場所6の隣へ |
| Changeover: Move the thread at 7 over its neighbor to the spot beside 8 | 持ち替え：場所7の糸を、隣の糸を越えて場所8の隣へ |

#### Kaku Yatsu（角八つ）

| 英語 | 日本語 |
|---|---|
| Move the rightmost North thread to the far end of East, and the leftmost South thread to the near end of West (clockwise, at the same time) | 1面の右端の糸を4面の奥へ、3面の左端の糸を2面の手前へ（時計回り、同時に） |
| Move the middle West thread to the right end of North, and the middle East thread to the left end of South (left hand, right hand) | 2面の中央の糸を1面の右端へ、4面の中央の糸を3面の左端へ（左手・右手） |
| Move the leftmost North thread to the far end of West, and the rightmost South thread to the near end of East (counterclockwise, at the same time) | 1面の左端の糸を2面の奥へ、3面の右端の糸を4面の手前へ（反時計回り、同時に） |
| Move the middle West thread to the right end of South, and the middle East thread to the left end of North (left hand, right hand) | 2面の中央の糸を3面の右端へ、4面の中央の糸を1面の左端へ（左手・右手） |
| Line up the threads | 位置をそろえる |

#### Edo Yatsu（江戸八つ）

Task 123 で足した。10手が1段で、手の後に「位置をそろえる」は無い（1段で全部の糸が組みはじめのスリットに戻る）。

| 英語 | 日本語 |
|---|---|
| Move the thread at 1 clockwise to the spot beside 3 | 場所1の糸を、右回りに場所3の隣へ |
| Move the thread at 7 clockwise to 1 | 場所7の糸を、右回りに場所1へ |
| Move the thread at 5 clockwise to 7 | 場所5の糸を、右回りに場所7へ |
| Move the thread at 3 clockwise to 5 | 場所3の糸を、右回りに場所5へ |
| Slide the thread at 1 clockwise by one spot | 場所1の糸を、右回りに1つ寄せる |
| Move the thread at 2 counterclockwise to the spot beside 8 | 場所2の糸を、左回りに場所8の隣へ |
| Move the thread at 4 counterclockwise to 2 | 場所4の糸を、左回りに場所2へ |
| Move the thread at 6 counterclockwise to 4 | 場所6の糸を、左回りに場所4へ |
| Move the thread at 8 counterclockwise to 6 | 場所8の糸を、左回りに場所6へ |
| Slide the thread at 2 counterclockwise by one spot | 場所2の糸を、左回りに1つ寄せる |

#### Yatsuse（八つ瀬）

Task 124 で足した。10手が1段で、手の後に「位置をそろえる」は無い。1手目と6手目は、2本を同時に隣へ寄せる。

| 英語 | 日本語 |
|---|---|
| Slide the threads at 3 and 7 counterclockwise by one spot | 場所3と場所7の糸を、左回りに1つ寄せる |
| Move the thread at 1 clockwise to 3 | 場所1の糸を、右回りに場所3へ |
| Move the thread at 5 clockwise to 7 | 場所5の糸を、右回りに場所7へ |
| Move the thread at the spot beside 3 clockwise to 5 | 場所3の隣の糸を、右回りに場所5へ |
| Move the thread at the spot beside 7 clockwise to 1 | 場所7の隣の糸を、右回りに場所1へ |
| Slide the threads at 4 and 8 clockwise by one spot | 場所4と場所8の糸を、右回りに1つ寄せる |
| Move the thread at 2 counterclockwise to 8 | 場所2の糸を、左回りに場所8へ |
| Move the thread at 6 counterclockwise to 4 | 場所6の糸を、左回りに場所4へ |
| Move the thread at the spot beside 4 counterclockwise to 2 | 場所4の隣の糸を、左回りに場所2へ |
| Move the thread at the spot beside 8 counterclockwise to 6 | 場所8の隣の糸を、左回りに場所6へ |

#### Kara Yatsu（唐八つ）

Task 125 で足した。7手が1段で、手の後に「位置をそろえる」は無い。5手目と6手目は2本を同時に運び、7手目は4本を2本ずつ逆向きに寄せる。

| 英語 | 日本語 |
|---|---|
| Move the thread at 1 clockwise to the spot beside 4 | 場所1の糸を、右回りに場所4の隣へ |
| Move the thread at 2 counterclockwise to the spot beside 7 | 場所2の糸を、左回りに場所7の隣へ |
| Move the thread at 5 clockwise to the spot beside 8 | 場所5の糸を、右回りに場所8の隣へ |
| Move the thread at 6 counterclockwise to the spot beside 3 | 場所6の糸を、左回りに場所3の隣へ |
| Move the thread at 3 clockwise to 5, and the thread at 8 counterclockwise to 6 | 場所3の糸を右回りに場所5へ、場所8の糸を左回りに場所6へ |
| Move the thread at 4 counterclockwise to 2, and the thread at 7 clockwise to 1 | 場所4の糸を左回りに場所2へ、場所7の糸を右回りに場所1へ |
| Slide the threads at 2 and 6 clockwise and the threads at 1 and 5 counterclockwise by one spot | 場所2と場所6の糸を右回りに、場所1と場所5の糸を左回りに1つ寄せる |

#### Kawari Kara Yatsu（変わり唐八つ）

Task 134 で足した。7手が1段で、文は唐八つの7つと同じ。**5手目と6手目の順だけが逆**（5手目が場所4と7の糸、6手目が場所3と8の糸）。

#### Kusari Tsunagi（鎖つなぎ）

Task 133 で足した。丸台の手で、1手に向かい合う2本を同時に入れかえる。はじめの2手は丸四つと同じ文。1段は4手。

| 英語 | 日本語 |
|---|---|
| Move the North thread to South, and the South thread to North (clockwise, at the same time) | 1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に） |
| Move the West thread to East, and the East thread to West (counterclockwise, at the same time) | 2面の糸を4面へ、4面の糸を2面へ（反時計回り、同時に） |
| Move the Northwest thread to Southeast, and the Southeast thread to Northwest (clockwise, at the same time) | 1・2面の境の糸を3・4面の境へ、3・4面の境の糸を1・2面の境へ（時計回り、同時に） |
| Move the Southwest thread to Northeast, and the Northeast thread to Southwest (counterclockwise, at the same time) | 2・3面の境の糸を4・1面の境へ、4・1面の境の糸を2・3面の境へ（反時計回り、同時に） |

#### Yatsu Tsukushi（八つ土筆）

Task 133 で足した。鎖つなぎのはじめの2手を2度くり返してから、斜めの2手。1段は6手で、文は鎖つなぎの4つだけ（1・2手目と3・4手目は同じ文）。

#### Edo Genji（江戸源氏）

Task 126 で足した。丸台の面の手で、1手に2本。

| 英語 | 日本語 |
|---|---|
| Move the leftmost and rightmost South threads to the center of North (left hand, right hand) | 3面の左端と右端の糸を、1面の中央へ（左手・右手） |
| Move the leftmost and rightmost North threads to the leftmost and rightmost ends of South (left hand, right hand) | 1面の左端と右端の糸を、3面の左端と右端へ（左手・右手） |
| Move the farthest and nearest East threads to the center of West (right hand, left hand) | 4面の奥と手前の糸を、2面の中央へ（右手・左手） |
| Move the farthest and nearest West threads to the center of East (right hand, left hand) | 2面の奥と手前の糸を、4面の中央へ（右手・左手） |
| Line up the threads | 位置をそろえる |

注記には、糸とおもりの出所と、何を解いた形かを足す:

| 英語 | 日本語 |
|---|---|
| The threads and the weights are from … (Beautiful Kumihimo and Accessory Recipes), p. 59. | 糸とおもりは『うつくしい組ひもと小物のレシピ』p.59から。 |
| The 3D shape is calculated: it is the one that takes the least length of silk when the North and South threads are 4.5 times as thick as the East and West threads and are pulled by 240 g weights, the others by 100 g. A real braid may be tighter or looser. | 立体は、1面と3面の糸を2面と4面の糸の4.5倍の太さにし、240gと100gのおもりで引いたときに、絹糸の長さが最も短くなる形を計算で解いたものです。締め具合は実物と違うことがあります。 |

#### Jūni Hirakara（十二平唐）

Task 127 で足した。丸台の面の手で、1手に2本。1手目と2手目は2本が交差するので、どちらの手の糸が上かを言う。

| 英語 | 日本語 |
|---|---|
| Move the second-from-left North thread to the near end of East, and the second-from-right North thread to the near end of West (right hand, left hand; left hand on top) | 1面の左から2番目の糸を4面の手前へ、1面の右から2番目の糸を2面の手前へ（右手・左手、左手が上） |
| Move the second-from-right South thread to the far end of West, and the second-from-left South thread to the far end of East (left hand, right hand; right hand on top) | 3面の右から2番目の糸を2面の奥へ、3面の左から2番目の糸を4面の奥へ（左手・右手、右手が上） |
| Move the second-from-near West thread to the left end of North, and the second-from-near East thread to the right end of North (left hand, right hand) | 2面の手前から2番目の糸を1面の左端へ、4面の手前から2番目の糸を1面の右端へ（左手・右手） |
| Move the middle West thread to the left end of South, and the middle East thread to the right end of South (left hand, right hand) | 2面の中央の糸を3面の左端へ、4面の中央の糸を3面の右端へ（左手・右手） |
| Line up the threads | 位置をそろえる |

#### Ayasugi（綾杉）

Task 128 で足した。1手に2本を同時に回すので、回る向きと「同時に」を言う（丸四つと同じ言い方）。

| 英語 | 日本語 |
|---|---|
| Move the leftmost North thread to the center of South, and the rightmost South thread to the center of North (clockwise, at the same time) | 1面の左端の糸を3面の中央へ、3面の右端の糸を1面の中央へ（時計回り、同時に） |
| Move the rightmost North thread to the center of South, and the leftmost South thread to the center of North (counterclockwise, at the same time) | 1面の右端の糸を3面の中央へ、3面の左端の糸を1面の中央へ（反時計回り、同時に） |

#### Maru Genji（丸源氏）

| 英語 | 日本語 |
|---|---|
| Move the leftmost and rightmost South threads to the center of North (left hand, right hand) | 3面の左端と右端の糸を、1面の中央へ（左手・右手） |
| Move the leftmost and rightmost North threads to the center of South (left hand, right hand) | 1面の左端と右端の糸を、3面の中央へ（左手・右手） |
| Move the farthest and nearest East threads to the center of West (right hand, left hand) | 4面の奥と手前の糸を、2面の中央へ（右手・左手） |
| Move the farthest and nearest West threads to the center of East (right hand, left hand) | 2面の奥と手前の糸を、4面の中央へ（右手・左手） |
| Line up the threads | 位置をそろえる |

#### Hira Genji（平源氏）

| 英語 | 日本語 |
|---|---|
| Move the farthest and nearest East threads to the center of West (right hand, left hand) | 4面の奥と手前の糸を、2面の中央へ（右手・左手） |
| Move the farthest and nearest West threads to the center of East (right hand, left hand) | 2面の奥と手前の糸を、4面の中央へ（右手・左手） |
| Move the second-from-left and second-from-right South threads to the center of North (left hand, right hand) | 3面の左から2番目と右から2番目の糸を、1面の中央へ（左手・右手） |
| Move the second-from-left and second-from-right North threads to the center of South (left hand, right hand) | 1面の左から2番目と右から2番目の糸を、3面の中央へ（左手・右手） |
| Move the leftmost South thread to the right of the leftmost North thread, and the rightmost South thread to the left of the rightmost North thread (left hand, right hand) | 3面の左端の糸を1面の左端の糸の右側へ、3面の右端の糸を1面の右端の糸の左側へ（左手・右手） |
| Move the leftmost and rightmost North threads to the left and right ends of South (left hand, right hand) | 1面の左端と右端の糸を、3面の左端と右端へ（左手・右手） |
| Line up the threads | 位置をそろえる |

#### Jūni Kongō S（十二金剛S）

| 英語 | 日本語 |
|---|---|
| Move the thread at 7 counterclockwise to the spot beside 2, and the thread at 1 counterclockwise to the spot beside 8 | 場所7の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所8の隣へ |
| Move the thread at 5 counterclockwise to the spot beside 12, and the thread at 11 counterclockwise to the spot beside 6 | 場所5の糸を左回りに場所12の隣へ、場所11の糸を左回りに場所6の隣へ |
| Move the thread at 9 counterclockwise to the spot beside 4, and the thread at 3 counterclockwise to the spot beside 10 | 場所9の糸を左回りに場所4の隣へ、場所3の糸を左回りに場所10の隣へ |
| Line up the threads | 位置をそろえる |

#### Jūni Kongō Z（十二金剛Z）

| 英語 | 日本語 |
|---|---|
| Move the thread at 2 clockwise to the spot beside 7, and the thread at 8 clockwise to the spot beside 1 | 場所2の糸を右回りに場所7の隣へ、場所8の糸を右回りに場所1の隣へ |
| Move the thread at 4 clockwise to the spot beside 9, and the thread at 10 clockwise to the spot beside 3 | 場所4の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所3の隣へ |
| Move the thread at 12 clockwise to the spot beside 5, and the thread at 6 clockwise to the spot beside 11 | 場所12の糸を右回りに場所5の隣へ、場所6の糸を右回りに場所11の隣へ |
| Line up the threads | 位置をそろえる |

#### Jūni Kongō Gaeshi（十二金剛返し）

| 英語 | 日本語 |
|---|---|
| S spiral (work these 3 moves 6 times): Move the thread at 7 counterclockwise to the spot beside 2, and the thread at 1 counterclockwise to the spot beside 8 | Sの組み（この3手を6回くり返す）：場所7の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所8の隣へ |
| S spiral (work these 3 moves 6 times): Move the thread at 5 counterclockwise to the spot beside 12, and the thread at 11 counterclockwise to the spot beside 6 | Sの組み（この3手を6回くり返す）：場所5の糸を左回りに場所12の隣へ、場所11の糸を左回りに場所6の隣へ |
| S spiral (work these 3 moves 6 times): Move the thread at 3 counterclockwise to the spot beside 10, and the thread at 9 counterclockwise to the spot beside 4 | Sの組み（この3手を6回くり返す）：場所3の糸を左回りに場所10の隣へ、場所9の糸を左回りに場所4の隣へ |
| Line up the threads | 位置をそろえる |
| Changeover: Move the thread at 2 over its neighbor to the spot beside 1 | 持ち替え：場所2の糸を、隣の糸を越えて場所1の隣へ |
| Changeover: Move the thread at 4 over its neighbor to the spot beside 3 | 持ち替え：場所4の糸を、隣の糸を越えて場所3の隣へ |
| Changeover: Move the thread at 6 over its neighbor to the spot beside 5 | 持ち替え：場所6の糸を、隣の糸を越えて場所5の隣へ |
| Changeover: Move the thread at 8 over its neighbor to the spot beside 7 | 持ち替え：場所8の糸を、隣の糸を越えて場所7の隣へ |
| Changeover: Move the thread at 10 over its neighbor to the spot beside 9 | 持ち替え：場所10の糸を、隣の糸を越えて場所9の隣へ |
| Changeover: Move the thread at 12 over its neighbor to the spot beside 11 | 持ち替え：場所12の糸を、隣の糸を越えて場所11の隣へ |
| Z spiral (work these 3 moves 6 times): Move the thread at 2 clockwise to the spot beside 7, and the thread at 8 clockwise to the spot beside 1 | Zの組み（この3手を6回くり返す）：場所2の糸を右回りに場所7の隣へ、場所8の糸を右回りに場所1の隣へ |
| Z spiral (work these 3 moves 6 times): Move the thread at 4 clockwise to the spot beside 9, and the thread at 10 clockwise to the spot beside 3 | Zの組み（この3手を6回くり返す）：場所4の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所3の隣へ |
| Z spiral (work these 3 moves 6 times): Move the thread at 6 clockwise to the spot beside 11, and the thread at 12 clockwise to the spot beside 5 | Zの組み（この3手を6回くり返す）：場所6の糸を右回りに場所11の隣へ、場所12の糸を右回りに場所5の隣へ |
| Changeover: Move the thread at 1 over its neighbor to the spot beside 2 | 持ち替え：場所1の糸を、隣の糸を越えて場所2の隣へ |
| Changeover: Move the thread at 3 over its neighbor to the spot beside 4 | 持ち替え：場所3の糸を、隣の糸を越えて場所4の隣へ |
| Changeover: Move the thread at 5 over its neighbor to the spot beside 6 | 持ち替え：場所5の糸を、隣の糸を越えて場所6の隣へ |
| Changeover: Move the thread at 7 over its neighbor to the spot beside 8 | 持ち替え：場所7の糸を、隣の糸を越えて場所8の隣へ |
| Changeover: Move the thread at 9 over its neighbor to the spot beside 10 | 持ち替え：場所9の糸を、隣の糸を越えて場所10の隣へ |
| Changeover: Move the thread at 11 over its neighbor to the spot beside 12 | 持ち替え：場所11の糸を、隣の糸を越えて場所12の隣へ |

#### Jūroku Kongō S（十六金剛S）

| 英語 | 日本語 |
|---|---|
| Move the thread at 9 counterclockwise to the spot beside 2, and the thread at 1 counterclockwise to the spot beside 10 | 場所9の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所10の隣へ |
| Move the thread at 7 counterclockwise to the spot beside 16, and the thread at 15 counterclockwise to the spot beside 8 | 場所7の糸を左回りに場所16の隣へ、場所15の糸を左回りに場所8の隣へ |
| Move the thread at 5 counterclockwise to the spot beside 14, and the thread at 13 counterclockwise to the spot beside 6 | 場所5の糸を左回りに場所14の隣へ、場所13の糸を左回りに場所6の隣へ |
| Move the thread at 3 counterclockwise to the spot beside 12, and the thread at 11 counterclockwise to the spot beside 4 | 場所3の糸を左回りに場所12の隣へ、場所11の糸を左回りに場所4の隣へ |
| Line up the threads | 位置をそろえる |

#### Jūroku Kongō Z（十六金剛Z）

| 英語 | 日本語 |
|---|---|
| Move the thread at 2 clockwise to the spot beside 9, and the thread at 10 clockwise to the spot beside 1 | 場所2の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所1の隣へ |
| Move the thread at 4 clockwise to the spot beside 11, and the thread at 12 clockwise to the spot beside 3 | 場所4の糸を右回りに場所11の隣へ、場所12の糸を右回りに場所3の隣へ |
| Move the thread at 6 clockwise to the spot beside 13, and the thread at 14 clockwise to the spot beside 5 | 場所6の糸を右回りに場所13の隣へ、場所14の糸を右回りに場所5の隣へ |
| Move the thread at 8 clockwise to the spot beside 15, and the thread at 16 clockwise to the spot beside 7 | 場所8の糸を右回りに場所15の隣へ、場所16の糸を右回りに場所7の隣へ |
| Line up the threads | 位置をそろえる |

#### Jūroku Kongō Gaeshi（十六金剛返し）

| 英語 | 日本語 |
|---|---|
| S spiral (work these 4 moves 6 times): Move the thread at 9 counterclockwise to the spot beside 2, and the thread at 1 counterclockwise to the spot beside 10 | Sの組み（この4手を6回くり返す）：場所9の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所10の隣へ |
| S spiral (work these 4 moves 6 times): Move the thread at 7 counterclockwise to the spot beside 16, and the thread at 15 counterclockwise to the spot beside 8 | Sの組み（この4手を6回くり返す）：場所7の糸を左回りに場所16の隣へ、場所15の糸を左回りに場所8の隣へ |
| S spiral (work these 4 moves 6 times): Move the thread at 5 counterclockwise to the spot beside 14, and the thread at 13 counterclockwise to the spot beside 6 | Sの組み（この4手を6回くり返す）：場所5の糸を左回りに場所14の隣へ、場所13の糸を左回りに場所6の隣へ |
| S spiral (work these 4 moves 6 times): Move the thread at 3 counterclockwise to the spot beside 12, and the thread at 11 counterclockwise to the spot beside 4 | Sの組み（この4手を6回くり返す）：場所3の糸を左回りに場所12の隣へ、場所11の糸を左回りに場所4の隣へ |
| Line up the threads | 位置をそろえる |
| Changeover: Move the thread at 2 over its neighbor to the spot beside 1 | 持ち替え：場所2の糸を、隣の糸を越えて場所1の隣へ |
| Changeover: Move the thread at 4 over its neighbor to the spot beside 3 | 持ち替え：場所4の糸を、隣の糸を越えて場所3の隣へ |
| Changeover: Move the thread at 6 over its neighbor to the spot beside 5 | 持ち替え：場所6の糸を、隣の糸を越えて場所5の隣へ |
| Changeover: Move the thread at 8 over its neighbor to the spot beside 7 | 持ち替え：場所8の糸を、隣の糸を越えて場所7の隣へ |
| Changeover: Move the thread at 10 over its neighbor to the spot beside 9 | 持ち替え：場所10の糸を、隣の糸を越えて場所9の隣へ |
| Changeover: Move the thread at 12 over its neighbor to the spot beside 11 | 持ち替え：場所12の糸を、隣の糸を越えて場所11の隣へ |
| Changeover: Move the thread at 14 over its neighbor to the spot beside 13 | 持ち替え：場所14の糸を、隣の糸を越えて場所13の隣へ |
| Changeover: Move the thread at 16 over its neighbor to the spot beside 15 | 持ち替え：場所16の糸を、隣の糸を越えて場所15の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 2 clockwise to the spot beside 9, and the thread at 10 clockwise to the spot beside 1 | Zの組み（この4手を6回くり返す）：場所2の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所1の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 4 clockwise to the spot beside 11, and the thread at 12 clockwise to the spot beside 3 | Zの組み（この4手を6回くり返す）：場所4の糸を右回りに場所11の隣へ、場所12の糸を右回りに場所3の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 6 clockwise to the spot beside 13, and the thread at 14 clockwise to the spot beside 5 | Zの組み（この4手を6回くり返す）：場所6の糸を右回りに場所13の隣へ、場所14の糸を右回りに場所5の隣へ |
| Z spiral (work these 4 moves 6 times): Move the thread at 8 clockwise to the spot beside 15, and the thread at 16 clockwise to the spot beside 7 | Zの組み（この4手を6回くり返す）：場所8の糸を右回りに場所15の隣へ、場所16の糸を右回りに場所7の隣へ |
| Changeover: Move the thread at 1 over its neighbor to the spot beside 2 | 持ち替え：場所1の糸を、隣の糸を越えて場所2の隣へ |
| Changeover: Move the thread at 3 over its neighbor to the spot beside 4 | 持ち替え：場所3の糸を、隣の糸を越えて場所4の隣へ |
| Changeover: Move the thread at 5 over its neighbor to the spot beside 6 | 持ち替え：場所5の糸を、隣の糸を越えて場所6の隣へ |
| Changeover: Move the thread at 7 over its neighbor to the spot beside 8 | 持ち替え：場所7の糸を、隣の糸を越えて場所8の隣へ |
| Changeover: Move the thread at 9 over its neighbor to the spot beside 10 | 持ち替え：場所9の糸を、隣の糸を越えて場所10の隣へ |
| Changeover: Move the thread at 11 over its neighbor to the spot beside 12 | 持ち替え：場所11の糸を、隣の糸を越えて場所12の隣へ |
| Changeover: Move the thread at 13 over its neighbor to the spot beside 14 | 持ち替え：場所13の糸を、隣の糸を越えて場所14の隣へ |
| Changeover: Move the thread at 15 over its neighbor to the spot beside 16 | 持ち替え：場所15の糸を、隣の糸を越えて場所16の隣へ |

#### Jūroku Kongō Nejiri Z（十六金剛ねじりZ）

| 英語 | 日本語 |
|---|---|
| Move the thread at 14 clockwise to the spot beside 5, and the thread at 6 clockwise to the spot beside 13 | 場所14の糸を右回りに場所5の隣へ、場所6の糸を右回りに場所13の隣へ |
| Move the thread at 4 clockwise to the spot beside 7, and the thread at 8 counterclockwise to the spot beside 3 | 場所4の糸を右回りに場所7の隣へ、場所8の糸を左回りに場所3の隣へ |
| Move the thread at 2 clockwise to the spot beside 9, and the thread at 10 clockwise to the spot beside 1 | 場所2の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所1の隣へ |
| Move the thread at 16 counterclockwise to the spot beside 11, and the thread at 12 clockwise to the spot beside 15 | 場所16の糸を左回りに場所11の隣へ、場所12の糸を右回りに場所15の隣へ |
| Line up the threads | 位置をそろえる |

#### Jūroku Kongō Nejiri S（十六金剛ねじりS）

| 英語 | 日本語 |
|---|---|
| Move the thread at 5 counterclockwise to the spot beside 14, and the thread at 13 counterclockwise to the spot beside 6 | 場所5の糸を左回りに場所14の隣へ、場所13の糸を左回りに場所6の隣へ |
| Move the thread at 7 counterclockwise to the spot beside 4, and the thread at 3 clockwise to the spot beside 8 | 場所7の糸を左回りに場所4の隣へ、場所3の糸を右回りに場所8の隣へ |
| Move the thread at 9 counterclockwise to the spot beside 2, and the thread at 1 counterclockwise to the spot beside 10 | 場所9の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所10の隣へ |
| Move the thread at 11 clockwise to the spot beside 16, and the thread at 15 counterclockwise to the spot beside 12 | 場所11の糸を右回りに場所16の隣へ、場所15の糸を左回りに場所12の隣へ |
| Line up the threads | 位置をそろえる |

#### Marukara（丸唐）

Task 136 で足した。手順はレシピ本 p.66。2本は台の向かい合う所から同じ向きに回るので、角八つと同じく、手の左右でなく回る向きを添える。「中央」は5本の真ん中。

| 英語 | 日本語 |
|---|---|
| Move the second-from-left North thread to the far end of East, and the second-from-right South thread to the near end of West (clockwise, at the same time) | 1面の左から2番目の糸を4面の奥へ、3面の右から2番目の糸を2面の手前へ（時計回り、同時に） |
| Move the middle East thread to the right end of South, and the middle West thread to the left end of North (clockwise, at the same time) | 4面の中央の糸を3面の右端へ、2面の中央の糸を1面の左端へ（時計回り、同時に） |
| Move the second-from-right North thread to the far end of West, and the second-from-left South thread to the near end of East (counterclockwise, at the same time) | 1面の右から2番目の糸を2面の奥へ、3面の左から2番目の糸を4面の手前へ（反時計回り、同時に） |
| Move the middle East thread to the right end of North, and the middle West thread to the left end of South (counterclockwise, at the same time) | 4面の中央の糸を1面の右端へ、2面の中央の糸を3面の左端へ（反時計回り、同時に） |
| Line up the threads | 位置をそろえる |

#### Hirakara（平唐）

Task 135 で足した。手順はレシピ本 p.67。文の形は十二平唐と同じで、2面と4面の糸が2本多いので、3手目が「3番目」になる。4手目の「中央」は5本の真ん中。

| 英語 | 日本語 |
|---|---|
| Move the second-from-left North thread to the near end of East, and the second-from-right North thread to the near end of West (right hand, left hand; left hand on top) | 1面の左から2番目の糸を4面の手前へ、1面の右から2番目の糸を2面の手前へ（右手・左手、左手が上） |
| Move the second-from-right South thread to the far end of West, and the second-from-left South thread to the far end of East (left hand, right hand; right hand on top) | 3面の右から2番目の糸を2面の奥へ、3面の左から2番目の糸を4面の奥へ（左手・右手、右手が上） |
| Move the third-from-near West thread to the left end of North, and the third-from-near East thread to the right end of North (left hand, right hand) | 2面の手前から3番目の糸を1面の左端へ、4面の手前から3番目の糸を1面の右端へ（左手・右手） |
| Move the middle West thread to the left end of South, and the middle East thread to the right end of South (left hand, right hand) | 2面の中央の糸を3面の左端へ、4面の中央の糸を3面の右端へ（左手・右手） |
| Line up the threads | 位置をそろえる |

#### Naiki（内記）

| 英語 | 日本語 |
|---|---|
| Move the thread at 1 clockwise to the spot beside 3, and the thread at 9 clockwise to the spot beside 11 | 場所1の糸を右回りに場所3の隣へ、場所9の糸を右回りに場所11の隣へ |
| Move the thread at 3 clockwise to the spot beside 5, and the thread at 11 clockwise to the spot beside 13 | 場所3の糸を右回りに場所5の隣へ、場所11の糸を右回りに場所13の隣へ |
| Move the thread at 5 clockwise to the spot beside 7, and the thread at 13 clockwise to the spot beside 15 | 場所5の糸を右回りに場所7の隣へ、場所13の糸を右回りに場所15の隣へ |
| Move the thread at 15 clockwise to 1, and the thread at 7 clockwise to 9 | 場所15の糸を右回りに場所1へ、場所7の糸を右回りに場所9へ |
| Move the thread at 2 counterclockwise to the spot beside 16, and the thread at 10 counterclockwise to the spot beside 8 | 場所2の糸を左回りに場所16の隣へ、場所10の糸を左回りに場所8の隣へ |
| Move the thread at 16 counterclockwise to the spot beside 14, and the thread at 8 counterclockwise to the spot beside 6 | 場所16の糸を左回りに場所14の隣へ、場所8の糸を左回りに場所6の隣へ |
| Move the thread at 14 counterclockwise to the spot beside 12, and the thread at 6 counterclockwise to the spot beside 4 | 場所14の糸を左回りに場所12の隣へ、場所6の糸を左回りに場所4の隣へ |
| Move the thread at 4 counterclockwise to 2, and the thread at 12 counterclockwise to 10 | 場所4の糸を左回りに場所2へ、場所12の糸を左回りに場所10へ |
