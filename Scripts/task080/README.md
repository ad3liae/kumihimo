# Task 080: 丸四つ組を、レシピ本の PDF で確かめ直す

指示書は `docs/tasks/080-maru-yotsu-recheck-with-recipe-pdf.md`。製品コード（Swift）とは関係しない研究用の Python。
**新しく解かない。** Task 078 の解（`.build/task078/cache/`）を Task 079 の写し方（`Scripts/task079/handedness.py`）で写真の向きにして読むだけ。
`Scripts/task078/`・`task079/` は読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う。足りない包みは無い（`requirements.txt` は 079 と同じ）。
頁を画像にするのに `pdftoppm`（poppler）を使う。

## 本の PDF

- レシピ本: `.build/sources/うつくしい組ひもと小物のレシピ.pdf`。**本の頁 ＝ PDF の頁 − 2**。1頁が 1920 × 1836 px の JPEG 1枚（72 ppi）なので、
  **72 dpi で PDF の画素そのもの**になる。それより上げても補間するだけ。
- 教科書: `.build/sources/かわいい組ひもの教科書.pdf`。600 dpi のスキャン、PDF の頁 ＝ 本の頁。
- 画像は `.build/task080/pages/` に置く（無ければ `photo.page_png` が `pdftoppm` で作る）。
- **Task 054 が測った Kindle の写し（`.build/task054/source/bookA-p10-maru-yotsu-photograph.png`）は、PDF の同じ頁を 1575/1920 ＝ 0.820 倍に縮めたもの**（ずれ 0 px、`photo.register`）。

## 読み方（`photo.py`）

- **1サイクル ÷ 紐幅**: Task 054 の読み（`Scripts/task054/measure_photograph.py`）をそのまま。PDF では窓と区切りを 1920/1575 倍にする。
- **繊維の向き**（この作業で足した）: 構造テンソル。明るさから陰（ぼかしたもの）を引き、勾配を取り、その2乗を足し合わせる。繊維は勾配と直角に走る。
  倍角で平均し、まとまり（coherence）で重みをつける。角は**紐の軸から、右上がりを正**（紐は頁に横たわり、房が右）。
  - 2つの読み: **細かい**（陰 2 px、勾配 0.7 px、足し合わせ 2 px。繊維そのもの）と**粗い**（6・1.5・5 px。山1つぶんの筋）。
    長さは写真 b（PDF で紐幅 72 px）のもので、別の紐幅では比で伸ばす。
  - 領域: 藤（赤と青が緑より上）・白・緑・紫を色で分け、紐の輪郭（Task 054 の肌理の規則）の中の帯（中心の帯は幅の ±22%）に限る。
  - 教科書の写真は印刷の網点を 1 px ぼかしてから読み、輪郭の閾値は 10（紙が無地）。
- `measurement-procedures.md` の角の符号（立てて右下がりが正）でも、寝かせて右上がりは正。

## コマンド

| コマンド | すること | 時間 |
| --- | --- | --- |
| `.build/task075/venv/bin/python Scripts/task080/photo.py` | 頁を画像にし、写真を読む（1サイクル ÷ 紐幅、繊維の向き） | 約 6 秒 |
| `.build/task075/venv/bin/python Scripts/task080/lambdas.py` | λ = 1.5・2・3・4 D の解を読む（079 の角、078 の比、解の絵に写真と同じ読み） | 約 12 秒 |
| `.build/task075/venv/bin/python Scripts/task080/sheets.py` | 比較図 `.build/task080/sheets/b-photo-pdf.png`（off_screen） | 約 5 秒 |
| `.build/task075/venv/bin/python Scripts/task080/check.py` | 自己検査。通れば終了コード 0 | 約 4 秒 |

## ファイル

- `photo.py` — 頁の画像化、Kindle との突き合わせ、Task 054 の読み、繊維の向き、写真 a・b・c と教科書の写真の読み。
- `lambdas.py` — λ ごとの表。解の絵は Task 079 の `sheets.model_image` で描く（配色 b、横から、平行投影）。
- `sheets.py` — 比較図。
- `check.py` — 自己検査。
