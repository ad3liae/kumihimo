# Task 114: ねじり三角組を絹糸から解く

指示書と結果は `docs/tasks/114-nejiri-sankaku.md`。研究用の Python で、製品コード（Swift）とアプリの資源には触れない。

**決まりは Task 095〜112 のまま**（絹糸 10 本、曲げ無し、張力は全部 1、重なり無しで長さの和が最小、上を通る糸は内側）。接触と巻き数の数え方は Task 105 の直したもの（`wide.py`・`sound.py`）。
**区間は 1 段**（6 手）。名札のずらし（`hands.py` の `src`）で次の段へつなぎ、**区間のねじの角は自由**（この組みはねじれるので、ねじは答えの一部）。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.106 の手順を符号にし、1段目終了の図と照らす。上下の表、戻る段数、初めの形 |
| `one.py` | 一段目（糸 1 本 ＝ 太さ D の管）。λ の梯子、ねじの角は自由 |
| `cut.py` | 断面の測り方（3倍の波、三角の回り、溝、どの組が角に来るか、横から見た幅）。答えの分かる形での確かめ、八つ金剛 S・角八つとの比べ、管・絹糸の表 |
| `two.py` | 二段目（1 糸に絹糸 10 本）。敷いて解く（ねじる・ねじらない）、梯子、広げて・詰めて戻す、節点の間隔をそろえる |
| `photo.py` | 写真の読み方（1 回転 ÷ 幅、溝の傾き、見かけの幅の最大 ÷ 最小）。描いた縞での確かめ |
| `picture.py` | 解を写真の配色・斜めの光で描き、写真と同じ読み方で読む。並べた絵、断面の絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。その検査 |
| `lean.py` | 三角の片寄り（追記）。1 段の上下が 1/3 回転で重ならないこと、3 つの角の半径と軸からの離れ、横から見た中心線と幅のゆれ（写真と解）、目盛りを付けた絵 |

## 作り直す順

Task 097 の入れ方のとおり（Python の環境、C の核）。`P=.build/task075/venv/bin/python` として。

| コマンド | すること | 時間（M1） |
| --- | --- | --- |
| `pdfimages -j -f 106 -l 107 ".build/sources/かわいい組ひもの教科書.pdf" .build/task114/photo/t` | p.106・p.107 の写真（`t-000.jpg`・`t-001.jpg`。git に入れない） | 数秒 |
| `$P Scripts/task114/hands.py` | 手順の表と照らし合わせ | 数秒 |
| `$P Scripts/task114/one.py ladder 5 4.5 4 3.5 3 2.75 2.5 2.25 2 1.9 1.8 1.7 1.6 1.5 1.4 1.3 1.2 1.1 1 --turned T`（T = 0・20・-20 を 3 本並べて） | 管の梯子 | 58 解で 11 分 |
| `$P Scripts/task114/one.py table`、`check` | 管の表 | 数秒 |
| `$P Scripts/task114/cut.py check`、`others`、`tubes` | 測り方の確かめ、八つ金剛 S・角八つ、管の形の表 | 数秒〜20 秒 |
| `$P Scripts/task114/two.py lay own --cores 5 --lam 5`、`lay least --cores 5 --lam 5` | 絹糸を 5 D の管の芯に敷いて解く | 2 分、11 分 |
| `$P Scripts/task114/two.py ladder own --frm silks_own_c5_lam5 4 3.5 … 1.2`、`ladder least --frm silks_least_c5_lam5 4.5 4 … 1.2`、`ladder own --frm silks_own_c5_lam1.2 1.1 1` | 絹糸の梯子（**1 つめの引数 `own`・`least` は形だけ。書かないと最初の λ を取られる**） | 2 本並べて 50 分 |
| `$P Scripts/task114/two.py lay own --cores 1.9 --lam 1.9` | 確かめ: 1.9 D の管（ねじが大きい）から直接敷く | 5 分 |
| `$P Scripts/task114/two.py back loose --frm silks_own_c5_lam1.3`、`back tight --frm …` | 広げて戻す、詰めて戻す | 2 本並べて 12 分 |
| `$P Scripts/task114/two.py respace --frm silks_tight0.9_own_c5_lam1.3 --step 0.5`、`respace --frm silks_least_c5_lam1.3 --step 0.5` | 節点の間隔を 0.5 d_f にそろえて解き直す | 2 本並べて 4 分 |
| `$P Scripts/task114/two.py table`、`cut.py silks` | 絹糸の表、絹糸の形の表 | 数秒、20 秒 |
| `$P Scripts/task114/photo.py known`、`photo.py` | 写真の読み方の確かめ、写真の読み | 数秒 |
| `$P Scripts/task114/picture.py solves tubes`、`solves silks`、`read NAME …` | 解を写真と同じ読み方で読む、合う λ | 各 5〜10 分 |
| `$P Scripts/task114/picture.py beside silks_loose1.25_own_c5_lam1.3 silks_own_c5_lam1.4`、`cuts silks@5 silks@2 silks_loose1.25_own_c5_lam1.3 tubes@1.9` | 並べた絵、断面の絵 | 1 分、10 秒 |
| `$P Scripts/task114/out.py silks_loose1.25_own_c5_lam1.3`、`out.py check` | 書き出しと検査 | 数秒、10 秒 |
| `$P Scripts/task114/lean.py hands`、`shape`、`sides`、`picture` | 追記: 1 段の上下と 1/3 回転、三角の片寄り（27 解）、横から見たゆれ（写真と 6 解）、`repeat.png`（採った解と十六金剛ねじりに段と 1 回転の目盛り） | 数秒、30 秒、1 分、12 秒 |

`out.py` が書くのは、名前を渡した解が、その λ で落ち着いた、**節点の間隔が 0.5 d_f の 3% 以内**の解のうち一番短いときだけ（Task 112 と同じ）。

解きは `.build/task114/runs/`、絵は `.build/task114/peek/`、写真は `.build/task114/photo/`（どれも git の外）。
