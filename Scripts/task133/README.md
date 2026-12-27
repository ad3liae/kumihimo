# Task 133: 鎖つなぎ組と八つ土筆組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/133-kusari-tsukushi-from-silks.md`。段階1（研究）の Python と、段階2の色選び・アプリの絵。

**道具は Task 123〜130 のものを、この2つの組みの手と 8 本で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` を渡す）。解き方も同じ: 8本とも絹糸10本、
張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側。123〜131 のファイルは変えていない。

**どちらの組みを動かすかは、環境変数 `TASK133` で選ぶ**（`kusari` ＝ 鎖つなぎ組、`tsukushi` ＝ 八つ土筆組）。解・絵の置き場もそれで分かれる（`.build/task133/kusari/`・`.build/task133/tsukushi/`）。

この2つの組みで違うところ:

- **区間は本の1段。** 1段で向かい合う2本が入れかわり、色は1段、糸は2段で戻る。八つ土筆の縦横の4本は1段に2回運ばれ、段の終わりには元の場所に居る。
- **ねじの角は 0。** どちらの組みも、軸に垂直な鏡に映して 90° 回すと自分に重なる（`wound.py`）ので、どちらへねじれるかを決めるものが無い。
- **1段に運ぶ糸の数が違う**（鎖つなぎ 8、八つ土筆 12）。λ は、運ぶ糸1本あたりの長さ（0.4125 D）でそろえた。
- 糸は台に1本ずつ等しい間（45°）で立つ。番号はアプリの場所 1〜8 と同じ（1 が 1面、時計回りに 2 が 4・1面の境、3 が 4面、…）。
- レシピ本には鎖つなぎ組だけがある（写真 p.4 の1、手順 p.46）。撚りの無い糸なので、鎖つなぎの λ はこの写真で決めた。**写真の色は p.46 の図と 129・131 が入れかわっている**（`read_photos.py`）。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.54〜57 の手を符号にする。糸と色の戻り、鏡、初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手と 8 本で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 8 本を組みひもの語として読み、もう一方の組み・上下を逆に読んだもの・鏡と比べる |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task129/` と同じ |
| `unturned.py` | ねじを自由にした解のねじをほどいてから、0 でもう一度解く。**`silks.py rung … --turn zero` は、もとの解のねじを保つだけで 0 には戻さない** |
| `peek.py` | 解を 1 つ描く。配色は教科書の図の2色と、縦・横・左斜め・右斜めの4色 |
| `shapes.py` | 断面の丸さ・表面の凹凸・芯の空き。`stitches` は目の長さと線の見え方、`three` は丸四つ・鎖つなぎ・八つ土筆の表、`cuts` は切り口の絵、`apart` は2つの解の束の芯がどれだけ離れているか |
| `read_photos.py` | 写真と、解を同じ配色で描いた絵を、同じ読み方で読む。1段 ÷ 幅、線の順と傾き、並べた絵 |
| `out.py` | 解を Task 097 の形式で `export/` に書く（git に入れる）。`out.py check` は検査を分けて同時に走らせる |
| `choose_colouring.py` | 段階2。教科書 p.54・p.56 の組みはじめの図の糸の色を測り、30 色から選ぶ |
| `shoot.sh` | 段階2。アプリの 3D とカードを撮る（iPad に向ける） |

## 作り直すとき

`.build/task075/venv/bin/python` で、上から順に。1つの解は 1〜10 分（2〜3 スレッド）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task133/hands.py
export TASK133=kusari
$P Scripts/task133/tubes.py ladder 5 4.5 4 3.5 3 2.5 --turn zero               # 管。--turn free も
$P Scripts/task133/silks.py laid
$P Scripts/task133/silks.py ladder least --turn zero --to 2.5 --step 0.5       # ねじらない敷き方。own（ねじる）も同じ
$P Scripts/task133/silks.py rung least 3.5 3.3 --turn zero --frm silks_least_zero_lam3.5      # own も同じ
$P Scripts/task133/silks.py back loose --frm silks_least_zero_lam3.3           # 広げて戻す
$P Scripts/task133/silks.py back tight --frm silks_least_zero_lam3.3           # 詰めて戻す
$P Scripts/task133/silks.py rung least 3.3 3.3 --turn free --frm silks_tight_least_lam3.3 --tag tightfree_least   # ねじ自由
$P Scripts/task133/unturned.py silks_tightfree_least_lam3.3 unturned_least     # そのねじをほどいて 0 で解き直す（採った解）
$P Scripts/task133/silks.py dans silks_tight_least_lam3.3 --repeats 2          # 2段を区間にして揺らす
export TASK133=tsukushi
$P Scripts/task133/tubes.py ladder 7.5 7 6 5 4 3.5 3 --turn zero
$P Scripts/task133/silks.py laid
$P Scripts/task133/silks.py ladder least --turn zero --to 4.5                  # own も同じ
$P Scripts/task133/silks.py rung least 5.25 4.95 --turn zero --frm silks_least_zero_lam5.25   # own も同じ。back loose・tight は上と同じ（tight が採った解）
$P Scripts/task133/silks.py rung least 4.95 4.95 --turn free --frm silks_tight_least_lam4.95 --tag bestfree_least
$P Scripts/task133/silks.py dans silks_tight_least_lam4.95 --repeats 2
# ここからは、どちらの組みでも
$P Scripts/task133/wound.py <解>; $P Scripts/task133/shapes.py <解>; $P Scripts/task133/shapes.py stitches <解>
$P Scripts/task133/shapes.py apart <採った解> <ほかの2つ>; $P Scripts/task133/shapes.py three <鎖つなぎの解> <八つ土筆の解>
$P Scripts/task133/read_photos.py photos; $P Scripts/task133/read_photos.py solves; $P Scripts/task133/read_photos.py drawn <解>; $P Scripts/task133/read_photos.py beside <解>
$P Scripts/task133/out.py && $P Scripts/task133/out.py check
```

- **採る解は `out.py` の `TAKEN`**: λ が同じ3つの解（順に詰めた・広げて戻した・詰めて戻した）のうち、いちばん短いもの。鎖つなぎは、それを自由にしてからねじをほどいて 0 で解き直したものがもっと短いので、そちら。
- 写真（`.build/task133/photo/`）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。
- `shoot.sh` は iPad に向ける（iPhone は写る長さが足りない）。
