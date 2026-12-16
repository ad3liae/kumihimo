# Task 105: 十六金剛ねじり組の横の糸を弱く引く（w < 1）

指示書と結果は `docs/tasks/105-kongo-nejiri-weak-horizontal.md`。研究用の Python で、製品コード（Swift）とアプリの資源、Task 103 の書き出しには触れない。

**決まりは Task 103 のまま**（重なり無しで E = Σ wᵢ ℓᵢ が最小、ねじらない敷き方、絹糸 10 本、ねじの角は自由）。**検査を 2 つ直した。**

- **接触を、次の区間だけでなく糸が届くかぎり先の区間まで見る**（`wide.py`）。弱く引いた糸は 2〜4 区間ぶん後戻りすることがあり、2 つ先・3 つ先の区間と重なっても前の式は気づかない。
- **巻き数を、後戻りに強い数え方にする**（`sound.py`）。前の数え方は、糸が大きく後戻りすると整数にならず、すり抜けていないのに「すり抜けた」と止める。

**Task 103 の README と指示書にある「1.25 D ですり抜けて止まる」は、この誤った警報だった。** 前の Task のプログラムは変えていない（読み込んだ側で差し替える）。

## 作り直す順

Task 103 の入れ方のとおり（`Scripts/task103/README.md`）。Task 103 の解き（`.build/task103/runs`）と写真（`.build/task103/photo`）が要る。`P=.build/task075/venv/bin/python` として。

| コマンド | すること | 時間 |
| --- | --- | --- |
| `$P Scripts/task105/sound.py known`、`wide.py` | 直した 2 つの検査を、答えの分かる形と前の式で確かめる | 数秒 |
| `$P Scripts/task105/weak.py tubes ladder W --threads 1`（W = 1.5、1、0.75、0.5、0.33、0.25） | 管の梯子 | 6 本並べて 5 分 |
| `$P Scripts/task105/weak.py tubes best LAM --threads 1`（LAM = 5、4、3.5、3、2.75、2.5、2.25、2、1.75、1.5、1.25） | どの w の解からも解き直し、いちばん短い形を採る | 7 本並べて 25 分 |
| `$P Scripts/task105/weak.py silks ladder W least --to 1.5`（W = 0.75、0.5、0.33） | 絹糸の梯子 | 並べて 50 分 |
| `$P Scripts/task105/weak.py silks lower LAM least 0.75 0.5 0.33`（LAM = 1.45、1.75） | w = 1 の解から、λ のまま w を下げる | 25 分 |
| `$P Scripts/task105/weak.py silks rung W least 1.75 1.65 1.6 …`（`--eased` で、w を下げた方の解から） | 写真のらせんに合う λ のまわり | 1 段 1〜8 分 |
| `$P Scripts/task105/weak.py silks back 1.45 least 0.5` | w を 1 に戻すと元の形に戻るか | 15 分 |
| `$P Scripts/task105/weak.py silks onward W least W2 … --file 解 --tag 名`、`silks along W least LAM … --file 解 --tag 名` | どの解からでも、λ のまま w を、または w のまま λ を動かす。**103 の形より短い形はここで出た**（順番は下） | 1 段 1〜6 分 |
| `$P Scripts/task105/report.py best`、`report.py silks 2`、`report.py shortest` | 表。`shortest` は同じ w・λ の解を短い順に | 数秒、1 分、10 秒 |
| `$P Scripts/task105/compare.py read 2`、`sides FILE …` | 写真と同じ読み。見る向きを 12 通り変えたときのぶれ | 1 分、4 分 |
| `$P Scripts/task105/compare.py beside …`、`cuts …`、`pulls LAM` | 絵（`W:WAY:LAM`、w を下げた方は `:eased`、ほかの解は `:ファイル名` を付ける） | 1 分 |
| `$P Scripts/task105/write.py`、`write.py check` | 候補 3 つを `export/` に書く（git に入れる）。その検査 | 10 秒、30 秒 |
| `$P Scripts/task105/sound.py tubes` / `silks 1.75` | Task 103 の解と新しい解を、直した検査に掛ける | 1 分 |

解きは `.build/task105/runs/`、絵は `.build/task105/peek/`（どちらも git の外）。ファイルの名前は `silks_`（5 D から詰めた）、`eased_`（w を下げた）、`back_`（w を 1 に戻した）、`lap_`（そこからさらに動かした。終わりの字が `--tag`）。

書き出した 3 つへの道（どれも、先に `lower` で w = 1・1.45 D から w を下げた解が要る）:

- `w100`: `lower 1.45` の w = 0.5 → `back 1.45 least 0.5` → `along 1 least 1.5 1.55 --file back_w1_least_lam1.45_eased0.5 --tag e`
- `w075`: `lower 1.75` の w = 0.5 → `rung 0.5 least 1.75 1.7 1.65 --eased`、`rung 0.5 least 1.65 1.6 --eased` → `onward 0.75 least 1 0.5 --file eased_w0.5_least_lam1.6 --tag c`
- `w050`: `lower 1.75` の w = 0.33 → `rung 0.33 least 1.75 1.7 --eased`、`rung 0.33 least 1.7 1.6 --eased` → `onward 0.5 least 0.75 --file eased_w0.33_least_lam1.6 --tag d` → `along 0.5 least 1.65 1.7 --file lap_w0.5_least_lam1.6_d --tag h`
