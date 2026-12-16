# 組みの繰り返し区間の形式（kumihimo-section、版 1）

Task 097 が解いた組みを、アプリへ渡す形。1 組みに 2 つのファイルがあり、名前はアプリのレシピの id である。

| ファイル | 中身 |
| --- | --- |
| `export/<id>.json` | 見出し（UTF-8 の JSON）。色は持たない |
| `export/<id>.f32` | 点の座標。little-endian の float32 を x y z の順に詰めただけで、先頭に何も無い |

入っている id は `maru-yotsu-4`、`yatsu-kongo-s-8`、`yatsu-kongo-z-8`、`hira-genji-16`、`maru-genji-16`。
**同じ形式の `kaku-yatsu-8`（角八つ組）は `Scripts/task101/export/` にある。**アプリへはどちらも `Scripts/task098/copy_sections.sh` が写す。
**`jyuroku-kongo-nejiri-16`（十六金剛ねじり組。教科書の名前は Z-凹凸ねじり16本組）は `Scripts/task110/export/` にある**（Task 105 の w = 0.5 の解。Task 103 の w = 1 の解は `Scripts/task103/export/` に記録として残る）。欄を 1 つ足してある: `tension`＝糸ごとの張力 wᵢ（横の糸 0.5、ほかは 1）。`section.turn` は 0 ではない（1 区間 +19.1°）。
その鏡の `jyuroku-kongo-nejiri-s-16`（S）も同じ所にある（Task 104 の `mirror.py` が Z から書く）。アプリへは同じ写し手が写す。
読み方の見本は `read.py`（このファイルと `export/` だけで動く）。

## 座標

- 単位は **D**（絹糸 10 本の束の太さ。丸四つ組は 19 本の束の太さ）。角は全部ラジアン。
- **x は紐の軸で、天の向きが正**。左が地、右が天。区間 0 は x = 0 のあたりから始まる。
- y は上（天）から見て右（東）、z は上から見て奥（北、台の 1 がある側）。右手系。
- 回りは、**上（天）から見て反時計回りが正**。y 軸から z 軸へ回る向きである。

## 区間を並べる

区間 k は、区間 0 の点を軸のまわりに `k × section.turn` 回し、軸に沿って `k × section.length` 動かしたもの。

    a  = k * turn
    x' = x + k * length
    y' = cos(a) * y - sin(a) * z
    z' = sin(a) * y + cos(a) * z

- **毎回、区間 0 から k で計算すること。**前の区間に足していくと、長い紐で誤差が積もる。
- 区間 k の絹糸 f は、区間 k + 1 の絹糸 `silks.next[f]` へ続く。f の**最後の点は、その続きの最初の点と同じ場所**で、両方に入っている。
  1 本の線につなぐときは片方を捨てる。区間ごとに管を描くなら、そのままで隙間が出ない。
- 管の向き（接線）を点から作るときは、区間の端でも隣の区間の点を使うこと。端だけ片側の点で作ると、継ぎ目で断面が少し折れる。
- 絹糸の切り口は 1 つの平面に揃っていない。x = 0 で平らに切った端が要るなら、アプリの側で切る。

## 糸の番号と色

- **番号は、区間の始まりで糸が居る台の置き場所**（北が 1、上から見て時計回り）。アプリのレシピの番号と同じで、配色はこの番号で引く。
- 番号 n の糸は、次の区間では番号 `yarns[].next` の糸になる。**色は糸に付いていくので、区間 0 の番号で決める。**
  区間 k の番号 m の糸の色は、`next` を k 回たどって m に来る、区間 0 の番号の色である（`read.py` の `thread_of`）。
- 番号は台の場所の名前で、紐の中の向きではない。八つ金剛組は、紐の全体が台に対して ∓139° 回った姿で入っている。

## 見出しの欄

| 欄 | 中身 |
| --- | --- |
| `format`、`formatVersion` | `kumihimo-section`、1。違えば読まない |
| `id`、`name`、`sources` | レシピの id、組みの名前、出典（書名と頁） |
| `axes` | 上の座標の取り決めを文で |
| `pitch` | λ。1 サイクル（源氏組は 1 段）の長さ、D |
| `cyclesPerSection` | 区間に入っているサイクルの数（八つ金剛組は 2、ほかは 1） |
| `section.length`、`section.turn` | 区間の長さ（D）と、区間ごとのねじの角。丸四つ組と源氏組は 0（Task 099 で 0 に固定して解いた）。0 でも、読む側は上の式のまま置く |
| `section.yarnsHomeAfter`、`silksHomeAfter` | 何区間で番号が元に戻るか。糸と、絹糸 |
| `silkDiameter` | 絹糸の太さ d_f（D） |
| `yarns[]` | `number`、`silks`（絹糸の本数）、`diameter`（束の太さ、D）、`next` |
| `silks.yarn`、`silks.next` | 絹糸ごとの、糸の番号と、次の区間で続く絹糸。**絹糸は 0 から数える** |
| `silks.firstPoint`、`silks.pointCount` | 絹糸ごとの、最初の点（点で数えて何番目か）と点の数（最後の点を含む） |
| `points` | 点のファイルの名前・型・点の数・大きさ・sha256 |
| `outline` | 紐の外形（絹糸の太さ込み、D）。`radius` は軸から一番遠い所、`widest`・`narrowest` は一番広い・狭い向きの幅と、その向き |
| `checkColouring` | **確かめ用の配色 1 つ**。本の頁、色（0〜1 の RGB）、番号ごとの色の名前。アプリの配色ではない |
| `making` | 作り: 決まり、束の敷き方と Σℓ ÷（絹糸の本数 × 区間の長さ）、採らなかった敷き方の値、最大めり込み（D）、元の解の名前と sha256、鏡の元 |

元の解（`making.solve`）は git の外にある。`making.solve.task` がその Task の番号で、97 なら `.build/task097/runs/`（`README.md` の手順で作り直せる）、
99 なら `.build/task099/runs/`（`Scripts/task099/README.md`）。99 のものの「採らなかった敷き方の値」（`making.lengthOverAxisOtherLaying`）は、
Task 097 がねじを自由にして解いた値のままで、0 に固定して解き直したものではない。
形を変えるときは `formatVersion` を上げる。
