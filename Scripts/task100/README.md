# Task 100: 管の8角を外へ出す前と後を測る

指示書と結果は `docs/tasks/100-tube-edge-gap.md`。研究用の Python で、製品コードは読むだけ。形（`Scripts/task097/export/`）も変えない。
venv は Task 075 のもの（`Scripts/task097/requirements.txt`）。絵は `.build/task100/` に出る。

`P=.build/task075/venv/bin/python` として。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task100/gaps.py card` | カードの絵を作り直して、透けた点（試験と同じ数え方）と面積。5 組み、前と後（約 2 分） |
| `$P Scripts/task100/gaps.py solid [倍率]` | 3D を iPad のカメラで作り直して、透けた所の数と面積（約 8 分） |
| `sh Scripts/task100/shoot.sh <app> <before / after> <ipad / iphone> <UDID>` | アプリの画面を撮る。比較画面（`#if DEBUG`）の入ったビルドが要る |
| `$P Scripts/task100/gaps.py shots .build/task100/shots` | 撮った画面から、外形の幅と透けた所 |
| `$P Scripts/task100/gaps.py bright <絵>…` | 外形に沿った白い画素と、内側の明るい画素の数 |

- 描き方の作り直しは `Scripts/task099/edge.py`。「前」は角が絹糸の太さ、「後」は辺が絹糸の太さ（1 ÷ cos 22.5° = 1.0824 倍）。
- **`shots` は、外形の線から 4 画素以内の透けを数えない**（縁の明るい画素と見分けられないため）。縁ぎりぎりの細い切れ目は `solid` の方で見ること。
