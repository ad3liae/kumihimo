# Task 135: 丸唐組と平唐組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/135-maru-hira-kara-from-silks.md`。段階1（研究）の Python と、段階2の色選び・アプリの絵。

**組みは環境変数で選ぶ**: `TASK135=maru`（丸唐組、レシピ本 p.66）か `TASK135=hira`（平唐組、p.67）。解と絵は `.build/task135/<maru|hira>/` に分かれる。

**道具は Task 123・125・129・133 のものを、この2つの組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` を渡す）。解き方も同じ: 16本とも絹糸10本、
張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側。123〜134 のファイルは変えていない。

- **`TASK135_START=full`** を付けると、細く敷いて太らせるのではなく、**はじめから太さどおりに広く敷いて**引き寄せる（Task 131 の内記組と同じ）。解は `<組み>-full/` に分かれる。
  **丸唐組は、始め方で違う形に落ち着く**（中の空きのつぶれ方が2とおりある）ので、両方を解いた。絹糸は管の 3.5 D から敷く（それより長い段では2つの始め方の差が小さい）。
- **糸の番号は手の図の並び**（1面の左から 1〜4、時計回りに 16 まで）。アプリの場所へは `out.py` の `APP` で移す。

| ファイル | すること |
| --- | --- |
| `hands.py` | レシピ本 p.66・p.67 の手を符号にする。鏡・外側の読み・【4】を先にしたものも |
| `base.py` | Task 123 の `one`・`two` をこの組みの手で読む。ほかのどれよりも先に読む |
| `wound.py` | **どの組みひもか**: 語を、もう片方の組み・鏡・ほかの読みと比べる。解の名を渡すと、絹糸の組ごとに読む |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。言葉は `task129/` と同じ |
| `unturned.py` | ねじを自由にした解のねじをほどいてから、0 でもう一度解く（Task 133 の写し） |
| `peek.py` | 解を1つ描く。配色は p.21 の a・b と、輪ごと・糸ごと |
| `shapes.py` | 断面の幅÷厚さと箱を埋める割合を、唐八つ組・十二平唐組・丸源氏組・平源氏組の書き出しと並べる。`cuts` は切り口の絵、`apart` は2つの解の束の芯のずれ |
| `read_photos.py` | p.21 の写真4本と、解を同じ配色で描いた絵を、同じ読み方で読む。1段÷幅、色の並び。`beside`・`app` は並べた絵 |
| `columns.py` | 丸唐組の a の写真で、色の列の境が紐の幅のどこに来るか。同じ幅の列が 8 本並ぶ丸い紐と、2つの解とくらべる |
| `out.py` | 解を Task 097 の形式で `export/` に書く（git に入れる）。`out.py check` は検査と、どの組みか |
| `choose_colouring.py` | 段階2。p.21 の写真の糸の色を測り、30 色から選ぶ |
| `shoot.sh` | 段階2。アプリの 3D とカードを撮る（iPad に向ける） |

## 作り直すとき

`.build/task075/venv/bin/python` で、上から順に。1つの解は 0.5〜7 分。並べて走らせるときは `VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1` を付ける（付けないと、1本が全部のコアを取り合う）。

```sh
P=.build/task075/venv/bin/python; export TASK135=hira                          # 平唐組
$P Scripts/task135/hands.py; $P Scripts/task135/wound.py                       # 手と、どの組みひもか（解く前の形で）
$P Scripts/task135/tubes.py ladder 5 4.5 4 3.5 3 2.5 2 --turn zero             # 管。--turn free も
$P Scripts/task135/silks.py laid
$P Scripts/task135/silks.py ladder least --turn zero --to 1.5 --step 0.5       # ねじらない敷き方。own（ねじる）も同じ
$P Scripts/task135/read_photos.py photos; $P Scripts/task135/read_photos.py solves     # 写真と解の 1段 ÷ 幅。λ はここで決まる
$P Scripts/task135/silks.py rung least 2 1.95 --turn zero --frm silks_least_zero_lam2   # own も同じ
$P Scripts/task135/silks.py back loose --frm silks_least_zero_lam1.95          # 広げて戻す
$P Scripts/task135/silks.py back tight --frm silks_least_zero_lam1.95          # 詰めて戻す
$P Scripts/task135/silks.py rung least 1.95 1.95 --turn free --frm silks_least_zero_lam1.95 --tag least_free   # ねじ自由
```

**採った解**: 平唐組は `silks_loose_least_lam1.95`（`out.py` の `TAKEN`）。続きは、

```sh
$P Scripts/task135/out.py; $P Scripts/task135/out.py check                     # 書き出しと検査
sh Scripts/task098/copy_sections.sh; sh Scripts/task107/draw_pictures.sh       # アプリの資源とカードの絵
sh Scripts/task135/shoot.sh <Kumihimo.app> <iPad の UDID>; $P Scripts/task135/read_photos.py app
```

**丸唐組は書き出していない**（形を選んでもらうところで止めた）。`TASK135=maru` で上と同じことを λ 1.8 D でし、さらに `TASK135_START=full` を付けてもう一度する（はしごは 3.5 D から）。

```sh
export TASK135=maru; F=$PWD/.build/task135/maru-full/runs                      # もう片方の始め方の解は、道ごと名で渡す
$P Scripts/task135/shapes.py cuts silks_tight_least_lam1.8 $F/silks_loose_least_lam1.8       # 2つの形の切り口
$P Scripts/task135/shapes.py apart silks_tight_least_lam1.8 $F/silks_loose_least_lam1.8      # 2つの形のずれ
$P Scripts/task135/read_photos.py beside silks_tight_least_lam1.8 $F/silks_loose_least_lam1.8@210   # 写真と並べる
$P Scripts/task135/columns.py silks_tight_least_lam1.8 $F/silks_loose_least_lam1.8
```

写真（`.build/task135/photo/`）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。
