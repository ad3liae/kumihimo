# Task 101: 角八つ組を絹糸から解く

指示書と結果は `docs/tasks/101-kaku-yatsu-from-silks.md`。研究用の Python で、製品コード（Swift）とアプリの資源には触れない。
解く決まりは Task 095〜099 のまま（長さの和が最小、重なり無し、曲げ無し、点は 3 次元で自由、繰り返し、区間のねじの角は 0 に固定）。

**アプリへ渡す形は `export/kaku-yatsu-8.json` と `.f32`**（形式は `Scripts/task097/FORMAT.md` の版 1。欄を 1 つ足してある: `numbering`＝糸の番号と、教科書の図の場所の対応）。
**アプリには Task 102 で載せた。**`export/` はアプリの資源の正本で、`Scripts/task098/copy_sections.sh` が写す。番号はこのままアプリの台の場所の番号になった
（`docs/tasks/102-app-kaku-yatsu.md` の結果 3 節。書き出しの見出しの「アプリの番号はまだ決めていない」は、当時の文のまま）。

## 入れ方

Task 075 の venv（`.build/task075/venv`、`Scripts/task097/requirements.txt`）と C のコンパイラ。Task 094〜099 のスクリプトを読んで使う。
解きは `.build/task101/runs/`、絵は `.build/task101/peek/` に出る（どちらも git の外）。

写真は本のものなので git に入れない。`.build/sources/` の PDF から、埋め込まれた画像をそのまま取り出して `.build/task101/photo/` に置く。

```
pdfimages -j -f 7  -l 7  ".build/sources/うつくしい組ひもと小物のレシピ.pdf" .build/task101/photo/r07    # p.5
pdfimages -j -f 58 -l 59 ".build/sources/かわいい組ひもの教科書.pdf"         .build/task101/photo/t      # p.58, p.59
```

## 作り直す順

`P=.build/task075/venv/bin/python` として。

| コマンド | すること | 時間 |
| --- | --- | --- |
| `$P Scripts/task101/kaku.py` | 2 冊の手順を別々に符号にして比べる。上を通る表、周期、次の番号 | すぐ |
| `$P Scripts/task101/tubes.py solve --lam 5 --reading inside --turn zero` | 一段目（管 8 本）。`reading` は `inside`／`outside`、`turn` は `zero`／`free` | 1 本 5〜11 秒 |
| `$P Scripts/task101/tubes.py table`、`same` | 一段目の表。2 つの読み・鏡・天地の重ね合わせ | 数秒 |
| `$P Scripts/task101/silks.py laid` | 二段目の束の敷き方（解かない） | 数秒 |
| `$P Scripts/task101/silks.py ladder least --to 1.5`、`ladder own --to 1.5` | 二段目の梯子。5 D から 0.25 D ずつ | 1 本 13〜67 秒、2 本を並べて 7 分 |
| `$P Scripts/task101/silks.py rung least 1.75 1.65`、`rung own 1.75 1.65` | **採った λ**。ほかに `rung least 2.75 2.67`、`rung least 1.75 1.7`、`1.75 1.6`、`--turn free` | 1 本 12〜71 秒 |
| `$P Scripts/task101/silks.py table` | Σℓ の表 | すぐ |
| `$P Scripts/task101/square.py check`、`kongo`、`solves` | 四角さ。答えの分かる形、八つ金剛 S、全部の解 | 1 分 |
| `$P Scripts/task101/photo.py known`、（引数なし）、`solves` | 答えの分かる縞、2 冊の写真、写真と同じ読みを当てた全部の解 | `solves` は 3 分 |
| `$P Scripts/task101/draw.py beside`、`round 1.65`、`patterns 1.65`、`cuts` | 絵 | 1 分 |
| `$P Scripts/task101/write.py`、`write.py check` | 書き出しと、097 の確かめ | 数秒 |

## 気をつけること

- 糸の番号は、教科書 p.58 の「組みはじめ」の図を上から見て時計回り（`kaku.PLACES`）。**配列の添字は番号 − 1。**
- `photo.py` は Task 094 の光の関数を読むとき、この Task の `tubes`・`photo` などを一時的に退かせる。古い Task に同じ名前のモジュールがあり、そちらを読む作りだからである。
- 2 D より詰めた所では、どこから詰めたかで Σℓ が 0.1〜0.3% 違う形に落ち着く。1.65 D は 2・1.75・1.7 D の 3 つから解いて、一番短かった 1.75 D からのものを採った。
