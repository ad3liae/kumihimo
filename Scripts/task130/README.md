# Task 130: 十二金剛組 S・Z を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/130-juni-kongo-from-silks.md`。段階1（研究）の Python と、段階2の色選び・アプリの絵。

**道具は Task 129（十六金剛組）のものを、この組みの手と 12 本で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` を渡す）。解き方も同じ: 12本とも絹糸10本、
張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側、**ねじの角は自由**（`--turn free`）。123〜129 のファイルは変えていない。

この組みで違うところ:

- **区間は本の1段**（3手、6本）。2段でどの糸も1度ずつ運ばれ、4段で全部の糸が元の場所に戻る。
- **1段に運ぶ糸の数が、3つの金剛組で違う**（八つ 4、十二 6、十六 8）。λ を比べるときは、運ぶ糸1本あたりの長さで見る（`shapes.py kongo`）。八つ金剛の 2.67 D は2段の長さである。
- **6対は 32 のスリットに等しい間で並ばない**（5・6・5・5・6・5）。解くときの初めの形は等しい間（30°ごと）に立てる。台の絵は本の図のスリットのまま。
- **S だけを解き、Z は鏡で作る**（`wound.py` が、S の手を鏡に映したものと p.40 の手が同じ組みひもだと確かめる）。鏡はスリット n を 3 − n に写す。
- 写真は教科書のものだけ（レシピ本の目次に十二金剛組は無い）。
- 番号とプリセットの鍵は、Task 098 で外す前と同じ（場所 1〜12 ＝ スリット 1・2・6・7・…・28・29、`juni-kongo-s-12`・`juni-kongo-z-12`）。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.41・p.40 の3手を符号にする。「1段目終了」の図、鏡、糸と色の戻り。初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手と 12 本で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 12 本を組みひもの語として読み、S・Z・上下を逆に読んだもの・鏡と比べる |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task129/` と同じ |
| `peek.py` | 解を 1 つ描く。配色は教科書の頭の写真、12 色 |
| `shapes.py` | 切り口の丸さ・芯の空き・八つ金剛組 S の何倍の太さか。`cuts` は切り口の絵、`apart` は2つの解の束の芯がどれだけ離れているか、`kongo` は3つの金剛組 S の表 |
| `read_photos.py` | 教科書の写真2枚（と八つ金剛組の2枚）と、解を同じ配色で描いた絵を、同じ読み方で読む。色の周期 ÷ 幅、帯の傾き（測り方6）、色の順、並べた絵 |
| `out.py` | S を Task 097 の形式で `export/` に書き、鏡で Z を書く（git に入れる）。`out.py check` は検査を分けて同時に走らせる |
| `choose_colouring.py` | 段階2。教科書 p.41・p.40 の組みはじめの図の糸の色を測り、30 色から選ぶ |
| `shoot.sh` | 段階2。写真に近い色と見本配色で、アプリの 3D とカードを撮る（iPad に向ける） |

## 作り直すとき

`.build/task075/venv/bin/python` で、上から順に。解は `.build/task130/runs/`、絵は `.build/task130/peek/`（どちらも git の外）。1つの解は 1〜8 分（3 スレッド）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task130/hands.py                                        # 手・鏡・糸の戻り
$P Scripts/task130/tubes.py ladder 5 4 3.5 3 2.5 2 1.75 --turn free   # 管
$P Scripts/task130/silks.py laid
$P Scripts/task130/silks.py ladder least --turn free --to 1.5 --step 0.5    # ねじらない敷き方。own（ねじる）も同じ
$P Scripts/task130/silks.py back loose --frm silks_least_free_lam2          # 広げて戻す（採った解）
$P Scripts/task130/silks.py back tight --frm silks_least_free_lam2          # 詰めて戻す
$P Scripts/task130/silks.py dans silks_least_free_lam2 --repeats 2          # 2段を区間にして揺らす
$P Scripts/task130/silks.py rung least 3 2.6 --turn free --frm silks_least_free_lam3      # 比べ: 指示書の λ 2.6 D。back loose・tight も同じ
$P Scripts/task130/wound.py silks_loose_least_lam2
$P Scripts/task130/shapes.py kongo silks_loose_least_lam2 silks_loose_least_lam2.6        # 八つ・十二・十六の表
$P Scripts/task130/shapes.py apart silks_loose_least_lam2 silks_least_free_lam2 silks_tight_least_lam2
$P Scripts/task130/read_photos.py photos; $P Scripts/task130/read_photos.py solves; $P Scripts/task130/read_photos.py drawn silks_loose_least_lam2
$P Scripts/task130/out.py && $P Scripts/task130/out.py check
```

- **採る解は `out.py` の `TAKEN`**: λ 2.0 D で、梯子を順に詰めた解・広げて戻した解・詰めて戻した解の3つのうち、いちばん短いもの。
- **λ は指示書の 2.6 D ではなく 2.0 D**（作者 2026-12-26）。運ぶ糸1本あたりの長さを八つ金剛（0.334 D）・十六金剛（0.325 D）とそろえた。2.6 D では十二だけ 0.433 D になる。
- `silks.py table` の見出しの「÷（80 L）」は Task 113 の文のままで、値は 120 本で割ってある。
- 写真（`.build/task130/photo/`）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。
- `shoot.sh` は iPad に向ける（iPhone は写る長さが色の周期に足りない）。
