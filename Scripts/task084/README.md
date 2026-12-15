# Task 084: 八つ金剛組で、「上を通る」を組みの内側と読み替えて小さく試す

指示書は `docs/tasks/084-yatsu-kongo-over-is-inside.md`。製品コード（Swift）とは関係しない研究用の Python。
Task 083 の一段目（`Scripts/task083/freeturn.py`: 回る枠 ψ、右端の回り φ も解く、λ = 16 D からの梯子）を
そのまま使い、**初めの形で、動く糸が止まった糸を「外」で越えるか「内」で越えるか**だけを切り替えにした。
**一段目（糸を管で解く）だけ**で、絹糸は使わない。Task 075〜083 のスクリプトは読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う。足りない包みは無い（`requirements.txt` の包みは 083 と同じ。`recipe_photo.py` は poppler の `pdfimages` も使う）。
写真は git の外（`docs/sources.md`）: 管の2色は `.build/task071/source/band600-037.png`（082・083 と同じ）。比べる写真は
`.build/sources/うつくしい組ひもと小物のレシピ.pdf` の PDF 10 頁（`recipe_photo.py` が `pdfimages -j` で `.build/task084/recipe/` へ出す。
poppler の `pdfimages` が要る）と、Task 031 の同じ頁の拡大 `.build/task031-photos/bookA-p8-9-zoom-b-a-S.png`。

## 読み込み

083 の `freeturn` を、その名前で、ファイルの場所を指して読む（`overin._load`。同じ名前が別のファイルで既に読まれていたら止まる）。
`freeturn` は 082・081 のモジュールを同じやり方で読むので、082 で 081 の `solve.py` を拾った取り違えは起きない。
このフォルダのモジュールは、どれとも重ならない名前にした（`overin`・`check_overin`・`table_overin`・`recipe_photo`）。
`recipe_photo` は Task 031 の `measure_photographs` を、ほかに同じ名前が無いことを確かめたうえで、そのフォルダをパスに足して読む。

083 の `stage_one` は、走るときに自分のモジュールの `plan_of` と `CACHE` を引く。`overin.use(reading)` が、
そのプロセスのあいだ、それを読みの初めの形と `.build/task084/cache/<reading>/` に向ける（083 のファイルは変えない）。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **切り替え `reading`**（`overin.read_plan`）: 角（誰が誰を、どこで、どの高さで越えるか）は 083 のまま。1手のあいだの軸からの距離だけを変える
  （078 の ease と、出入りの sin(π u) はそのまま）。
  - `outside`: 動く糸は r0 → R_in + D(1 + m)、ほかは r0 → R_in（082 の `kongo.plan`、078 の `plan` と同じ。ビットまで同じことを確かめる）
  - `inside`: 動く糸は r0 → R_m、ほかは r0 → R_s = max(R_in, R_m + D(1 + m))
  - m は余裕（梯子の出発 λ = 16 D では 0.25）。R_in は止まった糸どうしが重ならない最も小さい半径（078・082 のまま）。
    R_m は動く糸どうしが1手のあいだずっと重ならない最も小さい半径で、D(1 + m) / 2 以上（金剛は動く糸が1本なので D(1 + m) / 2）。
  - 八つ金剛（λ = 16 D、m = 0.25）: R0 1.307 D、outside は R_in 1.633・R_out 2.883 D、inside は動く糸 0.625 D・ほか 1.875 D。
- **交差の検査も読みに合わせる**: 上を通った糸が、outside では軸から遠い、inside では近い。
  - `overin.meeting_orders`（数える）: どの交差についても、二本が軸の向きから見て出会う所を**すべて** x の順に拾い、
    その上下の並びがその読みの初めの形と同じか。節点にちょうど乗る出会い（丸四つ組の初めの形にある）は1つと数える。
  - `overin.crossing_orders`（数える、金剛）: 082 の組ごとの順。
  - `overin.crossing_checks`（丸四つ組だけ数える）: 078 の交差ごとの読み（予定の場所に最も近い出会い1つ）。
    金剛では同じ二本が 0.4〜0.9 D 先で逆の順にまた出会い、解が出会いを半 D 動かすと隣を拾う。083 の解（ψ = 45°、4 D）が
    これで 60 / 64 と出るが、512 の出会いはすべて初めの形の順に並んでいる。表には出すが数えない。
- **輪っか**（`table_overin.loops`）: 糸が**折り返す**所。中心線の向きが、糸に沿って 2 D 以内で 90° を超えて変わる所の続き1つを1つと数える。
  全長（c = 4 サイクル）で糸ごとに数え、8本の平均を「本あたり」とする。083 の一つの輪っか（組みの外へ出て戻る）は、出る折れと戻る折れで2つになる。
  数の横に、糸ごとの最も鋭い折れ（2 D 以内）も出す。しきい値に依らず読みを分けるのはこちら:
  082・083 の解（λ = 4 D）で 118〜153°、inside で 69〜81°。
  初めに試した2つは使わない（表に並べて出す）:
  - 軸の向きから見た自己交差（1サイクル以内）: 082 で 4、083 で 3.6 だが、折れの無い inside の糸（10.5 D）でも 6.5。
    内側を弦のように通る糸どうしが、軸の向きから見て交わる。
  - 軸に対して 60° より急な所が D 以上続く所: 082 で 4、083 で 3、inside 10.5 D で 0 だが、inside 4 D で 4。
    サイクルが短いと、滑らかな斜めの区間そのものがそれだけ急になる。
- **丸四つ組は梯子で解く**（`overin.maru_ladder`、`--list` の `maru-ladder`）: 083 は λ = 3 D を初めの形から直接解いたが、
  inside ではそれが詰まった（めり込み管の 0.25 のまま Σ が 654 管へ伸び、900 秒で打ち切り）。金剛と同じく 16 D の初めの形
  （余裕 0.25）から、段ごとに x を縮めて下りる。比べるため outside も同じ梯子で解いた。
- **時間**: 1回の解き（梯子まるごと）は 15 分まで、同時に 3 本まで（`overin.TIME_LIMIT`、`--jobs` は 3 まで）。
- 帯の読み、「1サイクル ÷ 輪郭の幅」（λ ÷ 太さ D の管の横からの幅）は 083 の `table_free` のまま。

## コマンド

| コマンド | すること |
| --- | --- |
| `.build/task075/venv/bin/python Scripts/task084/check_overin.py` | 二つの読みの初めの形の検査（1 秒ほど。解かない） |
| `.build/task075/venv/bin/python Scripts/task084/overin.py list --jobs 3 --threads 2 --list inside:8S:45,inside:8S:0,inside:maru:0,outside:maru:0,inside:8S:90,inside:8S:135,inside:8S:157.5,outside:8S:45` | 初めに走らせたもの。初めの3本（金剛 45°・0°、丸四つ組を 3 D から直接）が 900 秒で打ち切られ、続く 90°・135° の 16 D の段が解けたところで止めた（outside の丸四つ組は 1 分で止めた。157.5° と outside の金剛は始まっていない） |
| `.build/task075/venv/bin/python Scripts/task084/overin.py list --jobs 2 --threads 2 --list inside:8S:45,inside:8S:0,inside:8S:157.5:16,inside:maru-ladder:0,outside:maru-ladder:0` | 2回目（金剛の 4 D の段を 4.75 D の解から続ける。157.5° は 16 D の段だけ。丸四つ組の梯子） |
| `.build/task075/venv/bin/python Scripts/task084/overin.py control --threads 1` | 対照: outside ψ = 45° の 16 D の段を初めから解き、083 の段と節点までビットで比べる。4 D の段は 083 の 16〜4.75 D の段を写して解き、083 の 4 D と比べる |
| `.build/task075/venv/bin/python Scripts/task084/overin.py psi --reading inside --jobs 3 --threads 2` | 一つの読みで ψ 5 通り（λ = 4 D まで） |
| `.build/task075/venv/bin/python Scripts/task084/table_overin.py [--no-band] [--no-pictures]` | ψ の表、表、対照（083 との比べ）、検査、`.build/task084/peek/` の絵（解かない。8 秒ほど） |
| `.build/task075/venv/bin/python Scripts/task084/recipe_photo.py` | 比べる写真（レシピ本 p.8 の 7 S と 8 Z の a）を測り方6で測る。同じ手順を Task 031 の拡大にも当てる（6 秒ほど） |

一つの解きの梯子が 15 分を超えると打ち切られ、その前の段は残る。同じコマンドをもう一度走らせると、残った段の続きから解く
（この task では 4 D の段がそうなった。時間は二つのプロセスの和で書く）。

**解き方を変えたら `.build/task084/cache/` を消すこと。**ファイル名は 083 と同じ決め方で、読みごとにフォルダを分けた。

## ファイル

- `overin.py` — 083 の読み込み、読みの切り替え（初めの形）、読みに合わせた交差の検査、解き（ジョブ）、コマンド。
- `check_overin.py` — 二つの読みの初めの形の検査。
- `table_overin.py` — 輪っかの数え方、表、対照、検査、絵。
- `recipe_photo.py` — 比べる写真の測り（測り方6、Task 031 の関数をそのまま）。

## 結果の要点（2026-12-14。詳しくは指示書の「結果」）

- **inside では輪っかが消えた**（λ = 4 D で 0、最も鋭い折れ 69〜81°。outside は 8、132〜153°）。8本とも同じ向きに回る（2サイクルで +0.544 回）。
- 帯: inside +67.5°、outside +2.0°。レシピ本 p.8 の 7 S は +53.5°（Task 031 の拡大で +54.5°）。**inside は写真と同じ向きで、14° 急**。
- Σℓ は inside のほうが短い（236.731 管、outside 303.588 管の 0.78 倍）。ψ はどれも同じ谷（16 D で 534.518 管）。
- 丸四つ組は inside でも組める。鏡にはならない（どの糸も outside と同じ向きに回る）。Σ と 1サイクル ÷ 幅は outside とほぼ同じ。
- 対照は 083 を節点までビットで出し直した。
