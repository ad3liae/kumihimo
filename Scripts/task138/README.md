# Task 138: 十六金剛・十二金剛の1段の長さを写真で測り直し、その長さで解いて並べる

指示書と結果は `docs/tasks/138-kongo-dan-length.md`。研究だけで、アプリも書き出しも変えない。

**道具は Task 129（十六）・130（十二）のものを読んで動かす。** 2つの Task は同じ名前のモジュール（`base`・`hands`・`shapes`・`read_photos`）を持つので、
1つのプロセスは片方の解だけを読む（`check.py`・`compare.py` の最初の引数）。

| ファイル | すること |
| --- | --- |
| `reading.py` | **1段の読み方**。まっすぐにした紐を円筒として広げ、目の間の暗い筋の並びを、自分をずらしたものと重ねて読む（`docs/measurement-procedures.md` 6 の「金剛組の1段を、目の並びから読む」） |
| `check.py` | 答えの分かる解を、写真の大きさ・写りに描いて `reading.py` で読む。`short` は十六金剛返しの一様な所と同じ、幅の2倍の長さ4つから |
| `photos.py` | 本の写真を読む（表と `.build/task138/read.json`）。`marks` は、読んだ並びの目に印を付けた絵 |
| `silks.py` | **A**（角は自由）と **B**（角を固定）を解く。`all` は残っているものだけを、並べて解く |
| `compare.py` | 載せている解・A・B・写真の表（`table`）、検査（`checks`）、並べた絵・目の拡大（`beside`） |

## 作り直すとき

解は `.build/task138/solves/<場合>/runs/`、絵は `.build/task138/peek/`・`drawn-as-photos/`（どれも git の外）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task138/check.py 129 silks_least_free_lam2 silks_tight_least_lam2.6 silks_least_free_lam3   # 読み方を確かめる（十六）
$P Scripts/task138/check.py 130 yatsu-kongo-s-8@task097 silks_loose_least_lam2 silks_least_free_lam2.6 # 八つ・十二
$P Scripts/task138/check.py 129 short silks_least_free_lam2 silks_tight_least_lam2.6
$P Scripts/task138/photos.py && $P Scripts/task138/photos.py marks
$P Scripts/task138/silks.py all --at 3 --threads 2      # 3本ずつ並べて。1本 0.5〜6 分、全部で 40 分ほど
$P Scripts/task138/silks.py table
$P Scripts/task138/compare.py 129 checks; $P Scripts/task138/compare.py 130 checks
$P Scripts/task138/compare.py 129 table; $P Scripts/task138/compare.py 130 table
$P Scripts/task138/compare.py 129 beside; $P Scripts/task138/compare.py 130 beside
```

- **描いた絵はとっておいて使い回す**（`drawn-as-photos/`）。解を解き直したら、その名前の絵を消してから読む。
- **角の固定**は Task 099 の `Held`（角に勾配を渡さない）。始めの形は、A を軸に沿って一様にねじり戻したもの（`silks.py` の `twisted`）で、糸どうしは通り抜けない。
- 写真（`.build/task129/photo/`・`task130/photo/`・`task137/photo/`・`task138/photo/`）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。
