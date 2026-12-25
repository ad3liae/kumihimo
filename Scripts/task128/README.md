# Task 128: 綾杉組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/128-ayasugi-from-silks.md`。段階1（研究）の Python と、段階2の色選び・アプリの絵。

**解き方は Task 123〜127 のまま**（12本とも絹糸10本、張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側、ねじは 0）。
**解きの道具は Task 123・125 のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` と 12 本を渡す）。123〜127 のファイルは変えていない。

この組みで違うのは区間の取り方:

- **区間は教科書の図1・2 の2手**（1段6手の3分の1）。図3・4 と 5・6 は 1・2 と同じ手なので、2手で繰り返しになる。**コードの λ と「dan」は2手分で、本の1段は 3 λ。** 糸が元の場所に戻るのは6区間（2段）。
- `silks.py dan <名>` は、本の1段（3区間）を区間にして、揺らしてから解き直す。`--repeats 1` は、2手の区間のまま揺らして解き直す（揺らしたことだけの効き目）。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.76–77 の6手を符号にする。置き換え、2手が繰り返しか、糸と色の戻り、鏡、丸四つ組との並べ。初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手と 12 本で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 12 本を組みひもの語として読み、ほかの上下・鏡と比べる |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task125/` と同じ。`dan` はここだけ |
| `peek.py` | 解を 1 つ描く（1面の側・右前の角・4面の側・左前の角）。配色は組みはじめの図、矢絣、6色 |
| `shapes.py` | 幅 ÷ 厚さ・断面の角ばりを、丸四つ組とほかの組みの書き出しと同じ物差しで。`cuts` は切り口の絵、`apart` は2つの解の束の芯がどれだけ離れているか |
| `read_photos.py` | 教科書の写真3枚と、解を同じ配色で描いた絵を、同じ読み方で読む。1段 ÷ 幅、色の列、6色の順と「く」の向き、並べた絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。`out.py check` は検査を分けて同時に走らせる |
| `choose_colouring.py` | 段階2。教科書 p.76 の組みはじめの図の糸の色を測り、30 色から選ぶ |
| `shoot.sh` | 段階2。写真に近い色と見本配色で、アプリの 3D とカードを撮る。正面は右前の角（追補1）で、p.77 左と並べる1枚だけ4面の側へ回す |

## 作り直す順

`P=.build/task075/venv/bin/python` として、リポジトリの根から。どれも git の外（`.build/task128/`）に書く。長い解きには `caffeinate -s` を付ける（Mac が寝ると、解きも止まる）。

| コマンド | すること | 時間（8 コア） |
| --- | --- | --- |
| 頁を画像にする（`docs/sources.md` の「頁を画像にするとき」）: 教科書 p.76・p.77 を 600 dpi で `.build/task128/photo/t-076.jpg`・`t-077.jpg` | 写真（git に入れない） | — |
| `$P Scripts/task128/hands.py` | 手順の表と照らし合わせ | 数秒 |
| `$P Scripts/task128/tubes.py ladder 5 3.5 2.5 2 [--turn free|zero]` | 管の梯子 | 各 3 分 |
| `$P Scripts/task128/silks.py laid`、`silks.py ladder least --to 1.5 --step 0.5`、`silks.py ladder own …`、`silks.py rung least 2 1.65`（`own` も） | **絹糸の梯子**（採った 1.65 D を含む） | 25 分 |
| `silks.py rung least 1.65 1.65 --turn free --frm silks_least_zero_lam1.65 --tag free_least`、`back loose --frm …`、`back tight --frm …`、`respace --frm … --step 0.35`、`dan …`、`dan … --repeats 1` | ねじの角を自由に、広げて戻す、詰めて戻す、節点を置き直す、1段を区間に、揺らすだけ | 並べて 40 分（1段を区間にした解が 36 分） |
| `silks.py table`、`tubes.py table`、`wound.py <名> …`、`shapes.py`、`shapes.py cuts <名>`、`shapes.py apart <名> <名> …` | 表、どの組みか、平たさと角ばり、切り口、芯の離れ | 各数秒〜1 分 |
| `read_photos.py photos`、`solves [<名> …]`、`lines <名>`、`order <名>`、`beside <名>` | 写真と解の比べ | 各 1 分まで |
| `$P Scripts/task128/out.py`、`out.py check` | 書き出しと検査 | 1 分 |
| `sh Scripts/task098/copy_sections.sh`、`sh Scripts/task107/draw_pictures.sh` | アプリの資源 | 1 分 |
| `$P Scripts/task128/choose_colouring.py` | 見本配色 | 数秒 |
| 比較画面入りの Release を作り（`Scripts/task104/README.md`）、`sh Scripts/task128/shoot.sh <Kumihimo.app> <UDID>`、`read_photos.py app` | 写真とアプリの 3D・カードを並べた絵 | 1 分 |

段階2 の重さ・画素の比べは Task 104・113 の道具のまま（`weigh.sh <Kumihimo.app> <UDID> hira hirakara ayasugi`、`every_braid.sh` と `differ.py`）。

**採った解は `silks_least_zero_lam1.65`**（ねじらない敷き方、ねじ 0、λ 1.65 D = 1段 4.95 D）。広げて戻した解・詰めて戻した解・1段を区間にした解は 1.1〜1.3% 短いが、形は見て分かるほど変わらないので採っていない（結果の 2 節）。
