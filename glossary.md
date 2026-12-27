# Glossary - Front Mission 2089: Border of Madness

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
Every table row is enforced by `tools/batches.py check`: a line whose Japanese holds the JP form must hold one of the
EN forms (separated by `/`), any case. Speaker labels are separate: `tbl/speakers.tsv` (the build adds them).

## Rulings (options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (-san), after a name. Name order: Western (given name first).
- Romanisation: the Latin names in the ROM itself (`name:000-108`) with their misspellings corrected, else official
  English Front Mission names, else Hepburn without macrons. Barinden, Mail River, Larcus and Royd Clive are official;
  the other place names have no source and are plain romanisations.
- Credits: English.
- Abbreviations: full names and terms everywhere, prefer engine changes over shortening.

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...', ・・・ / … -> ..., ！？ -> !?, 【X】 (a menu name) -> "X", （） -> ( )
- 隊長 = Captain (address, and [v0]隊長 = Captain [v0]); 司令 = Commander; 副隊長 = vice-captain; 少尉 = Second Lieutenant;
  中佐 = Lieutenant Colonel; 少佐 = Major; 准将 = Brigadier General; 調査官 = Investigator; 曹長 = Sergeant Major.
- ヴァンツァー = wanzer, WAP = WAP: keep the original's choice of word in each line.
- 上層部 = the top brass (in formal briefings: high command); 正規軍 = the regular army; 傭兵 = mercenary (never "merc").
- 前隊 / 前の隊 = previous unit (say whose when the line allows it); 頭痛 = headache (always this word).
- 勝利条件 / 敗北条件 = "Victory condition:" / "Defeat condition:".

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ストーム / ストｰム | Storm | | hero's default name | |
| レイン | Rain | | F, second in command | |
| オッドアイ | Oddeye | | F, launcher and radar; the ROM writes one word | Odd Eye, Odd-Eye, OddEye |
| チャンプ | Champ | | M, striker | Chump |
| グレイ | Gray | | M, sniper | Grey |
| ヘパイスト | Hephaestus | | M, old supply driver; named for the god of the forge | Hepaist, Hephaistos |
| アイシャ | Aisha | | F, scientist | |
| ロマリアフ | Romaliav | | Aisha's surname | |
| ファルコン | Falcon | | M, base commander | |
| バギー | Buggy | | M, dies in slot 10 | Baggy |
| アルケミスト | Alchemist | | M | |
| ユウジ | Yuji | | M | |
| キノシタ | Kinoshita | | | |
| サーナ | Sirna | | F, Chariot's captain | Sana, Sarna, Serena |
| ライコフ / レイコブ | Raikov | | M, engineer | Rykov, Laycov, Lycov |
| グリフォン | Gryphon | | enemy squad leader | Griffon, Griffin |
| グリフォンアイ | Gryphon Eye | | his helicopter | |
| ギルモア | Gilmore | | Dr. | |
| ジョンストン | Johnston | | Rachel's crew | |
| ブラウン | Brown | | Dr. | |
| トマス | Thomas | | M | |
| ノーランド | Norland | | | |
| エレン | Ellen | | F | |
| タイラー | Tyler | | Ellen's surname | |
| ピーター | Peter | | M, mechanic | |
| マット | Matt | | M, operator | |
| ガブリエル | Gabriel | | M, operator | |
| スレッシュ | Thresh | | M, mechanic | |
| サム | Sam | | M | |
| ディーン | Dean | | M | |
| トーネード | Tornado | | M | |
| フェイスレス | Faceless | | M, Delta 1, later David | |
| デビット | David | | M | |
| ケイト | Kate | | Oddeye's real name | |
| 北条 | Hojo | | Kate S. Hojo | |
| スタン | Stan / stun | | Champ's real name; in battle text the stun state | |
| キマイラ | Chimera | | sex unknown: no he/she | |
| バーサーカー | Berserker | | sex unknown | |
| ウィザード | Wizard | | sex unknown | |
| ゴーレム | Golem | | F | |
| ダークナイト | Dark Knight | | M, later Roy | |
| オーガ | Ogre | | M | |
| モンク | Monk | | M, really Ox | |
| オックス | Ox | | Champ's rival | |
| マンティコア | Manticore | | sex unknown | |
| レイチェル | Rachel | | F, journalist | |
| パーキンス | Perkins | | | |
| ナイトメア | Nightmare | | M, sniper | |
| サラマンダー | Salamander | | | |
| ウコバク | Ukobach | | | |
| シャイターン | Shaitan | | | |
| イフリート | Ifrit | | | |
| ドラグーン | Dragoon | | M, was Lancer | |
| ランサー | Lancer | | M, Rain's old captain | |
| デーモン | Demon | | | |
| リッチ | Lich | | M, really Greg | Rich |
| グレッグ | Greg | | M | |
| ロイ | Roy | | M; not Royd | |
| ロイド・クライブ / ロイド | Royd | | official: Royd Clive | Lloyd |
| ヒュン | Hyun | | F | |
| バッカス | Bacchus | | M | |
| シャーマン | Shaman | | | |
| ネクロマンサー | Necromancer | | | |
| ドルイド | Druid | | | |
| ウィッチ | Witch | | F | |
| レイブン | Raven | | sex unknown | |
| ウインガー | Winger | | | |
| ヒナタ | Hinata | | | |
| バレット | Bullet | | the hero's name in BATS: "Bullet [v0]" | Barrett |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ハフマン | Huffman | | | |
| フリーダム市 | Freedom City | | | |
| フリーダム空港 | Freedom Airport | | | |
| メール河 | Mail River | | | Mael River |
| ゲートブリッジ | Gate Bridge | | | |
| ペセタ | Peseta | | | |
| グレイロック | Gray Rock | | | Grayrock, Grey Rock |
| ロクスタ砂漠 | Roxta Desert | | | |
| パルンタ砂漠 | Parunta Desert | | | |
| メナサ | Menasa | | | |
| ニューミルガン | New Milgan | | | |
| ウェイン | Wayne | | mountains | |
| ケイディンズ | Cadins | | jungle | |
| バリンデン | Barinden | | | |
| ジイラ | Giira | | a bar | |
| ラーカス | Larcus | | | |
| ラークバレー | Lark Valley | | | |
| スモレンスク | Smolensk | | | |
| ザーフトラ | Zaftra / Zaftran | | | |
| 傭兵詰所 | Mercenary Quarters / quarters | | base menu; 詰所 alone in talk: quarters | |
| 司令部 | Headquarters / HQ | | base menu | |
| 格納庫 | Hangar | | base menu | |
| 闘技場 | Colosseum | | the base's own ring: battle simulator | |
| アリーナ | Arena | | the public betting sport | |

## Organisations, machines, terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ヴァンツァー | wanzer | | | |
| サカタインダストリィ | Sakata Industries | | | |
| サカタ | Sakata | | | |
| ヴァンパイア | Vampire | | | |
| コードネーム | codename / code name | | write "codename" | code name |
| シングルミッション | solo mission | | | |
| ウェポンセイフティ | weapon safet | | "Weapon safeties off." | |
| ミスターキノシタ | Mr. Kinoshita | | | |
| ジョン | John | | | |
| オックスウォーリア | Ox Warrior | | Monk's ring name | |
| コウモリ | bat / bats | | | |
| タトゥ | tattoo | | | |
| レーション | ration | | | |
| クライアント | client | | | |
| ジャマー | jammer | | | |
| アキバ | Akihabara | | | |
| スピリタス | Spirytus | | the vodka | |
| トレースマシン | trace machine | | | |
| ナンバーズ | Numbers | | the Vampires' elite, X-01 to X-26 | |
| ヴァンパイアズ | Vampires | | the unit; ヴァンパイア = Vampire, the machine and its pilot | |
| 魔道士隊 / 魔道士部隊 | Mage Squad | | | |
| 黒色の部隊 / 黒い部隊 | black unit | | | |
| デルタ | Delta | | | |
| チャリオット | Chariot | | | |
| 内務調査 | internal investigation | | | |
| B組織 | B Organization | | | |
| B棟 | Building B | | | |
| 掃除屋 | Sweeper / Sweepers | | | |
| バイオジャマー | Bio-Jammer | | | Biojammer |
| パペットソルジャー | Puppet Soldier | | | |
| コアシステム | Core System | | | |
| スリングヘリ | sling helicopter | | | |
| キルハウス | kill house | | | |
| ハフマン危機 | Huffman Crisis | | | |
| 光学迷彩 | optical camouflage | | | |
| 脳筋 | meathead | | running gag about Champ | muscle-brain, musclehead |
| 感情軍団 | Emotional Corps | | | |
| ストライカー | Striker | | pilot class | |
| ランチャー | Launcher / rocket launcher | | pilot class or weapon | |
| アサルト | Assault | | pilot class | |
| スナイパー | sniper | | | |
| セットアップ | setup / set up | | hangar menu | |
| バックパック | backpack | | | |
| リンク攻撃 | Link Attack | | | |
| 狙撃 | snip | | snipe, sniper, sniping | |
| チャフ | chaff | | item | |

## Interface terms (fixed wording, not enforced)
- Colour attributes: 無属性 None, 耐炎熱属性 Fire-Resistant, 耐衝撃属性 Impact-Resistant, 耐貫通属性 Pierce-Resistant.
- Stats: Defense, HP, Hit, Weight, Power, Move, Attack, Range, Ammo; skills by distance: Fight, Short, Long; Agility. Part descriptions (two rows) write Def and Atk.
- The game's own small-font English stays as it is (AT, DF, Bullet, W/P, the captions under the set-up slots).
- リバーズゲートブリッジ = Rivers Gate Bridge (the full name of the Gate Bridge).
- 格闘 in talk = melee / hand-to-hand; 近距離 = close range; 遠距離 = long range.

## Decisions from earlier batches (use these wordings; not enforced)
- Menu names in talk: 所持品でセットアップ "Setup with Owned Parts", 購入してセットアップ "Buy and Setup", パーツの売却 "Sell Parts",
  装備していないパーツの売却 "Sell Unequipped Parts", パーツコレクション "Parts Collection", 属性防御選択 "Resistances", 機体色選択 "WAP Colors",
  基地を出る "Sortie", 作戦の記録 "Mission Log", アイテムの購入 "Buy Items", アイテムの売却 "Sell Items", アイテム交換 "Trade Items".
- O.C.U.陸防軍 O.C.U. Ground Defense Force; 第18傭兵部隊基地 18th Mercenary Unit Base; 機械化師団 Mechanized Division.
- 偵察部隊 recon unit; 補給部隊 supply unit; 輸送部隊 transport unit; 輸送車輌 transports; 指揮車 command car; 回収ヘリ pickup helicopter;
  レコンヘリ / 偵察ヘリ recon helicopter; ミサイル装甲車輌 armored missile carrier; 緩衝地帯 buffer zone; 残党 remnants.
- 演習 exercise; 実弾演習 live-ammo exercise; 模擬戦 mock battle; 仮想敵 mock enemy; 補佐 aide; 副官 second in command; 下士官 junior officers.
- はぐれ狩り hunting down strays; エレクトロニカルタウン Electronical Town ([v0]'s mistake) / 電気街 Electric Town; 着ぐるみ character costume.
- Weapons as the parts list writes them, in capitals: RAPTOR, GRAVE, DESTROYERS, K-SABER; kind in words: "RAPTOR machine gun".
- 大型WAP / 大型機 heavy WAP / heavy machine; 大型機動兵器 heavy mobile weapon; 特殊機 special unit; 試作機 prototype.
- 了解 closing a briefing: "Mission understood. Moving out." 健闘を祈る "Good luck."
