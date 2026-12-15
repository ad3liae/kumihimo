# Task 093: 絹糸に曲げにくさを加える

指示書は `docs/tasks/093-bending-stiffness.md`。製品コード（Swift）とは関係しない研究用の Python。
092 の平源氏（2.5 D、1 段 48 面）と 091 の八つ金剛（3 D、1 サイクル 128 面）の解きに、絹糸 1 本ごとの曲げの
エネルギーを足し、曲げの長さ ℓ_b を 0 から少しずつ大きくして解き直す。Task 075〜092 のスクリプトは読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う（`requirements.txt`）。092 と 091 の解き（`.build/task092/runs/`、
`.build/task091/runs/`）と、その元の 089・090・087 の解きが要る。出力は `.build/task093/`（`runs/`、`logs/`、`peek/`）。

## 使い方

    P=.build/task075/venv/bin/python
    $P Scripts/task093/stiff.py check                                  # 勾配を数値微分と比べる
    $P Scripts/task093/stiff.py run --braid hira  --ladder 0.5,1,2,4   # 平源氏
    $P Scripts/task093/stiff.py run --braid yatsu --ladder 0.5,1,2,4   # 八つ金剛
    $P Scripts/task093/stiff.py run --braid hira --form harm --tag harm --ladder 0.5,1,2,4    # 式の ds を調和平均にして
    $P Scripts/task093/stiff.py run --braid hira --ladder 0 --tag control                     # 対照: 曲げ無しのまま解き直す
    $P Scripts/task093/stiff.py run --braid hira --ladder 0.5 --lam 2.6 --tag lam2.6 \
        --start-run .build/task092/runs/silks_lam2.75_from5.75_p48.npz                        # 平源氏の 2.6 D
    $P Scripts/task093/stiff.py run --braid yatsu --ladder 2 --form harm --tag harm --start-run .build/task093/runs/yatsu_b2.npz
    $P Scripts/task093/stiff.py run --braid yatsu --ladder 4 --form harm --tag harm --start-run .build/task093/runs/yatsu_b4.npz
                                                                       # 八つ金剛を、もう一つの式で確かめる（平均の式の解から）
    $P Scripts/task093/report_stiff.py hira  --pictures --best 0.5     # 表・検査・絵
    $P Scripts/task093/report_stiff.py yatsu --pictures --best 0.5
    $P Scripts/task093/report_stiff.py hira --tag harm                 # 同じ表を、--tag の付いた解きで（control・lam2.6・harm）

## 決めたこと（短く。詳しくは指示書の「結果」）

- **式**: E = Σℓ + (ℓ_b² / 2) Σ θ² / ds。θ は節点での向きの変わり、ds は前後の線分の長さの平均（`--form mean`）。
  重なり・繰り返し・ねじ ψ は前の task の `fun` をそのまま呼び、その上に曲げを足すだけ（`stiff.bent`）。
- **もう一つの式**（`--form harm`）: ds を調和平均にしたもの。長い線分のすぐ隣の折れ目を、平均は安く、調和平均は高く数える。
  面の粗さの効きを見るための比べ。
- **変数の取り替え**: 張力と曲げの硬さの帯行列（絹糸ごと）で変数を取り替える。最小にする量は変わらず、反復が進みやすくなるだけ。
- **落ち着きの判定**は、長さの和でなくエネルギー全体で（078 の決まりの量だけを替えた）。
- **時間切れ**でも、めり込みが 1e-3 d_f 以内で通り抜けが無ければ、「落ち着ききらず」と印を付けて次の段の初めの形に使う。
- **目の溝**（`report_stiff.eyes`）: 広い面から見た表面の高さの地図（0.1 d_f の格子）で、見える糸が替わる所の谷の深さ。
- **絵の光**: 092 の絵は正面からの光で影が無く、溝が見えない。`shaded` は高さの地図に斜めの光と影を当てて描く。
