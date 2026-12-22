# Task 124: 八つ瀬組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/124-yatsuse-from-silks.md`。段階1（研究）の Python と、段階2の色選び。

**決まりは Task 123 のまま**（絹糸 10 本、曲げ無し、張力は全部 1、重なり無しで長さの和が最小、台の上で上を通る糸は内側、束はねじる・ねじらないの短い方、区間は 1 段）。
**解きの道具は Task 123 のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` を渡す）。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.66–67 の10手を符号にする。置き換え、上を通る糸、色の戻り、レシピ本 p.52 の4手・江戸八つ組との比べ。初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手で読む。ほかのどれよりも先に読む |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task123/one.py`・`two.py` と同じ。`silks.py double` は、解を 2 段に延ばし、揺すって、2 段を区間に解き直す |
| `peek.py` | 解を 1 つ描く（広い面・縁・裏）。`broad`: 広い面の向き |
| `shapes.py` | 平たさ（幅 ÷ 厚さ）を、江戸八つ組の同じ λ・ほかの組みの書き出しと同じ物差しで。`waves`（123 の `shape.py`）、`cuts`（切り口と絵を江戸八つ組と並べる） |
| `flat.py` | 教科書 p.67 の小さい写真 2 枚から、紐の広い面と縁の幅を読む |
| `read_photos.py` | 2 冊の写真 3 枚と、解を写真と同じ配色で描いた絵を、同じ読み方で読む。色の並び。並べた絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。097 の検査（`task123/out.py` を使う） |
| `choose_colouring.py` | 段階2。教科書 p.66 の組みはじめの図の糸の色を測り、30 色から選ぶ（`task123/choose_colouring.py` を使う） |

**Task 123 の側で変えたのは、呼び方だけ**: `one.py`・`two.py` の実行部を `main()` に、`two.py` の始めの形の名前と `out.py` の組みごとの文字・壊し方・並べる組みを、上に出した変数にした。
123 の書き出しは、作り直しても 1 バイトも変わらない。

## 作り直す順

`P=.build/task075/venv/bin/python` として、リポジトリの根から。解きは `.build/task124/runs/`、記録は `.build/task124/logs/`、絵は `.build/task124/peek/`（どれも git の外）。

| コマンド | すること | 時間（M1） |
| --- | --- | --- |
| 頁を画像にする（`docs/sources.md` の「頁を画像にするとき」）: 教科書 p.66・p.67 を 600 dpi で `.build/task124/photo/t-000.jpg`・`t-001.jpg`、レシピ本 p.52（PDF 54）を `r54-000.jpg`、p.5（PDF 7）を `r07-000.jpg` | 写真（git に入れない） | — |
| `$P Scripts/task124/hands.py` | 手順の表と照らし合わせ | 数秒 |
| `$P Scripts/task124/tubes.py ladder …`（`--dans 1\|2`、`--turn free\|zero`） | 管の梯子 5 D → 1 D | 合わせて 10 分 |
| `$P Scripts/task124/silks.py ladder least`、`ladder own` | 絹糸の梯子 5 → 1.25 D | 2 本並べて 30 分 |
| `$P Scripts/task124/flat.py` | 写真の平たさ | 数秒 |
| `$P Scripts/task124/read_photos.py photos`、`solves` | 写真の読みと、解の読み（λ を写真へ合わせる） | 10 秒、2 分 |
| `$P Scripts/task124/silks.py rung least 3 3 --turn free --frm silks_least_zero_lam3 --tag least_free` | ねじの角を自由に | 50 秒 |
| `$P Scripts/task124/silks.py back loose --by 1.25 --frm silks_least_zero_lam3`、`back tight --by 0.9 …` | 広げて戻す、詰めて戻す | 5 分、7 分 |
| `$P Scripts/task124/silks.py double silks_least_zero_lam3` | 2 段を区間に | 1.5 分 |
| `$P Scripts/task124/silks.py respace --frm <名> --step 0.45`（3 D の 5 つ） | 比べる解の節点の間隔をそろえる | 各 1 分 |
| `$P Scripts/task124/silks.py table`、`tubes.py table` | 絹糸の表、管の表 | 1 分 |
| `$P Scripts/task124/shapes.py`、`shapes.py cuts 3`、`shapes.py waves silks_least_zero_lam3 …` | 平たさの表、江戸八つ組と並べた切り口、断面の波とらせん | 各 15 秒 |
| `$P Scripts/task124/read_photos.py colours silks_least_zero_lam3`、`beside silks_least_zero_lam3` | 色の並び、写真と並べた絵 | 2 分、15 秒 |
| `$P Scripts/task124/out.py`、`out.py check` | 書き出しと検査 | 数秒 |
| 比較画面入りの Release を iPad (A16) に入れ（`Scripts/task104/README.md`）、`simctl launch … --ui-testing-yatsu-kongo-card\|solid --yatsu-kongo-recipe=yatsuse --yatsu-kongo-colouring=book --yatsu-kongo-zoom=0.65` を `simctl io … screenshot` で `.build/task124/shots/book-card.png`・`book-solid.png` に撮る | アプリの絵 | 1 分 |
| `$P Scripts/task124/read_photos.py app` | 写真とアプリのカード・3D を並べた絵 | 10 秒 |
| `$P Scripts/task124/choose_colouring.py` | 見本配色 | 数秒 |

段階2 の重さ・画素の比べは Task 113 の道具のまま（`Scripts/task113/weigh.sh <UDID> 3 s yatsuse`。生成りの糸が地と見分けられず「紐が出ていない」と出るので、録画を `.build/task113/weight/opened <録画> 0.7` で読み直す。`opened` は古ければ作り直す。`Scripts/task104/frames.sh <UDID> 2 s yatsuse`、`Scripts/task113/every_braid.sh` を前と後のビルドで2回と `differ.py`）。

**採った解は `silks_least_zero_lam3`**（ねじらない敷き方、ねじ 0、λ 3 D）。`out.py` は、同じ λ のねじる敷き方より短いことを確かめてから書く。
