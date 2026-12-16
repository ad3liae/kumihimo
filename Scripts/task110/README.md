# Task 110: 十六金剛ねじり組の区間を w = 0.5 の解に差し替える

指示書と結果は `docs/tasks/110-kongo-nejiri-w050-app.md`。形は Task 105 が解いた `jyuroku-kongo-nejiri-16-w050`（横の糸の張力がほかの半分、λ 1.65 D）で、解き直していない。

**`export/jyuroku-kongo-nejiri-16.*`（Z）と `export/jyuroku-kongo-nejiri-s-16.*`（S、Z の鏡）がアプリの正本。** アプリへは `Scripts/task098/copy_sections.sh` が写す。
105 の `export/` を直接写さないのは、候補が 3 つあり、アプリは組みの id（`jyuroku-kongo-nejiri-16`）でファイルを探すため。**点は 105 のファイルと 1 バイトも違わない**（`section.py check` が見る）。
103・104 の `export/`（w = 1 の解）は研究の記録で、写し手は読まない。

`P=.build/task075/venv/bin/python` として、リポジトリの根から。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task110/section.py`、`section.py check` | 105 の解から Z を、Task 104 の `mirror.py` で S を書く。`check` は 105 のファイル・前の形・教科書 2 頁・継ぎ目・隙間と比べる |
| `sh Scripts/task098/copy_sections.sh`、`--check` | アプリへ写す。写しが正本と同じかを見る |
| `sh Scripts/task110/weigh_both.sh <前の app> <今の app> <UDID>` | 前と今の重さを交互に（Task 104 の `weigh.sh`・`frames.sh`） |
| `OUT=.build/task110 sh Scripts/task104/shoot.sh <今の app> <UDID>` | 写真と並べる絵を撮る |
| `$P Scripts/task110/beside.py` | 写真 3 枚・前の形と並べる（`.build/task110/peek/`、git の外） |
