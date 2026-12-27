# Text drawn as graphics

Source: static sweep (`python -X utf8 tools/gfxsweep.py` -> `work/sweep/`), read at sheet resolution on 2026-12-26.
**Not yet seen in game**: the marker tour (phase 5) may add rows. Paths are under `data/`.

## Formats - verified by rendering

- `X_ncg.bin` / `X_ncl.bin` / `X_nsc.bin`: `"NCG\0"`, `u32` tile count, 4bpp 8x8 tiles; `"NCL\0"`, `u32` colour
  count, BGR555; `"NSC\0"`, `u32` entry count, `u8` width, `u8` height (tiles), 2 pad, `u16` map entries at 12.
- Nitro `NCGR/NCBR/NCER/NCLR`; many NCBR are linear: each OBJ's bytes at `tile * 32`, raster of the OBJ's width.
- `.pk` / `.NPK`: LZ10 packs of the members above. `.ntft/.ntfp`: 3D textures.

## Japanese to redraw

**Every row below is redrawn in English by `tools/gfx.py` at build time (2026-12-26).** Seen in game: base headers and
icons, start menu, setup headers and buttons, title logo, name entry, a mission card, the epilogue card. The other
pictures were checked as drawn (`work/gfx/en/`), not yet in game: phase 8 shoots each row.

| Group | Files | Text |
|---|---|---|
| Attract narration | `AdDemo/Text01-07_ncg.bin` | opening narration, 7 cards |
| Title logo | `title/title.msur.pk` | katakana subtitle under the English logo (drop it: official English exists, D5) |
| Title menu headers | `title/{startmenu,newgame,nextnewgame,loadgame,config}.msur.pk` | スタートメニュー, ニューゲーム, ネクストニューゲーム, ロードゲーム, コンフィグ |
| Base headers | `Base/{ArenaBG,CommandPostLowerBG,GoOutBG,MercenaryPostLowerBG,SaveAndLoadBG}*`, `Base/GoOut/sally.mspr.pk` | 闘技場, 司令部, 出撃機体選択, 傭兵詰所, 作戦の記録 |
| Base menu icons | `Base/Entrance/{arena,exit,hanger,hanger2,office,save-load,station}_icon.mspr.pk` | 闘技場, 基地を出る, 格納庫, 司令部, 作戦の記録, 傭兵詰所 |
| Arena placeholder | `Base/Arena/noimage.mspr.pk` | 機体表示不可 |
| Setup headers | `setup/BackGround/{atr-select,buyitem,buysetup,col-select,collection_bg_top,hanger,sellitem,sellparts_bg_top,sellsetup,setup_select,stocksetup,tradeitem}*_ncg.bin` | screen titles |
| Setup slot buttons | `setup/BackGround/setup_bg_ncg.bin` | 肩武器, 右腕, 左腕, 手武器, 胴, 脚, 背部, アイテム, 機体色, 属性防御 |
| Mission title cards | `bg/Mission01_Logo_ncg.bin`, `bg/mtittle_bg_01-60_ncg.bin` (name part; "Mission NN" is English) | mission names |
| In-game web page | `bg/mtittle_bg_48_ncg.bin`, `_61_ncg.bin` | ハフマン島基礎知識, side menu, small body text |
| Help screenshots | `bg/image0001-0015_ncg.bin` | Japanese setup/shop screens (redo from English screenshots) |
| Tutorial pictures | `bg/tutorial_bg_04,06,07_ncg.bin` | 移動, 攻撃, リンク攻撃, アイテム, 終了 |
| Name entry | `name/EntryCheck_ncg.bin`, `name/NameEntryEnv.NCGR` | 搭乗者名確認, コールサイン; 削除, 戻る, 決定, メンバー (the EntryCheck strip is typed in 16 px steps: px 0-95 before the name entry, px 64-95 alone after it. Cell lists, FF ends: overlay 14 021FAD38, 021FAD28, 021FAD7C (mission briefing); ours points the second at px 176-223, "Verified") |
| Result | `result/ResultBG_ncg.bin` | 結果報告 |
| Battle terrain | `slg/ge/GeInfoMsg.NCGR` | 地形効果, ノーマル, ホバー, タンク, タイヤ |
| Attack banners | `slg/global/{1stattack,2ndattack}.NCBR` | ファーストアタック, セカンドアタック |
| Portrait placeholders | `bustup/{Attacker,Commander,Missiler}.NPK` | アタッカー, コマンダー, ミサイラー |
| Ending scroll | `Ending/ed_text.msur.pk` | epilogue text |

Already English: GAME OVER, MISSION COMPLETE, PLAYER/ENEMY PHASE, LINK, credits, shop and select-screen icons.

## Not ruled out

- Do not render (6 files without a palette: `Common/ClearScreen`, `name/fon00-04` name-entry fonts;
  `Window/ClearScreen.msur.pk`).
- Look scrambled in the sweep (portraits, part icons, map tiles): `Character/*.NPK`, `LPartsForShop`,
  `Shop/LargeBodyParts`, `slg/map/ds`, `setup/Sprite`, `setup/SORT_LRXY_BUTTON`, `result/Value.NPK`,
  `slg/unit/UNIT_{S,T}`, `name/NameEntryCellWord`.
- `slg/global/StatusWindowFontO/T.ntft`, `StatusWindowLabel.ntft`: textures rendered at a wrong width.
- `PartsForSetup`, `battle/parts`: only one sheet of each looked at (part sprites, no text).

## Accepted: pixels changed outside a redraw

10 screens have fewer tiles than the English needs, so look-alike untouched cells share one (`gfx.Screen.merge`).
Colour only, no channel by more than 24; exact pixel count per screen in `OUTSIDE`, `tests/test_gfx.py` (D26).
