# Task 125: 唐八つ組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/125-kara-yatsu-from-silks.md`。段階1（研究）の Python と、段階2の色選び。

**決まりは Task 123・124 のまま**（絹糸 10 本、曲げ無し、張力は全部 1、重なり無しで長さの和が最小、台の上で上を通る糸は内側、束はねじる・ねじらないの短い方、区間は 1 段）。
**解きの道具は Task 123 のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` を渡す）。123・124 のファイルは変えていない。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.60–61 の7手を符号にする。置き換え、上を通る糸、色の戻り、レシピ本 p.50 の4手との比べ、【4】を【3】より先にした順。初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 8 本を組みひもの語として読み、ビュラウ行列の特性多項式で比べる（この組みは「2 本がたがいに何回巻くか」では手の順も上下もほとんど見分けられない） |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task124/` と同じ |
| `peek.py` | 解を 1 つ描く（広い面・縁・裏）。配色 |
| `shapes.py` | 幅 ÷ 厚さ、断面の角ばり（箱を埋める割合、4倍の波）を、八つ瀬組・江戸八つ組の同じ λ とほかの組みの書き出しと同じ物差しで。`of 名`、`waves 名`、`cuts λ` |
| `flat.py` | 教科書 p.61 の輪の写真から厚さを読む: 傾けて厚さを変えた解の絵を、写真の5か所に重ねる |
| `read_photos.py` | 2 冊の写真と、解を写真と同じ配色で描いた絵を、同じ読み方で読む。色の並び、「く」の形、並べた絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。097 の検査（`task123/out.py` を使う）と、`wound.py` の照合 |
| `choose_colouring.py` | 段階2。教科書 p.60 の組みはじめの図の糸の色を測り、30 色から選ぶ |

**`KARA_ORDER=swap`** を付けると、どれも【4】を【3】より先にした組みを扱い、解と絵は `.build/task125/swap/` に分かれる。

## 作り直す順

`P=.build/task075/venv/bin/python` として、リポジトリの根から。解きは `.build/task125/runs/`、記録は `.build/task125/logs/`、絵は `.build/task125/peek/`（どれも git の外）。

| コマンド | すること | 時間（M1） |
| --- | --- | --- |
| 頁を画像にする（`docs/sources.md` の「頁を画像にするとき」）: 教科書 p.60・p.61 を 600 dpi で `.build/task125/photo/t-000.jpg`・`t-001.jpg`、レシピ本 p.50 と p.5 も同じ所へ | 写真（git に入れない） | — |
| `$P Scripts/task125/hands.py`、`wound.py` | 手順の表と照らし合わせ、手の順・上下・鏡の比べ | 数秒 |
| `$P Scripts/task125/tubes.py ladder …` | 管の梯子 | 合わせて 10 分 |
| `$P Scripts/task125/silks.py ladder least`、`ladder own`、`KARA_ORDER=swap … ladder least` | 絹糸の梯子 5 → 2.25 D | 並べて 40 分 |
| `$P Scripts/task125/silks.py rung least 2.5 2.35`、`rung own 2.5 2.35`（`KARA_ORDER=swap` でも） | 写真に合う λ | 各 2 分 |
| `$P Scripts/task125/silks.py rung least 2.35 2.35 --turn free --frm silks_least_zero_lam2.35 --tag least_free`、`back loose …`、`back tight …`、`double silks_least_zero_lam2.35` | ねじの角を自由に、広げて戻す、詰めて戻す、2 段を区間に | 各 2〜6 分 |
| `$P Scripts/task125/silks.py respace --frm <名> --step 0.45` | 比べる解の節点の間隔をそろえる | 各 1〜2 分 |
| `$P Scripts/task125/silks.py table`、`tubes.py table`、`wound.py <名> …` | 絹糸の表、管の表、解がどの組みか | 1 分 |
| `$P Scripts/task125/read_photos.py photos`、`solves <名> …`、`vee <名> …`、`beside <名>` | 写真の読みと解の読み、「く」の形、並べた絵 | 各 1 分まで |
| `$P Scripts/task125/read_photos.py colours silks_least_zero_lam2.35` | 色の並びと、房の端・表裏（6 つ並べて走る） | 3.5 分 |
| `$P Scripts/task125/shapes.py`、`of …`、`waves …`、`cuts 3`、`flat.py silks_least_zero_lam2.35` | 平たさの表と写真 | 各 1 分 |
| `$P Scripts/task125/out.py`、`out.py check` | 書き出しと検査 | 数秒 |
| `sh Scripts/task098/copy_sections.sh`、`sh Scripts/task107/draw_pictures.sh` | アプリの資源 | 1 分 |
| `$P Scripts/task125/choose_colouring.py` | 見本配色 | 数秒 |
| 比較画面入りの Release で撮り（`task124/README.md` と同じ引数、`--yatsu-kongo-recipe=kara`、`.build/task125/shots/`）、`$P Scripts/task125/read_photos.py app` | 写真とアプリのカード・3D を並べた絵 | 1 分 |

段階2 の重さ・画素の比べは Task 113 の道具のまま（`weigh.sh <UDID> 3 s kara`、`every_braid.sh` と `differ.py`）。

**採った解は `silks_least_zero_lam2.35`**（ねじらない敷き方、ねじ 0、λ 2.35 D）。
