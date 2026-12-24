# Task 127: 十二平唐組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/127-juni-hirakara-from-silks.md`。段階1（研究）の Python と、段階2の色選び。

**解き方は Task 123〜125 のまま**（12本とも絹糸10本、張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側、区間は 1 段、ねじは 0）。
**解きの道具は Task 123・125 のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` と 12 本を渡す）。123〜126 のファイルは変えていない。

新しいのは2つ:

- **交差する手**: 【1】【2】は1手で2本を運び、2本が交差する。`hands.py` は下になる糸を先、上になる糸を後の2つの動きにする（1は左手、2は右手の糸が上。教科書の図から読んだ）。
- **手の順を入れかえた組み**: 【4】を【3】より先に運ぶもの（本は「断面が台形になる」と書く）。環境変数 `HIRAKARA_ORDER=swap` で、どの道具もそちらを扱う。解・記録は `.build/task127/swap/` に分かれる。

この組みでは、束の「ねじる・ねじらない」2つの敷き方が同じ形になる（束が輪を回るあいだに自分では回らない）。解いたのは `least`（ねじらない）だけ。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.72–73 の4手を符号にする。置き換え、上を通る糸、色の戻り、縁取り模様、【3】【4】の入れかえ。初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手と 12 本で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 12 本を組みひもの語として読み、ほかの順・ほかの上下・鏡と比べる。ねじを自由にした解は、ねじりを戻してから読む |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task125/` と同じ |
| `peek.py` | 解を 1 つ描く（広い面・縁・裏）。配色は組みはじめの図と縁取り模様 |
| `shapes.py` | 幅 ÷ 厚さ・断面の角ばり・表の側と裏の側の幅の比を、ほかの組みの書き出しと同じ物差しで。`cuts` は切り口の絵 |
| `read_photos.py` | 教科書 p.72 の頭の写真と、解を同じ配色で描いた絵を、同じ読み方で読む。1段 ÷ 幅、色の並び、「く」の形、表と裏の色、並べた絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。`out.py check` は検査を 6 つに分けて同時に走らせる |
| `choose_colouring.py` | 段階2。教科書 p.72 の組みはじめの図の糸の色を測り、30 色から選ぶ |

## 作り直す順

`P=.build/task075/venv/bin/python` として、リポジトリの根から。どれも git の外（`.build/task127/`）に書く。

| コマンド | すること | 時間（8 コア） |
| --- | --- | --- |
| 頁を画像にする（`docs/sources.md` の「頁を画像にするとき」）: 教科書 p.72・p.73 を 600 dpi で `.build/task127/photo/t-072.jpg`・`t-073.jpg` | 写真（git に入れない） | — |
| `$P Scripts/task127/hands.py`、`wound.py` | 手順の表と照らし合わせ、順・上下・鏡の比べ | 数秒 |
| `$P Scripts/task127/tubes.py ladder 5 4 3.5 3 2.5 2.25 2 [--turn free|zero]`（`HIRAKARA_ORDER=swap` でも） | 管の梯子 | 各 3 分 |
| `$P Scripts/task127/silks.py laid`、`silks.py ladder least --to 1.5 --step 0.5` | **絹糸の梯子**（採った 2 D を含む） | 15 分 |
| `HIRAKARA_ORDER=swap $P Scripts/task127/silks.py ladder least --to 2 --step 0.5` | 【4】を先にした組みの梯子 | 8 分 |
| `silks.py rung least 2 2 --turn free --frm silks_least_zero_lam2 --tag free_least`、`back loose --frm …`、`back tight --frm …`、`respace --frm … --step 0.35`、`double …` | ねじの角を自由に、広げて戻す、詰めて戻す、節点を置き直す、2 段を区間に | 並べて 4 分 |
| `silks.py table`、`tubes.py table`、`wound.py <名> …`、`shapes.py`、`shapes.py cuts <名> swap:<名>` | 表、どの組みか、平たさと角ばり、切り口 | 各数秒〜1 分 |
| `read_photos.py photos`、`solves <名> …`、`colours <名>`、`faces <名>`、`vee <名>`、`beside <名>` | 写真と解の比べ | 各 1 分まで |
| `$P Scripts/task127/out.py`、`out.py check` | 書き出しと検査 | 1 分 |
| `sh Scripts/task098/copy_sections.sh`、`sh Scripts/task107/draw_pictures.sh` | アプリの資源 | 1 分 |
| `$P Scripts/task127/choose_colouring.py` | 見本配色 | 数秒 |
| 比較画面入りの Release で撮り（`Scripts/task104/README.md`、`--yatsu-kongo-recipe=hirakara`、裏は `--yatsu-kongo-roll=180`、`.build/task127/shots/`）、`read_photos.py app` | 写真とアプリの 3D（裏・表）・カードを並べた絵 | 1 分 |

段階2 の重さ・画素の比べは Task 113 の道具のまま（`weigh.sh <UDID> 3 hira genji hirakara`、`every_braid.sh` と `differ.py`）。

**採った解は `silks_least_zero_lam2`**（ねじらない敷き方、ねじ 0、λ 2 D）。
