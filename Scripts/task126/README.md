# Task 126: 江戸源氏組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/126-edo-genji-from-silks.md`。段階1（研究）の Python と、段階2の色選び。

**解き方は Task 123〜125 のまま**（曲げ無し、重なり無し、台の上で上を通る糸は内側、束はねじる・ねじらないの短い方、区間は 1 段、ねじは 0）。
**解きの道具は Task 123 のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` と `mixed.py` を渡す）。123〜125 のファイルは変えていない。

新しいのは2つ:

- **太さ**: 場所 1・2・7・8 の糸（1面と3面）は、ほかの8本の 4.5 倍の絹糸を持つ（レシピ本 p.59 の 135 本と 30 本）。長さの単位 **D は太い糸の束の太さ**。
- **張力**: 絹糸 1 本を引く力を、細い糸を 1 として太い糸 0.533（同じ頁の玉 240 g ÷ 135 本 と 100 g ÷ 30 本）。全部 1 の解も作り、比べた。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.74–75 の4手を符号にする。置き換え、上を通る糸、色の戻り、レシピ本 p.59 の手との比べ。初めの形 |
| `mixed.py` | 太さの違う管。Task 123 の管の、糸ごとの太さの版 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手・太さ・張力で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 12 本を組みひもの語として読み、ビュラウ行列の特性多項式で比べる |
| `where.py` | 太い糸と細い糸が、広い面のどこに居るか（中央か縁か） |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task124/` と同じ |
| `peek.py` | 解を 1 つ描く（広い面・縁・裏）。配色 |
| `shapes.py` | 幅 ÷ 厚さと断面の角ばりを、ほかの組みの書き出しと同じ物差しで |
| `flat.py` | 教科書 p.75 の輪の写真で、縁がまっすぐこちらを向いた所の厚さを読み、解と並べる |
| `read_photos.py` | 2 冊の写真と、解を写真と同じ配色で描いた絵を、同じ読み方で読む。色の並び、ハート、並べた絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。`out.py check` は検査を 6 つに分けて同時に走らせる |
| `choose_colouring.py` | 段階2。教科書 p.74 の組みはじめの図の糸の色を測り、30 色から選ぶ |

**どの解を扱うかは、環境変数で決める。** 解・記録は `.build/task126/<太さの組>-<張力>/` に分かれる。

| 変数 | 値 | |
| --- | --- | --- |
| `GENJI_SILKS` | `4:18`（既定、下調べ）、`6:27`（仕上げ、書き出したもの）、`4:12`（教科書の 1 : 3。写真の平たさと比べる） | 細い糸と太い糸の絹糸の本数 |
| `GENJI_PULL` | `1`（既定、全部同じ）、`book`（レシピ本の玉）、`100g`（教科書の玉。12 本とも 100 g） | 絹糸 1 本を引く力 |

## 作り直す順

`P=.build/task075/venv/bin/python` として、リポジトリの根から。どれも git の外（`.build/task126/`）に書く。

| コマンド | すること | 時間（8 コア） |
| --- | --- | --- |
| 頁を画像にする（`docs/sources.md` の「頁を画像にするとき」）: 教科書 p.74・p.75 を 600 dpi で `.build/task126/photo/t-074.jpg`・`t-075.jpg`、レシピ本 p.16・p.17（PDF 18・19）の元の画像を `n18-000.jpg`・`n19-000.jpg`、p.59（PDF 61）を `n61-000.jpg` | 写真（git に入れない） | — |
| `$P Scripts/task126/hands.py`、`mixed.py`、`wound.py` | 手順の表と照らし合わせ、太さの違う管の検算、上下・鏡の比べ | 数秒 |
| `$P Scripts/task126/tubes.py ladder 5,4.5,…` | 管の梯子（全部同じ太さの管は `even`） | 合わせて 10 分 |
| `$P Scripts/task126/silks.py laid`、`silks.py ladder least --to 2 --step 0.5`（`GENJI_PULL=1`・`book`、`GENJI_SILKS=4:12` で `1`・`100g`） | 下調べの梯子 | 1 本 15〜20 分 |
| `GENJI_PULL=book $P Scripts/task126/silks.py rung least 2 1.85` | 写真に合う λ | 3 分 |
| `GENJI_PULL=book $P Scripts/task126/silks.py rung least 1.85 1.85 --turn free --frm silks_least_zero_lam1.85 --tag least_free`、`back loose --frm …`、`back tight --frm …`、`respace --frm … --step 0.45`、`double …` | ねじの角を自由に、広げて戻す、詰めて戻す、節点の間隔、2 段を区間に | 各 1〜7 分 |
| `GENJI_SILKS=6:27 GENJI_PULL=book` で `tubes.py ladder 5 --turn zero`、`silks.py laid`、`ladder least`・`ladder own`（`--to 2 --step 0.5`）、`rung least 2 1.85`・`rung own 2 1.85` | **仕上げ** | 並べて 45 分 |
| `$P Scripts/task126/silks.py table`、`tubes.py table`、`wound.py <名> …`、`where.py <名>`、`shapes.py`、`shapes.py cuts <名>` | 表、どの組みか、太い糸の居る所、平たさ、切り口 | 各数秒〜1 分（6:27 の `wound.py` は 1 つ 2〜3 分） |
| `$P Scripts/task126/flat.py 4-18-1/silks_least_zero_lam2 …` | 教科書 p.75 の輪の厚さと、解の平たさ | 数秒 |
| `$P Scripts/task126/read_photos.py photos`、`solves <名> …`、`heart <名>`、`beside <名>` | 写真と解の 1段 ÷ 幅、ハートの形、並べた絵 | 各 1 分まで |
| `$P Scripts/task126/read_photos.py colours <名>` | 色の並び（6 つ並べて走る。ほかの解きと重ねないこと） | 1〜3 分 |
| `GENJI_SILKS=6:27 GENJI_PULL=book $P Scripts/task126/out.py`、`out.py check` | 書き出しと検査 | 3 分 |
| `sh Scripts/task098/copy_sections.sh`、`sh Scripts/task107/draw_pictures.sh` | アプリの資源 | 1 分 |
| `$P Scripts/task126/choose_colouring.py` | 見本配色 | 数秒 |
| 比較画面入りの Release で撮り（`Scripts/task104/README.md`、`--yatsu-kongo-recipe=genji`、`.build/task126/shots/`）、`$P Scripts/task126/read_photos.py app` | 写真とアプリのカード・3D を並べた絵 | 1 分 |

段階2 の重さ・画素の比べは Task 113 の道具のまま（`weigh.sh <UDID> 3 hira genji`、`every_braid.sh` と `differ.py`）。

**採った解は `6-27-book/silks_least_zero_lam1.85`**（ねじらない敷き方、ねじ 0、λ 1.85 D）。
書き出しの見出しの `front` は広い面の真正面（1.5708）。無いとアプリは外形のいちばん薄い向き（4° ずれる）を正面にし、縁とハートの間の細い隙間から地が覗く。
