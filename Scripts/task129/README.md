# Task 129: 十六金剛組 S・Z を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/129-jyuroku-kongo-from-silks.md`。段階1（研究）の Python と、段階2の色選び・アプリの絵。

**解き方は Task 123〜128 のまま**（16本とも絹糸10本、張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側）。**ねじの角は自由**（八つ金剛組と同じ。`--turn free`）。
**解きの道具は Task 123・125・126 のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` と 16 本を渡す）。123〜128 のファイルは変えていない。

この組みで違うところ:

- **区間は本の1段**（4手、8本）。2段でどの糸も1度ずつ運ばれ、4段で全部の糸が元の場所に戻る。段のあとスリットが1つずれるので、区間にはじめからねじがある。
- **S だけを解き、Z は鏡で作る**（`wound.py` が、S の手を鏡に映したものと p.44 の手が同じ組みひもだと確かめる）。鏡はスリット n を 3 − n に写す。
- 番号とプリセットの鍵は、Task 098 で外す前と同じ（場所 1〜16 ＝ スリット 1・2・5・6・…・29・30、`juroku-kongo-s-16`・`juroku-kongo-z-16`）。ねじり組の鍵は `jyuroku-` で、綴りが違う。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.45・p.44 の4手とレシピ本 p.62・63 の手を符号にする。「1段目終了」の図、鏡、糸と色の戻り。初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手と 16 本で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 16 本を組みひもの語として読み、S・Z・上下を逆に読んだもの・鏡と比べる |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task125/` と同じ。`dans` は何段かを区間にして揺らしてから解き直す |
| `peek.py` | 解を 1 つ描く。配色はレシピ本の写真、教科書の頭の写真、16 色 |
| `shapes.py` | 切り口の丸さ・芯の空き・八つ金剛組 S の何倍の太さか。`cuts` は切り口の絵、`apart` は2つの解の束の芯がどれだけ離れているか |
| `read_photos.py` | 2冊の写真4枚と、解を同じ配色で描いた絵を、同じ読み方で読む。色の周期 ÷ 幅、帯の傾き（測り方6）、色の順、並べた絵 |
| `out.py` | S を Task 097 の形式で `export/` に書き、鏡で Z を書く（git に入れる）。`out.py check` は検査を分けて同時に走らせる |
| `choose_colouring.py` | 段階2。教科書 p.45・p.44 の組みはじめの図の糸の色を測り、30 色から選ぶ |
| `shoot.sh` | 段階2。写真に近い色と見本配色で、アプリの 3D とカードを撮る |

## 作り直すとき

`.build/task075/venv/bin/python` で、上から順に。解は `.build/task129/runs/`、絵は `.build/task129/peek/`（どちらも git の外）。1つの解は 1〜7 分（3 スレッド）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task129/hands.py                                        # 手・鏡・糸の戻り
$P Scripts/task129/tubes.py ladder 5 4 3.5 3 2.5 2 1.75 1.5 --turn free   # 管
$P Scripts/task129/silks.py laid
$P Scripts/task129/silks.py ladder least --turn free --to 2 --step 0.5      # ねじらない敷き方。own（ねじる）も同じ
$P Scripts/task129/silks.py rung least 3 2.6 --turn free --frm silks_least_free_lam3      # 写真に合う λ
$P Scripts/task129/silks.py back loose --frm silks_least_free_lam2.6        # 広げて戻す
$P Scripts/task129/silks.py back tight --frm silks_least_free_lam2.6        # 詰めて戻す（採った解）
$P Scripts/task129/silks.py dans silks_least_free_lam2.6 --repeats 2        # 2段を区間にして揺らす
$P Scripts/task129/wound.py silks_tight_least_lam2.6
$P Scripts/task129/shapes.py apart silks_tight_least_lam2.6 silks_least_free_lam2.6 silks_loose_least_lam2.6
$P Scripts/task129/read_photos.py photos; $P Scripts/task129/read_photos.py solves; $P Scripts/task129/read_photos.py drawn silks_tight_least_lam2.6
$P Scripts/task129/out.py && $P Scripts/task129/out.py check
```

- **採る解は `out.py` の `TAKEN`**: 写真に合う λ（2.6 D）で、梯子を順に詰めた解・広げて戻した解・詰めて戻した解の3つのうち、いちばん短いもの。
- 梯子は 5 → 4.5 → … → 2 D。`--to 2 --step 0.5` で 5 から順に作り、済んだ段は飛ばす。
- 写真（`.build/task129/photo/`）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。
- `shoot.sh` は iPad に向ける（iPhone は写る長さが色の周期に足りない）。
