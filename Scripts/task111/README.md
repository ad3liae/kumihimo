# Task 111: アプリの組みに、もっと短い形が残っていないか

指示書と結果は `docs/tasks/111-shorter-shapes-check.md`。研究用の Python で、製品コード（Swift）とアプリの資源、書き出しの正本（`Scripts/task097`・`task101`・`task110` の `export/`）には触れない。

**決まりは各組みの書き出しのまま**（λ・絹糸の本数・張力・ねじの角の扱い）。解き手と検査は Task 105 のもの（`wide.py`、`sound.py`）で、ねじの角が 0 の組みは、そこからねじの変数だけを止めてある（`again.py` の `HeldWide`）。

## 作り直す順

アプリの形の元の解（`.build/task097`・`task099`・`task101`・`task103`・`task105` の `runs`）が要る。どの解かは `again.py` の `BRAIDS`。2026-12-16 の実行は 4 本並べて 2 時間 35 分（1 周目 84 分、2 周目 63 分、3 周目は途中で止めた）。写真の読みには各 Task の写真の切り抜き（`.build/task…/photo`）も要る。`P=.build/task075/venv/bin/python` として。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task111/again.py check` | 6 組みの決まりが書き出しの見出しと合うか、ずらしですり抜けないか、勾配 |
| `$P Scripts/task111/again.py all yotsu kaku yatsu hira maru neji --jobs 4 --threads 2 --until HH:MM` | 出発の形を変えて全部解く。途中で止めても、落ち着いた解は残り、同じコマンドで続きから |
| `$P Scripts/task111/again.py chain BRAID lap1`（`lap2` …） | 2 周目（3 周目 …）: そのときいちばん短い解から、λ を詰めて戻す・広げて戻すをもう一度 |
| `$P Scripts/task111/against.py known`、`table`、`times` | 比べる量を答えの分かる形で確かめる、組みごとの表、かかった時間 |
| `$P Scripts/task111/against.py shapes yotsu kaku` | 着いた形どうしを総当たりで重ねて、何通りかを数える。点の多い組みは 1 組み 10 分以上かかるので、この 2 組みだけ済んでいる |
| `$P Scripts/task111/photo.py read BRAID TAG …`、`beside BRAID TAG …` | 写真と同じ読み、写真と並べた絵（`.build/task111/peek/BRAID.png`）。1 組みずつ |
| `$P Scripts/task111/write.py`、`write.py check` | 短い形を `export/` に書く（git に入れる）。その検査 |

解きは `.build/task111/runs/`、記録は `.build/task111/logs/`、絵は `.build/task111/peek/`（どれも git の外）。解の名前は `BRAID_TAG.npz`。`TAG` は始めた所:

| TAG | 始めた所 |
| --- | --- |
| `same` | 今の解（対照） |
| `other`（丸源氏は `more`・`less`） | 敷き方が逆の解。丸源氏は 2 通りの敷き方が同じなので、束を 1 回多く・少なく回して敷く |
| `tight`・`tight2` | λ を 0.9 倍・0.8 倍に詰めて戻す（`tight_90` などは途中の λ の解） |
| `loose`・`loose2` | λ を 1.25 倍・1.5 倍に広げて戻す |
| `noise1`〜`3` | 絹糸をばらばらに最大 0.3・0.4・0.49（太さの倍）ずらす |
| `pull`（十六金剛ねじりは `push` も） | 一部の糸の張力を半分にして戻す（`push` は 2 倍にして戻す） |
| `turn+5`・`turn-5` | ねじの角を ±5° ずらす（ねじの角が自由な組みだけ） |
| `lap1_…`・`lap2_…` | 2 周目・3 周目 |

`export/` の `…-short` は**アプリに入れていない**。入れるかどうかは別の指示書で決める。
