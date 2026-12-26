# Task 131: 内記組を絹糸から解く

指示書と結果は `docs/tasks/131-naiki-from-silks.md`。

**道具は Task 129（十六金剛組）のものを、この組みの手で動かす**（`base.py` が `Scripts/task123/` の `one`・`two` に、ここの `hands.py` を渡す）。解き方も同じ: 16本とも絹糸10本、張力は全部同じ、
曲げ無し、重なり無し、台の上で上を通る糸は内側。123〜130 のファイルは変えていない。

この組みで違うところ:

- **初めての筒の組み。** 初めの形を何通りも用意し（`hands.SHAPES`）、解は形ごとのフォルダー（`.build/task131/runs/<形>/`）に分けて置く。解の名は `flat-full/silks_least_zero_lam3` のように、フォルダーごと書く。
  - `round`: 丸い輪を、細い糸から太らせて立てる（129・130 と同じやり方）。**太るあいだに筒が内へ落ちる。**
  - `flat`・`flatb`: 軽くつぶした輪。長い軸が場所の上（`flat`）か、場所と場所の間（`flatb`）か。
  - `press`・`pressb`: 上下の層が触れるまで平たくつぶした輪。`press-full` で始めても、`flat-full` と同じつぶれた形に戻る（平たいままにするには、押さえ続ける力が要る）。
  - `ring`: 丸い輪で、1まわりの8本を同時に運んだもの（8回まわして同じ）。
  - `…-full`: はじめから本当の太さで、糸どうしが触れない広さに立て、張力だけで引き寄せたもの。**筒が残るのは `ring-full` だけ。** ただし 5 D をねじ 0 で梯子から始めると落ちた（`ring-sunk` に分けて残した）。ねじ自由で解いて揺らした管から始めると残る。
- **区間は本の1段**（16手ぶん。どの糸も1度ずつ運ばれる）。元の場所に戻るのは8段。
- **ねじは 0 に置いた**（組みが自分の鏡と同じ）。つぶれた形は自由にしても 0 のまま（2.75 D で +0.06°）。空いた筒は、へこみながら少しずつねじれ始めた（2.75 D、30 回で −1.6°）ところで止めた。
- 写真はつぶして平らにした筒なので、「1段 ÷ 幅」でなく **「1段 ÷ 外周」** で比べる（`read_photos.py`）。

| ファイル | すること |
| --- | --- |
| `hands.py` | レシピ本の8手と教科書の18手を符号にして突き合わせる。糸と色の戻り、鏡、初めの形 |
| `base.py` | Task 123 の `one`・`two` をこの組みの手と 16 本で読む。形ごとのフォルダー（`use_shape`）。ほかのどれよりも先に読む |
| `tubes.py`、`silks.py` | 一段目（管）と二段目（絹糸）。1つ目の言葉が初めの形で、あとは `task129/` と同じ。`tubes.py … shake` は、解を揺らして解き直す（筒が、そろっているだけで立っているのかを見る） |
| `wound.py` | **どの組みひもか**: 16本を組みひもの語として読み、2冊の手・鏡・上下を逆に読んだものと比べる。**一目飛び**（どの糸も1本の上・1本の下を交互）を解から数える |
| `shapes.py` | 切り口の丸さ・外周・中に入る円・まっすぐ通る円。`cuts` は切り口の絵、`apart` は2つの解の束の芯がどれだけ離れているか、`tubes` は管の表 |
| `plates.py` | **平らな板2枚で挟んで解く**（追補1）。`tubes`・`press` は H を下げていく、`laid` は板の間の管に絹糸を敷く、`back`・`shake` は板をそのままに広げて（詰めて）戻す・揺らす。`table` は幅・空洞・層の触れ合い・沈んだ目、`same` は2つの解が（天地や鏡、半段のずれを除いて）同じ形かを見る。解は `runs/plates/` |
| `out.py` | アプリへ渡す書き出し（`export/naiki-16.*`、形式は `Scripts/task097/FORMAT.md`）と、その検査（`check`）。平源氏組との三角形の数の比べも `check` の中。採った解は `plates/silks_shaken2_loose_p_H2.4_lam2.85` |
| `choose_colouring.py` | 見本配色を、レシピ本 p.22 の写真の糸の色から30色で選ぶ |
| `shoot.sh` | アプリの比較画面から撮る（正面・裏・斜め・真横・カード） |
| `peek.py` | 解を1つ描く。配色は2冊の4通り |
| `read_photos.py` | 2冊の写真から、1段と1目（外周の 1/8）を読む。解の「1段 ÷ 外周」と、写真が求める λ。`drawn` は解の絵を写真と同じに読み、読みの癖を見る。`sheet` は形を見比べる絵 |

## 作り直すとき

上から順に。解は `.build/task131/runs/<形>/`、絵は `.build/task131/peek/`（どちらも git の外）。1つの解は 1〜16 分（2 スレッド）、全部で約 160 分。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task131/hands.py; $P Scripts/task131/wound.py                       # 2冊の手、語、鏡
$P Scripts/task131/tubes.py round ladder 5 4 3.5 3 2.5 2 1.75 1.5 --turn free  # 管。ring-full・flat-full も同じ
$P Scripts/task131/tubes.py ring-full shake 5 --noise 0.02 --turn zero         # 空いた筒の、ねじ 0 の始め
$P Scripts/task131/tubes.py press-full ladder 5 4 3 2.5 --turn zero            # つぶしてから始める。pressb-full も
for s in round flat-full ring-full; do
  $P Scripts/task131/tubes.py $s ladder 5 --turn zero                          # ring-full は上の shake を使う
  $P Scripts/task131/silks.py $s laid
  $P Scripts/task131/silks.py $s ladder least --turn zero --to 2.5 --step 0.5  # round は --to 2
  $P Scripts/task131/silks.py $s rung least 3 2.75 --turn zero --frm silks_least_zero_lam3
done
$P Scripts/task131/silks.py round back loose --frm silks_least_zero_lam2.75    # 広げて戻す。back tight は詰めて戻す
$P Scripts/task131/silks.py round dans silks_loose_least_lam2.75 --repeats 2   # 2段を区間にして揺らす
$P Scripts/task131/silks.py ring-full dans silks_least_zero_lam3 --repeats 1   # 空いた筒を揺らして解き直す。5・4・2.5 D も
$P Scripts/task131/silks.py ring-full back loose --frm silks_shaken_least_zero_lam3        # back tight も
$P Scripts/task131/silks.py ring-full back loose --by 1.1 --frm silks_least_zero_lam2.5    # 2.5 D から 2.75 D へ、また 2.5 D へ
$P Scripts/task131/shapes.py; $P Scripts/task131/wound.py ring-full/silks_shaken_least_zero_lam3 round/silks_loose_least_lam2.75
$P Scripts/task131/read_photos.py photos; $P Scripts/task131/read_photos.py solves
$P Scripts/task131/read_photos.py drawn ring-full/silks_shaken_least_zero_lam3
$P Scripts/task131/read_photos.py sheet choose "A1　…" "A2　…" "B　…" ring-full/silks_shaken_least_zero_lam3 ring-full/silks_tight_least_lam3 round/silks_least_zero_lam3
```

追補1（板で挟む）。1つの解は 1〜6 分、全部で約 160 分。`--rounds 10` は、落ち着くのを待たずに次の H へ進む下見。

```sh
S=Scripts/task131/plates.py
$P $S check
$P $S tubes ring-full/tubes_d1_free_lam3_down5t0 3 4.8 4.6 4.4 4.2 4 3.8 3.6 3.4 3.2 3 2.8 --into a       # 2.5 D も
$P $S tubes press-full/tubes_d1_zero_lam3_down5t0 3 4.8 4.4 4 3.6 3.4 3.2 3 2.8 --into p
$P $S press ring-full/silks_shaken_least_zero_lam3 3 4.4 --into a1 --rounds 20                          # A1。2.75・2.5 D は、その1段の空いた筒から
$P $S press plates/silks_a1_H4.4_lam3 3 4 3.8 3.6 3.4 3.2 3.1 3 2.9 2.8 --into look --rounds 10         # 2.75・2.5 D も
$P $S press plates/silks_look_H3.6_lam3 2.65 3.6 3.2 3 2.8 2.7 2.6 2.5 2.4 --into a1 --rounds 10        # A1 から
$P $S press ring-full/silks_tight_least_lam3 2.65 4 3.6 3.2 3 2.8 2.7 2.6 2.5 2.4 --into a2 --rounds 10 # A2 から
$P $S laid plates/tubes_d1_zero_lam3_p_H4 --into p --rounds 6                                          # 平たい輪から
$P $S press plates/silks_p_H4_lam3 2.65 3.6 3.2 3 2.8 2.7 2.6 2.5 2.4 --into p --rounds 10
$P $S press plates/silks_p_H2.6_lam2.65 3 2.6 2.5 2.4 2.3 --into p --rounds 10                          # 2.75・2.5 D も
$P $S press plates/silks_p_H2.4_lam3 2.85 2.4 --into p; $P $S shake plates/silks_p_H2.4_lam2.85 --times 2
$P $S press plates/silks_a1_H2.4_lam2.65 2.85 2.4 --into a1; $P $S shake plates/silks_a1_H2.4_lam2.85 --times 2       # a2 も
$P $S back loose plates/silks_p_H2.4_lam2.85; $P $S back tight plates/silks_p_H2.4_lam2.85
$P $S shake plates/silks_loose_p_H2.4_lam2.85 --times 2                                                 # いちばん短い形: silks_shaken2_loose_p_H2.4_lam2.85
$P $S press plates/silks_loose_p_H2.4_lam2.85 2.85 2.52 --into lp                                       # 2.28 も
$P $S table; $P $S same plates/silks_shaken2_loose_p_H2.4_lam2.85 plates/silks_shaken2_a1_H2.4_lam2.85
```

- **板で挟んでも、始め方で行き先が少し違う。** 空いた筒から押すと、先に真ん中が内へくぼみ、2.6 D あたりまで押してようやく平らになる。平たい輪から始めると、くぼみを通らずに短い形へ行く。
- **ゆっくりへこむ形では、「落ち着いた」が早く出すぎる。** 空いた筒の 3 D は 5 回で落ち着いたと出たが、揺らして解き直すと 39 回かけて 0.13%、詰めて戻すと 0.74% 縮んだ。**空いた筒は1つの形に決まらない**（指示書の結果の2節）。
- `silks.py table` の見出しの「÷（80 L）」は Task 113 の文のままで、値は 160 本で割ってある。

写真（`.build/task131/photo/`）は本のスキャンから切り出したもので、**git にもアプリにも入れない**。

追補2（アプリに載せる）。

```sh
$P Scripts/task131/out.py; $P Scripts/task131/out.py check                                       # 書き出しと検査（`check weight` のように1つずつも）
sh Scripts/task098/copy_sections.sh; sh Scripts/task107/draw_pictures.sh                                # アプリの資源と、カードの絵
$P Scripts/task131/choose_colouring.py                                                                  # 見本配色
sh Scripts/task131/shoot.sh <Kumihimo.app> <simulator UDID>                                             # 比較画面を入れた Release のビルドを渡す
```

- **板は解くときの条件で、書き出しには入らない**（見出しの `rule` の文にだけ出る）。
