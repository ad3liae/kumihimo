# Task 112: 八つ金剛返し組を絹糸から解く

指示書と結果は `docs/tasks/112-yatsu-kongo-gaeshi.md`。研究用の Python で、製品コード（Swift）とアプリの資源には触れない。

**決まりは Task 095〜105 のまま**（絹糸 10 本、曲げ無し、張力は全部 1、重なり無しで長さの和が最小、上を通る糸は内側）。接触と巻き数の数え方は Task 105 の直したもの（`wide.py`・`sound.py`）。
**区間は 1 工程**（S 6 段・持ち替え・Z 6 段・持ち替え ＝ 6 サイクル）で、アプリの八つ金剛の区間の 3 倍の長さになる。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.38–39 の手順を符号にし、図・アプリの表・外した返し組の表と照らす。初めの形 |
| `one.py` | 一段目（糸 1 本 ＝ 太さ D の管）。ねじの角は自由か 0 |
| `two.py` | 二段目（1 糸に絹糸 10 本）。敷いて解く、広げて・詰めて戻す、節点の間隔をそろえる、離れを比べる |
| `along.py` | 軸に沿った太さ・断面・帯の傾き、一様な形への戻り、持ち替えの糸 |
| `shots.py`、`sheet.py` | 写真と絵を同じ読み方で読む。並べた絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。その検査 |

## 作り直す順

Task 097 の入れ方のとおり（Python の環境、C の核）。Task 097 の八つ金剛 S・Z の解（`.build/task097/runs`）が要る。`P=.build/task075/venv/bin/python` として。

| コマンド | すること | 時間（M1） |
| --- | --- | --- |
| `pdftoppm` で教科書 p.38・p.39 を 600 dpi の `.build/task112/photo/t-002.jpg`・`t-003.jpg` に、レシピ本 p.20 の写真を `r22-000.jpg` に | 写真（git に入れない） | 数秒 |
| `$P Scripts/task112/hands.py` | 手順の表と照らし合わせ | 数秒 |
| `$P Scripts/task112/one.py solve …`、`ladder 4.005 3.6 3.2 2.9 2.67 …`（`--turn free\|zero`、`--turned 0\|-26`、`--word gaeshi\|s\|z\|long`） | 管の解き | 4 本並べて 9 分 |
| `$P Scripts/task112/one.py table`、`check` | 管の表、勾配の確かめ | 数秒 |
| `$P Scripts/task112/along.py tubes --lam 4.005 --turn zero` | 管の曲線と表 | 20 秒 |
| `$P Scripts/task112/two.py lay least`、`lay least --cores 4.005` | 絹糸の解き 2 つ（2.67 D の管の芯から、4.005 D の管の芯を縮めて） | 2 本並べて 28 分 |
| `$P Scripts/task112/two.py back loose --frm silks_least_zero_cores4.005_lam2.67`、`back tight --frm …` | 広げて戻す、詰めて戻す | 2 本並べて 32 分 |
| `$P Scripts/task112/two.py respace --frm silks_loose_lam2.67 --step 0.5` | 節点の間隔をアプリの解と同じ 0.5 d_f に戻して解き直す。**これを採った** | 9 分 |
| `$P Scripts/task112/two.py respace --frm silks_least_zero_cores4.005_lam2.67 --step 0.4437`、`free --frm silks_loose_step0.5_lam2.67` | 確かめ: 節点を細かくしただけの解、ねじの角を自由にした解 | 4 分、3 分 |
| `$P Scripts/task112/two.py table`、`apart` | 絹糸の表、採った解との離れ | 3 分 |
| `$P Scripts/task112/along.py silks` | 絹糸の曲線と表 | 1 分 |
| `$P Scripts/task112/shots.py photo`、`shots.py solve` | 写真と解の絵の読み | 10 秒、1 分 |
| `$P Scripts/task112/sheet.py` | 写真と並べた絵 | 2 分 |
| `$P Scripts/task112/out.py`、`out.py check` | 書き出しと検査 | 数秒、1 分 |

`two.py shortest` が採る解は、λ 2.67 D で落ち着いた、ねじ 0、**節点の間隔が 0.5 d_f の 3% 以内**のもののうち、一番短いもの。間隔が細かいと、同じ形でも Σℓ が 0.1% 台だけ短く出るため。

解きは `.build/task112/runs/`、絵は `.build/task112/peek/`（どちらも git の外）。
