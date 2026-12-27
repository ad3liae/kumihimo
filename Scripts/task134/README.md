# Task 134: 変わり唐八つ組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/134-kawari-kara-yatsu-from-silks.md`。段階1（研究）の Python と、段階2の色選び・アプリの絵。

**道具は Task 123・125・129 のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` を渡す）。解き方も同じ: 8本とも絹糸10本、
張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側。123〜133 のファイルは変えていない。

唐八つ組（Task 125）と違うところは1つだけ: **教科書の図5と図6の順が逆。** 糸の行き先・回る向き・初めのスリットは同じで、東と西の組のとなり合う2本の、どちらが上を通るかが入れかわる。

- **糸どうしの巻きつき（輪の回り数）では唐八つ組と見分けられない**（28組とも同じ）。組みひもの語（`wound.py`）では違う組み。検査も書き出しも、最後は語で確かめる。
- **レシピ本には載っていない。** 撚りの無い糸の写真が無いので、λ は教科書の頭の写真2枚（p.62 と唐八つ組の p.60、同じ糸・同じ版組み）を同じ読み方で比べて決めた（`read_photos.py photos`）。
- **`KARA_ORDER=swap`** を付けると、どれも【4】を【3】より先にした組みを扱い、解と絵は `.build/task134/swap/` に分かれる。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.62〜63 の手を符号にする。唐八つ組（`kara`・`kara_swap`）と【4】先（`swap`）も |
| `base.py` | Task 123 の `one`・`two` をこの組みの手で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 語を唐八つ組・【4】先・鏡・外側の読みと比べる。回したもの、図3から始めたもの、端を入れかえたものも。解の名を渡すと、絹糸の組ごとに読む |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task129/` と同じ |
| `unturned.py` | ねじを自由にした解のねじをほどいてから、0 でもう一度解く（Task 133 の写し） |
| `peek.py` | 解を1つ描く。配色は頭の写真の2色（`figure`）と p.63 の2例（`tail`・`halves`） |
| `shapes.py` | 断面の幅÷厚さと箱を埋める割合を、唐八つ組の同じ λ の解・載せてある組みと並べる。`cuts` は切り口の絵、`apart` は2つの解の束の芯のずれ |
| `read_photos.py` | 写真と、解を同じ配色で描いた絵を、同じ読み方で読む。1段÷幅、色の並び、「く」の形、裏表、p.63 の腕。`app`・`both` はアプリの絵 |
| `out.py` | 解を Task 097 の形式で `export/` に書く（git に入れる）。`out.py check` は検査と、どの組みか |
| `choose_colouring.py` | 段階2。教科書 p.62 の組みはじめの図の糸の色を測り、30 色から選ぶ |
| `shoot.sh` | 段階2。アプリの 3D とカードを、唐八つ組と同じ条件で撮る（iPad に向ける） |

## 作り直すとき

`.build/task075/venv/bin/python` で、上から順に。1つの解は 0.5〜7 分。並べて走らせるときは `VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1` を付ける（付けないと、1本が全部のコアを取り合う）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task134/hands.py; $P Scripts/task134/wound.py                       # 手と、どの組みひもか（解く前の形で）
$P Scripts/task134/tubes.py ladder 5 4 3.5 3 2.5 2.25 2 --turn zero            # 管。--turn free も
$P Scripts/task134/silks.py laid
$P Scripts/task134/silks.py ladder least --turn zero --to 2.5 --step 0.5       # ねじらない敷き方。own（ねじる）も同じ
$P Scripts/task134/silks.py rung least 2.5 2.25 --turn zero --frm silks_least_zero_lam2.5
$P Scripts/task134/read_photos.py photos; $P Scripts/task134/read_photos.py solves     # 写真と解の 1段 ÷ 幅。λ はここで決まる
$P Scripts/task134/silks.py rung least 3 2.55 --turn zero --frm silks_least_zero_lam3  # own も同じ（--frm は own の 3 D）
$P Scripts/task134/silks.py back loose --frm silks_least_zero_lam2.55          # 広げて戻す
$P Scripts/task134/silks.py back tight --frm silks_least_zero_lam2.55          # 詰めて戻す
$P Scripts/task134/silks.py rung least 2.55 2.55 --turn free --frm silks_loose_least_lam2.55 --tag loosefree_least   # ねじ自由
$P Scripts/task134/unturned.py silks_loosefree_least_lam2.55 unturned2_least   # そのねじをほどいて 0 で解き直す（採った解）
$P Scripts/task134/silks.py dans silks_loose_least_lam2.55 --repeats 2         # 2段を区間にして揺らす
# 【4】先（別の組み）: 管を 5 D だけ解き、ladder least と rung least 3 2.55 を KARA_ORDER=swap で
T=silks_unturned2_least_lam2.55
$P Scripts/task134/wound.py $T; $P Scripts/task134/shapes.py; $P Scripts/task134/shapes.py of $T
$P Scripts/task134/shapes.py apart $T silks_least_zero_lam2.55 silks_loose_least_lam2.55 silks_tight_least_lam2.55
$P Scripts/task134/read_photos.py colours $T                                   # beside・vee・faces・arms も同じ
$P Scripts/task134/out.py && $P Scripts/task134/out.py check
```

- **採る解は `out.py` の `TAKEN`**: ねじ 0 で落ち着いた解のうち、いちばん短いもの。広げて戻した解を自由にし、そのねじをほどいて 0 で解き直したもの。
- **頭の写真に写る面が裏だという読みは、目で見たもの。** 色の並びの一致度は、表でも裏でもほとんど変わらない（`colours`・`vee`）。
- 写真（`.build/task134/photo/`）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。
