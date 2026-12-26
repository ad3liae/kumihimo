# Task 132 アプリのアイコンを入れる

- 状態: 指示
- 日付: 2026-12-27

## なぜ
アプリにはまだアイコンが無い（asset catalog も無い）。作者が絵を決めた（2026-12-27）:「G1で行ってみよう。アプリに適用するタスクを書いて」

絵は角八つ組の「組みはじめ」。紐の口へ8本の糸が台の8方向から集まるところを、台の下から見上げている。アプリに載せた角八つ組の形（`kaku-yatsu-8`）から描いた。
- 白 `#fffaf0` 4本、珊瑚朱 `#e6494b`・瑠璃紺 `#1e50a2`・山吹 `#f8b500`・鸚緑 `#00866b` を1本ずつ。地は白。
- 色は作者が選んだ和の色。糸色の一覧（`docs/colours.md`）とは別のもので、一覧には足さない。

## 0. 前提
- **枝:** 最新の `origin/main` から `claude/task-132-app-icon`。131 の枝には積まない。
- **作業フォルダに 131 の未コミットの変更（`docs/tasks/131-naiki-from-silks.md`）があれば、触れない・捨てない・この枝に混ぜない。** 131 が途中なら、別の worktree で作業する。このとき、下の指示書と画像は git に入っていないので、元のフォルダから写す。
- **最初のコミット:** この指示書と `docs/tasks/132-app-icon/preview.png`（docs だけ）。画像と設定のコミットは分ける。`git add -A` は使わない。
- **触れないもの:** `project.pbxproj` の署名・バンドル ID・下の1行以外。アプリ名（`CFBundleDisplayName`）。Swift のコード。repo 直下の untracked。
- 絵そのものは直さない。直したい所が見つかったら、報告に書く。

## 1. 用意してあるもの
`docs/tasks/132-app-icon/` にある。

| ファイル | 中身 | 行き先 |
| --- | --- | --- |
| `AppIcon.png` | 通常。1024×1024、sRGB、透明なし、角は四角のまま | 下の appiconset |
| `AppIcon-dark.png` | ダーク。地は透明（システムの暗い地が出る） | 同上 |
| `AppIcon-tinted.png` | 色合い調整。グレースケール、地は黒 | 同上 |
| `Contents.json` | 上の3枚を指す appiconset の見出し | 同上 |
| `render_icon.py` | 3枚を描き直す道具（Python、約1分） | `Scripts/task132/` |
| `preview.png` | 3枚を並べた見本。ダークの地と色合いは、こちらで仮に付けたもの | そのまま docs に残す |

## 2. アプリに入れる
1. `Kumihimo/Resources/Assets.xcassets/` を作る。直下の `Contents.json` は `info`（author xcode、version 1）だけ。
2. その中に `AppIcon.appiconset/` を作り、画像3枚と `Contents.json` を**移す**（docs 側に二重に残さない）。
3. `Kumihimo` は同期フォルダ（`PBXFileSystemSynchronizedRootGroup`）なので、ファイルの登録は要らないはず。ビルドで確かめる。
4. `project.pbxproj` の**アプリのターゲットの Debug と Release の両方**に、次の1行を足す。試験のターゲットには足さない。

       ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;

5. `render_icon.py` を `Scripts/task132/` に移す。置き場所から `Kumihimo/Resources/BraidSections` を読むので、直さずに動くはず。1回走らせ、`AppIcon.png` と画素で比べて同じ絵になることを確かめる（出力は `.build/task132/` へ。機械のちがいで数段の差が出るのは可。差を報告に書く）。必要なのは numpy・numba・scipy・Pillow。入れられなければ飛ばし、確かめていないと書く。

`AccentColor` など、ほかの色や画像の組は足さない。Icon Composer の `.icon` は今回は作らない。

## 3. 確かめ
- Debug と Release のビルドが通り、asset catalog の警告（大きさ・透明・見つからない画像）が出ない。
- できた `.app` に `Assets.car` があり、`Info.plist` に `CFBundleIcons`（iPad は `CFBundleIcons~ipad`）が入っている。
- **ホーム画面で見る。** iPhone 16 と iPad (A16)、iOS 27.2 のシミュレータ。前のアイコンが残って見えるときは、アプリを消して入れ直す。
  - ホーム画面の見た目を、標準・ダーク・クリア・色合い調整に替えて1枚ずつ。クリアと色合い調整は、明るい方と暗い方があれば両方。
  - 設定アプリの一覧と、Spotlight の検索結果（小さい大きさ）。
- **見る点**
  - 白い糸が、白い地に溶けずに見えるか（通常）。
  - iOS 26 以降は、1枚絵のアイコンを前景と地に分けてガラスの効果を付けることがある。糸の縁や影が変に切れたり、光ったりしていないか。
  - **ダークと色合い調整は、用意した2枚を外してシステムに作らせたものとも見比べる。** 作らせた方がきれいなら、両方の絵を添えて報告し、どちらにするかは作者に聞く。勝手に替えない。
- iOS 26.5 でも、標準とダークだけ見る。iOS 17 の見た目は、機体があれば見る。無ければ、確かめていないと書く。
- 試験: Swift は変えないので、新しい試験は足さない。ユニット（`-only-testing:KumihimoTests`）を最後に1回。
- 撮った絵は `.build/task132/` に置き、パスを報告に書く。

## 4. 文書
- `docs/README.md` の先頭の一覧に、Task 132 の項を1つ足す（アイコンの絵・色・画像の置き場所・描き直し方）。
- `docs/architecture.md` は、資源の置き場所を書いた節があれば1行だけ足す。

## 5. 報告
- 変えたファイル、ビルドの警告の有無、試験の件数と結果、撮った絵のパス。
- 上の「見る点」それぞれに、どう見えたか。とくにダークと色合い調整の見比べ。
- push と PR は、作者がホーム画面の絵を見て「よい」と言ってから。
