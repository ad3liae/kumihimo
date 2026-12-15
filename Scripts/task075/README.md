# Task 075: 組紐の糸1本を、絹糸のカプセルの鎖の束として組む

指示書は `docs/tasks/075-one-thread-of-ten-silks.md`。製品コード（Swift）とは関係しない研究用の Python。

## 入れ方（1回だけ）

venv を `.build/task075/venv` に作る（`.build/` は git の外）。

```sh
python3 -m venv .build/task075/venv
.build/task075/venv/bin/pip install -r Scripts/task075/requirements.txt
```

`pip install --user -r Scripts/task075/requirements.txt` でもよい（そのときは下の
`.build/task075/venv/bin/python` を `python3` に読み替える）。

## ビューを開く

```sh
.build/task075/venv/bin/python Scripts/task075/view.py
```

- 左が糸（両端を左右から引いて張っただけ。撚りなし）、右がその断面（外形の幅 W・厚み T、丸の端では外接円 D）。
- ドラッグで回転、ホイールで拡大。キー: `u` 上から、`y` 横から、`o` 斜め30°、`x` 端から。
- スライダ: **絹糸の本数 N（ゲージ）** 1〜30、**段数 m**（1 = 平らなリボン 〜 m_max = 丸）、**カプセルの中心間 s / d_f**。
- チェック: 「最大の段数で最密円充填に切り替える」（既定は入。切ると m_max でも六方の段のまま）。
- 画面の左上に、ゲージ・使った並び（六方の段／最密円充填）・W・T・W/T・カプセルの数を出す。
- 起動時の値: `--n 10 --rows <m> --spacing 1.0 --length 10`（長さは丸の外径 D の倍数）、`--hex-at-max`。

## そのほかのコマンド

| コマンド | すること | 要るもの |
| --- | --- | --- |
| `python3 Scripts/task075/check.py` | 形のモジュールの自己検査（N=1〜30 の全段数、重なり無し・隣と接する・N 本・鎖がまっすぐ等間隔）。通れば終了コード 0 | numpy |
| `python3 Scripts/task075/bundle.py 10` | N=10 の段数ごとの W/d_f・T/d_f・W/T の表 | numpy |
| `.build/task075/venv/bin/python Scripts/task075/sheets.py` | 比較図を `.build/task075/sheets/` に撮る（off_screen） | pyvista |
| `python3 Scripts/task075/packing.py` | 最密円充填の座標 `packings.json` を確かめ直す（合っている N は解き直さない） | scipy |

## ファイル

- `bundle.py` — **形を作るモジュール**（描画に依存しない）。ゲージの表、断面（六方の段・最密円充填）、
  カプセルの鎖、糸。入力はゲージ・段数 m・s・L、出力は絹糸ごとのカプセルの端点と中心の列・半径、外形の W・T。
  軸は x が糸の長手、y が幅、z が厚み。単位はゲージの d_f の単位（mm）。
- `packings.json` — N=1〜30 の最密円充填の座標（円の直径 1、外接円の中心が原点）。`packing.py` が作る。
- `packing.py` — 上の座標を数値で探し、Packomania の比と突き合わせる。
- `check.py` — 自己検査。
- `view.py` — PyVista の対話ウィンドウ。描画の決まり（色・光・継ぎ目の溝）もここ。
- `sheets.py` — 比較図。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **力は解かない。** 張った絹糸は端と端を結ぶ直線。カプセルの中心はその上に等間隔（端は ±L/2 に固定し、
  数は L/s に最も近い整数。実際の中心間は L をその数で割った値で、画面に出す）。
- **断面は段数 m で手で選ぶ。** 六方の段（行の間 √3/2 d_f、半ピッチずらし）。段ごとの本数は楕円の弦に比例させて
  真ん中を多く。m_max は W/T が 1 に最も近い段数。m_max では Packomania の最密円充填に切り替える。
- **最密円充填の出典**: E. Specht, Packomania, "The best known packings of equal circles in a circle",
  <https://www.packomania.com/cci/cci.html>（2026-12-12 に N=1〜30 の比を読んだ）。座標はここで数値で探したもので、
  比は全 N で Packomania と相対 1.1×10⁻⁶ 以内。遊び（どの円にも触れない円）は最寄りの隣へ寄せて接させる（外接円は変えない）。
- **ゲージは仮**: 名前は「仮N本」。d_f は、丸の外径 D がアプリの仮の糸の直径 d = 2 mm（`docs/architecture.md`）に
  なるように決めた。本数も番手も作者に確かめていない。
- **見た目**: 生成り1色、明るい灰の背景。カプセルの継ぎ目に浅い溝（軸を両端で 0.18 r 縮める。描画だけ）。
  絹の光沢は Phong の鏡面反射に、カメラを糸の軸について鏡に映した向きの光を足して出す（どの向きから見ても
  各絹糸の上に長手方向の筋が立つ）。日本語は VTK がヒラギノ（.ttc）を描けないので Arial Unicode（.ttf）で出す。
