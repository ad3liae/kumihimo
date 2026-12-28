# Task 136: 丸唐組を、丸く押さえて解き、アプリに載せる

指示書と結果は `docs/tasks/136-marukara-round-press.md`。手・管と絹糸の解き方・写真の読みは Task 135 のもの（`Scripts/task135/`、`TASK135=maru`）をそのまま使い、
**紐の軸を中心にした、直径 H の摩擦の無い丸い筒**を1つだけ足す。ほかの力（曲げ・支え・真ん中の芯）は足さない。135 までのファイルは変えていない。

- **解は `.build/task136/runs/`**（git の外）。名前は `silks_<始め方>_H<筒>_lam<1段>`。`maru/<名>`・`full/<名>` と書くと、Task 135 の平たい形・三つ葉の形の解を読む。
- **ファイル名に 136 が付いている訳**: 並べて走らせる子のプログラムでは、古い Task の `maru.py`・`measure.py`・`shapes.py` が先に見つかるため。

| ファイル | すること |
| --- | --- |
| `base136.py` | Task 135 の道具を丸唐組で読み、解の置き場をここに向ける。ほかのどれよりも先に読む |
| `tube136.py` | **筒の中で解く**。`press`（解を筒に入れて縮める）・`ring`（広い丸い輪から）・`laid`（管の解に絹糸を敷く）・`back`（広げて／詰めて戻す）・`freed`（筒を外して解き直す）・`check`（勾配の確かめ）・`spent`（解きに使った時間） |
| `measure136.py` | 筒の外へ出た量・長さ・幅 ÷ 厚さ・1段 ÷ 幅・真ん中の空き。`columns` は外の目8列の沈み、`same` は2つの解のずれ（90° 回し・鏡・天地をためして、いちばん近い重ね方）、`photos` は写真と同じ読み方 |
| `front136.py` | 外の目8列の真ん中の向き・幅・沈み。`photos` は、その向きから見た色の並びが写真とどれだけ重なるか（カードの正面はこれで決めた） |
| `look136.py` | 絵。`cuts` は切り口、`round` は8方から、`beside` は写真と並べる、`app` はアプリの3Dとカードを写真と並べる、`pair` は丸唐と平唐を同じ配色・同じ縮尺で上下に並べ、切り口を添える |
| `photo_hand.py` | 写真の紐の左右が手順と逆か（指示書 0.2）。`kara` はレシピ本 p.5 の唐八つ組、`hira`・`maru` は p.21 |
| `out136.py` | 採った解を Task 097 の形式で `export/` に書く（git に入れる）。`check` は 135 の検査と、筒の外へ出ていないこと |
| `shoot136.sh` | 比較画面でアプリの3Dとカードを撮る（`.build/task136/shots/`）。`look136.py app`・`pair` が読む |

## 作り直すとき

Task 135 の丸唐組の解（`Scripts/task135/README.md` の終わり）がいる。`.build/task075/venv/bin/python` で、上から順に。1つの解は 1〜7 分。並べるときは `VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1` を付ける。

```sh
P=.build/task075/venv/bin/python; T=Scripts/task136/tube136.py
$P $T check                                                                         # 力の勾配と、届かない筒が何もしないこと
# 3つの始め方から、λ 1.8 D で H 5.4 D まで縮める
$P $T press maru/silks_tight_least_lam1.8 1.8 6.2 5.9 5.7 5.5 5.4 --into lookf       # 平たい形
$P $T press full/silks_tight_least_lam1.8 1.8 5.9 5.7 5.5 5.4 --into lookt           # 三つ葉の形
$P $T ring 3 9 8 7 6.5 6 5.7 5.5 --into ring                                         # 広い丸い輪（管）を λ 3 D で縮め、
$P $T laid tubes_d1_zero_lam3_ring_H6 --into ring                                    # 絹糸に替えて、
$P $T press silks_ring_H6_lam3 3 5.4 5.1 4.8 --into ring                             # 細い筒で支えながら λ を詰めていく
$P $T press silks_ring_H4.8_lam3 2.4 4.9 --into ring; $P $T press silks_ring_H4.9_lam2.4 2 5.2 --into ring
$P $T press silks_ring_H5.2_lam2 1.8 5.4 --into ring
# 広げて戻す・詰めて戻す、そして λ を写真に合わせ直す
$P $T back loose silks_lookf_H5.4_lam1.8; $P $T back loose silks_lookt_H5.4_lam1.8; $P $T back tight silks_ring_H5.4_lam1.8
$P $T press silks_loose_lookf_H5.4_lam1.8 1.775 5.4 --into flat
$P $T press silks_loose_lookt_H5.4_lam1.8 1.775 5.4 --into lobe
$P $T press silks_tight_ring_H5.4_lam1.8 1.775 5.4 --into round
$P $T back loose silks_round_H5.4_lam1.775                                           # もう一度広げて戻す
$P $T shake silks_loose_round_H5.4_lam1.775 --noise 0.05 --times 1                   # 揺らして解き直す
$P $T freed silks_flat_H5.4_lam1.775                                                 # 筒を外す（どの形に戻るか）
$P Scripts/task136/measure136.py of <名> ...; $P Scripts/task136/measure136.py columns <名>; $P Scripts/task136/measure136.py same <名> <名>
```

**採った解**: `silks_shaken1_loose_round_H5.4_lam1.775`（`out136.py` の `TAKEN`）。続きは、

```sh
$P Scripts/task136/out136.py; $P Scripts/task136/out136.py check               # 書き出しと検査
sh Scripts/task098/copy_sections.sh; sh Scripts/task107/draw_pictures.sh       # アプリの資源とカードの絵
sh Scripts/task136/shoot136.sh <Kumihimo.app> <iPad の UDID>; $P Scripts/task136/look136.py app; $P Scripts/task136/look136.py pair
```

写真（`.build/task135/photo/` ほか）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。
