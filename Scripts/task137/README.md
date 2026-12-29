# Task 137: 十六金剛返し組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/137-jyuroku-kongo-gaeshi.md`。2冊の返し方が食い違うので、**教科書 p.46–47 の順・6段ずつ**で解いた（指示書の追補1）。レシピ本の順（`recipe6`）は、比べるためだけに途中まで解いた。

解き方は Task 123〜129 のまま（16本とも絹糸10本、張力は全部同じ、曲げ無し、重なり無し、台の上で上を通る糸は内側）。112〜129 のファイルは変えていない。

この組みで違うところ:

- **区間は半工程**（S と持ち替え）で、**終わりが始まりの鏡**（`glide.py`）。どちらの本の1工程も、半工程進めて鏡に映すと自分に重なる（`books.py`）ので、1工程ぶんの半分の点で解ける。鏡がねじを止めるので、ねじの角は変数ではない。
- 絹糸を敷くとき、束の切り口も鏡で閉じる。10本の詰め方は1本だけ鏡の軸を持つので、その軸で合わせる（`silks.py` の `lay`）。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.46–47 とレシピ本 p.64 の手を符号にする。図 [5]・[11] のスリット、1工程で戻ること、返しをはさんだ目の空き方、初めの形 |
| `books.py` | **2冊が同じ組みひもか**を、交わりの語の行列で比べる（天地と鏡も） |
| `glide.py` | 半工程を区間にする解き方。勾配と、1工程をまとめて測った値との一致を確かめる |
| `base.py` | Task 123 の `one`・`two` をこの組みの手で読む |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。解の名前は本と段数（`textbook6`、`recipe6`） |
| `read_photos.py` | 写真の返し目の場所と、1工程 ÷ 幅。`peek.py` が使うまっすぐにした写真も書き出す |
| `peek.py` | 解を写真と並べる。`close` は返し目2つの拡大（2冊の順の見分け） |
| `along.py` | 持ち替えから1段ずつ離れながら、太さ・断面・帯の傾き・1段の回り・真ん中の空き・一様な所との隔たりを測る。`apart` は解どうしの隔たり。1解 約 30 秒 |
| `out.py` | 採った解（`TAKEN`）を1工程ぶんにして `export/` へ書き出す。`check` は書き出しだけを読んで確かめる |
| `shoot137.sh`、`peek.py app` | アプリの 3D とカードを撮り、写真と並べる |
| `appears.sh`、`appears.swift` | 3D が出る瞬間を録り、紐が一部だけ先に見えるコマが無いかを読む（追補2）。1回 9 秒 |
| `choose_colouring.py` | レシピ本 p.64「糸の配色と配置」の色を測り、30色からいちばん近い色を選ぶ |

`.build/task075/venv/bin/python` で動かす。解は `.build/task137/runs/`、絵は `.build/task137/peek/`、写真は `.build/task137/photo/`（どれも git の外。写真は本のスキャンなので、git にもアプリにも入れない）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task137/hands.py; $P Scripts/task137/books.py 4; $P Scripts/task137/glide.py
$P Scripts/task137/tubes.py ladder textbook6 5 4 3.5 3                 # recipe6 も同じ
$P Scripts/task137/silks.py solve textbook6 3 --threads 4              # 3 D で落ち着くまでは 30 分より長い
$P Scripts/task137/silks.py rung silks_textbook6_laid_lam3 2.6 --how look --unfinished --limit 540      # 見比べる絵のための、途中の解
$P Scripts/task137/read_photos.py
$P Scripts/task137/peek.py close silks_textbook6_look_lam2.6 silks_recipe6_look_lam2.6
L=silks_textbook6_look_lam2.6                                          # 採った解の3つの候補。並べて走らせる
$P Scripts/task137/silks.py rung $L 2.6 --how down --unfinished --threads 3
$P Scripts/task137/silks.py back loose $L --unfinished --threads 2     # 広げて戻す
$P Scripts/task137/silks.py back tight $L --unfinished --threads 2     # 詰めて戻す
$P Scripts/task137/silks.py round zero silks_textbook6_tight_lam2.6    # 鏡の条件なしの1工程。zero のかわりに free でねじを自由にする
$P Scripts/task137/along.py silks_textbook6_down_lam2.6; $P Scripts/task137/along.py apart silks_textbook6_{down,loose,tight}_lam2.6
$P Scripts/task137/out.py; $P Scripts/task137/out.py check
```
