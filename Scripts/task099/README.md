# Task 099: ねじの角を 0 に固定して解き直す（丸四つ組・平源氏組・丸源氏組）

指示書と結果は `docs/tasks/099-zero-turn.md`。研究用の Python で、製品コード（Swift）は読むだけである。
解く決まりは Task 097 のまま（長さの和が最小、重なり無し、曲げ無し、点は 3 次元で自由、繰り返し）で、**区間のねじの角だけを変数から外して 0 に置く**。

**書き出し先は Task 097 の `Scripts/task097/export/` である**（形式は同じ `FORMAT.md`）。いま入っている丸四つ組・平源氏組・丸源氏組はこの Task のもの、
八つ金剛組 S・Z は Task 097 のもの。

## 入れ方

Task 075 の venv（`.build/task075/venv`、`Scripts/task097/requirements.txt`）と C のコンパイラ。出発点は Task 097 の解（`.build/task097/runs/`、git の外。
作り直し方は `Scripts/task097/README.md`）。解きは `.build/task099/runs/`、絵は `.build/task099/peek/` に出る。

## 作り直す順

`P=.build/task075/venv/bin/python` として。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task099/zero.py check` | ねじを止めたときの勾配を、数値微分と比べる |
| `$P Scripts/task099/zero.py <yotsu / hira / maru> <zero / free> [--threads 3] [--limit 3600]` | 1 本解く（29〜88 秒）。`zero` は 0 に固定、`free` は同じ出発からねじも自由（比べるためだけ） |
| `$P Scripts/task099/compare.py sums` | 長さの和、めり込み、巻き方、回ろうとする力 |
| `$P Scripts/task099/compare.py apart` | 097・自由・0 固定・それぞれの鏡の、形の離れ |
| `$P Scripts/task099/compare.py itself` | 組みを鏡に写すと自分に重なるか |
| `$P Scripts/task099/compare.py values <yotsu / hira / maru>` | 097 の表の量（1 組みに 1 プロセス） |
| `$P Scripts/task099/write.py` | 0 固定の 3 つを `Scripts/task097/export/` に書く。八つ金剛組には触れない |
| `$P Scripts/task099/write.py <cords / numbers / sees / weight>` | 097 の確かめを、いま書き出してあるものに通す |
| `sh Scripts/task098/copy_sections.sh` | アプリの資源へ写す（`--check` で比べる） |
| `$P Scripts/task099/edge.py [--pictures] [--cures] [--zoom=1.8] [--where]` | 平源氏組の上の縁の透けた所を、アプリと同じ描き方を作り直して数える。管の角の数だけを変えて比べる |
| `$P Scripts/task099/edge.py card` | 同じことを、カードの絵（遠近なし）で |
| `$P Scripts/task099/edge.py shot <画面の写真>…` | アプリの画面の写真そのものから数える |

## 気をつけること

- `edge.py` の「8 角（アプリ）」は Task 099 のときのアプリである。**Task 100 から、アプリの管は「角を 1.082 倍外へ」の方で描いている。**
- `edge.py` は差し替える前の書き出しを `.build/task099/before/` から読む。無ければ `git show 481cea0:Scripts/task097/export/hira-genji-16.json`（と `.f32`）で取り出せる。
- **`Scripts/task097/export.py` は、この 3 つを書かない**（`LATER`）。書くと、ゆっくり回る前の形に戻ってしまうため。
- モジュールの名前は、ほかの Task の `solve`・`export`・`check` と重ならないように付けてある。
