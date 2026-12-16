# Task 102: 角八つ組をアプリに載せる

指示書と結果は `docs/tasks/102-app-kaku-yatsu.md`。形は Task 101 の書き出し（`Scripts/task101/export/`）のままで、ここにあるのは色選びと、写真と並べる道具だけ。
Python は Task 075 の venv（`.build/task075/venv`）。写真と頁の画像の取り出し方は `Scripts/task101/README.md`。どの絵も git の外に出る（本の写真が入るため）。

`P=.build/task075/venv/bin/python` として、リポジトリの根から。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task102/choose_colouring.py` | 教科書 p.58「組みはじめ」の図の糸玉の色を測り、30色からいちばん近い色を選ぶ |
| `sh Scripts/task102/shoot.sh <Kumihimo.app> <UDID>` | アプリの3Dとカードを、写真に近い色と見本配色で撮る（`.build/task102/shots/`）。比較画面の入ったビルドを渡す |
| `$P Scripts/task102/beside.py` | 2冊の写真と並べる（`.build/task102/peek/recipe.png`、`textbook.png`） |

コマ数と記憶の量は Task 098・100 と同じ測り方（`--braid-frames` のログと `footprint`）。
