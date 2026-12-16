# Task 103: 十六金剛ねじり組を絹糸から解く（糸ごとに張力を変える）

指示書と結果は `docs/tasks/103-jyuroku-kongo-nejiri.md`。研究用の Python で、製品コード（Swift）とアプリの資源には触れない。

**決まりを 1 つ拡げた。** これまでは「重なり無しで Σℓ が最小」（どの糸も同じ張力）。ここでは「重なり無しで **E = Σ wᵢ ℓᵢ** が最小」（wᵢ は糸 i の張力、比だけに意味がある）。
曲げ無し・点は 3 次元で自由・繰り返しの条件は Task 095〜101 のまま。**w がすべて 1 なら前の式と 1 ビットも違わない**（`pulled.py` が確かめる）。
もう 1 つ、区間のねじの角は**自由**にする。この組みはねじれる帯であることが答えだからである（099・101 は 0 に固定）。

**渡す形は `export/jyuroku-kongo-nejiri-16.json` と `.f32`**（形式は `Scripts/task097/FORMAT.md` の版 1。欄を 2 つ足してある: `tension`＝糸ごとの wᵢ、
`numbering`＝糸の番号と本の図の場所の対応）。**アプリには Task 104 で入れた**（S はその鏡、`Scripts/task104/`）。

## 入れ方

Task 075 の venv（`.build/task075/venv`、`Scripts/task097/requirements.txt`）と C のコンパイラ。Task 094〜099 のスクリプトを読んで使う。
解きは `.build/task103/runs/`、絵は `.build/task103/peek/` に出る（どちらも git の外）。`pulled.py` の確かめは、Task 097・099・101 の解き（`.build/`）と Task 101 のスクリプトも読む。

写真は本のものなので git に入れない。`.build/sources/` の PDF から、埋め込まれた画像をそのまま取り出す。

```
pdfimages -j -f 22 -l 22 ".build/sources/うつくしい組ひもと小物のレシピ.pdf" .build/task103/photo/r22      # p.20
pdfimages -j -f 88 -l 89 ".build/sources/かわいい組ひもの教科書.pdf"         .build/task103/photo/t88      # p.88, p.89
```

## 作り直す順

`P=.build/task075/venv/bin/python` として。

| コマンド | すること | 時間 |
| --- | --- | --- |
| `$P Scripts/task103/nejiri.py` | 手順（p.65）を符号にし、十六金剛組 Z（p.63）、教科書 p.88 の Z-凹凸ねじり16本組（同じ組み）と比べる | すぐ |
| `$P Scripts/task103/pulled.py` | w = 1 が前の式と同じこと、勾配、答えの分かる 2 本の巻き合い | 1 分 |
| `$P Scripts/task103/ribbon.py` | 平たさ・らせん・縁の糸の測り方を、答えの分かる帯で | すぐ |
| `$P Scripts/task103/tubes.py ladder 1`、`1.5`、`2`、`3` | 一段目（管 16 本）。5 D から詰める | 4 本並べて 3 分 |
| `$P Scripts/task103/tubes.py across`、`table` | 別の w の解から解き直して同じ所に着くか。一段目の表 | 二段目と並べて 19 分、すぐ |
| `$P Scripts/task103/silks.py ladder 1 least --to 1`、`1 own`、`1.5 least`、`1.5 own` | 二段目（絹糸 10 本の束）。1.25 D で「すり抜けた」と止まる（**検査の誤り**。`Scripts/task105/README.md`） | 4 本並べて 35 分 |
| `$P Scripts/task103/silks.py rung 1 least 1.5 1.45`、`1.5 1.4`、`1.4 1.35`、`1.35 1.3`、`rung 1 own` も同じ（1.35 まで） | 写真に合う λ のまわりの細かい段。**採ったのは `1 least` の 1.45** | 1 段 1〜3 分 |
| `$P Scripts/task103/silks.py pull 1 least 1.5 --at 2`、`3`、`0.5` | 同じ λ のまま w だけ変えて解き続ける | 1〜3 分（0.5 は「すり抜けた」と止まる。同じ検査の誤り） |
| `$P Scripts/task103/silks.py table` | 二段目の表 | 数秒 |
| `$P Scripts/task103/photo.py known`、（引数なし） | 答えの分かる帯、写真（レシピ本と教科書） | 数秒 |
| `$P Scripts/task103/picture.py solves` | 全部の解を写真と同じ読みで。合う λ | 1.5 分 |
| `$P Scripts/task103/picture.py beside 1:least:1.45 1:own:1.45 1.5:least:1.5 3:least:1.5`、`cuts 1:least:1.45 1.5:least:1.5 2:least:1.5 3:least:1.5`、`pulls 3` | 絵 | 数秒 |
| `$P Scripts/task103/write.py`、`write.py check` | 書き出しと、097 の確かめ | 数秒 |

## 気をつけること

- 糸の番号は、p.65 の配色の図を北の左から時計回り（`nejiri.PLACES`）。**配列の添字は番号 − 1。**
- 目の傾きの符号は**紐を縦に置いて ＼ が正**（`docs/measurement-procedures.md`「角の符号の取り決め」）。横に置いた絵では ＼ が ／ に見える。
- 管の λ は 2 D までしか詰まらない。1.75 D から下は別の形に折れ曲がるか、糸が抜ける。束の形が変われる絹糸はその先へ行ける。
