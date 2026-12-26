# Synopsis - Front Mission 2089: Border of Madness

Slot NN = `station_NN` (talk at the base) + `tactics_NN` (battle). Entry ids like `s47:079` / `t47:079` mean station / tactics.
Spellings in the slot sections are first proposals: `glossary.md` wins.

# Overview (late reveals included: don't leak them)

Huffman Island, 2089, a year before the Second Huffman Conflict; O.C.U. against U.S.N. The hero ([v0], default Storm) wakes to a
new life as a mercenary at an O.C.U. base, with headaches, a bat tattoo and the belief that he wiped out his own unit.
- 01-03 training; Rain is his aide, then Oddeye and Champ join. 04-15 (routes 04/05 or 06/07; 12/13 or 14/15): pilots go
  missing, a black unit hunts them. Buggy dies (10). Gray joins (11). Alchemist, taken in at 08, is a spy; he dies (17).
- 18-26: the black unit's elite, the Numbers (X-nn codenames after monsters), fight the squad one by one.
- 27-29 (Arena, Champ and his rival Ox / Monk) or 30-32 (journalist Rachel). 33 joins them.
- 33-36: Faceless of the special unit Delta is David, Oddeye's (Kate's) lost lover; captured, she grieves.
- 37-47: war on the Vampires, Sakata's private army under Lich. Hephaestus joins. Dark Knight is the informant, then
  investigator Roy. Rain's old captain Lancer is the enemy Dragoon and dies saving her (43). In 47: Lich is Greg, the hero's
  comrade from the test unit BATS; the memory of killing it was planted; the Vampire pilot is David; Hephaestus dies.
- 49-54: the squad works for Roy's C.I.S.U.; they save the scientist Aisha. B Organization turns brains into machine parts.
- 55-59: Raven (last Number), Falcon found dead, Rachel murdered, the Larcus Incident and the outbreak of war. 60: three years on.

# Rulings
- 48 is an unused draft that contradicts the story: translate it plainly, take no facts from it.
- バレット[v0] = "Bullet [v0]", only Lich / BATS people say it. The unit is BATS; the tattoo is a "bat" tattoo in every line.
- 脳筋 = "meathead" everywhere. Germ joke in t57:004-009 (脳筋 / バイ菌 share キン): pair "meathead" with "pinhead" for Gray, "us -heads
  should stick together".
- "The black unit" until the name Vampires appears (38). The Numbers: "the Numbers".
- Gray Rock (place) and Gray (pilot) are unrelated. Roy is not Royd (Clive).
- 素材 (people, said by the enemy) = "material". 適合 / 適応 = "compatible". 頭痛 = "headache".
- 消される / 消せ (47, 49, 55, 58) = "erased" / "Erase them."
- "Lancer" (person) vs "Launcher" (class).
- "The words I couldn't say" = "Welcome back" (36, 47). Oddeye's set speech: "My eyes are odd..." (37, 33, 47).
- 戦闘マシーン = "fighting machine" (38, 45, 47). 長生きの秘訣 = "the secret to a long life".
- 指きり (firing) = "tapping the trigger". おごり = "on me" / "you're buying".

# Slots


IDs: `st04:019` = station_04 entry 019, `ta10:045` = tactics_10 entry 045. "Later:" = checked by grep in slots 16-60, not in this block.
In every tactics file the last entries are alternative endings (clean win / delayed or failed), not one conversation.
In every station file, `(...)` lines of [v0], the mechanics Peter / Matt / Gabriel, and one-line repeats are optional talk.

Route map (same mission number = alternatives):
- M-04: slot 04 (raid the supply/recon unit) OR slot 06 (solo sniping). Falcon offers both; the player picks (st04:046-053).
- M-05: slot 05 (convoy chase) OR slot 07 (cut the supply line).
- M-10: slot 12 (defend the bridge) OR slot 14 (tank hunt). Falcon offers both (st12:077-085).
- M-11: slot 13 (Scrap Iron Valley) OR slot 15 (destroy hidden supplies).
- Pairs share almost all station talk (`= same as`). Which M-05/M-11 slot follows which choice is not visible in the text.
- 01, 02, 03, 08, 09, 10, 11 are common to every route.

## 00 - Common text: tutorial and last words
scripts: common.json dead.json
common 000-029: menu choices of the help desk. common 030-080: Yuji Kinoshita, the maintenance man, explains facilities, hangar, combat, items, link attacks and setup.
Lines 048-063 are one continuous link-attack lesson with two wanzers called A and B; 066-080 one hangar lesson. Panel names in the text (SHOP, SELL, STOCK, TRADE, Sort, Back, OK) must match the on-screen graphics.
031/032 are repeat greetings; 064 "of course, a veteran like you" answers "nothing in particular / understood".
dead 000-024: one random line when that pilot is shot down: 000-004 [v0], 005-009 Rain, 010-014 Champ, 015-019 Odd Eye, 020-024 Gray. They bail out, they do not die.

## 01 - Live Combat Training 1
scripts: station_01.json tactics_01.json
Opening narration st01:038-040: O.C.U., early summer 2089, 18th mercenary base.
[v0] arrived half a day ago. Rain introduces herself as his aide; aides exist to stop mercenaries deserting (004). She sends him to Commander Falcon and explains the controls (014, 016: tutorial text in her voice).
Falcon wants to see his skill: live-ammo exercise in the "kill house", destroy every target wanzer (025-037).
Battle: Rain protests that four at once is reckless, Falcon says four may not be enough "if the report is right" (ta01:008-009). She starts teaching him; he finishes her sentence and asks if she is reading the manual (018-020). Easy win; Falcon pays him because mercenaries buy their own parts.

## 02 - Live Combat Training 2
scripts: station_02.json tactics_02.json
Ruling: the objective (ta02:007) says "Shoot down all enemies or reach Point B" because that is what the game checks: trainees with both arms broken do not count, destroyed ones do (D20). Falcon only asks for restraint: the way to win without destroying anyone is Point B.
Rain asks about his past units; he refuses: mercenaries do not reveal past jobs (005). She asks what keeps a man alive: choice "Luck." (000 -> 008-011) or "Rules." (001 -> 012-013).
Hangar opens. Falcon asks him to give a lesson to newly arrived regular-army NCOs/officers: disable them without destroying the bodies on the way to Point B (028-036).
Battle: Second Lieutenant Rick is arrogant ("mere mercenaries", "this counts for my promotion", ta02:004). [v0] beats Assault, Launcher and Striker while lecturing on each class (010-020). Falcon orders Rick to report to HQ (023).
Callbacks: st03:025-026 (the lieutenant is sent home for retraining); Peter complains [v0] wears out the joints (st02:022, st05:067).

## 03 - Live Combat Training 3
scripts: station_03.json tactics_03.json
Rain: the base had 8 wanzer pilots; days ago only she and Buggy came back, 6 including the captain are missing (002-011). Plot seed.
Sirna of Chariot Squad comes to scout an Assault (017-024). Falcon makes [v0] squad captain over his objection "I have a defect... make Rain captain" (031-035); she becomes vice-captain.
Battle: four recruits against [v0]: Champ, Odd Eye, Tornado and one unnamed. Odd Eye calls Tornado "Mr. Assault" because she does not know his name (004). [v0] critiques each one after beating them (010-022).

## 04 - Raid on the Recon Unit (M-04, route A)
scripts: station_04.json tactics_04.json
Squad forms. Champ snores in the ready room (006, 044); Rain says he is a famous fighter, [v0] has never heard of him (008-009; running joke, pays off in slot 12).
Odd Eye introduces herself: her codename is her real heterochromia, silver and blue; [v0] thinks it is a fashion, Rain is mortified (013-027). Tornado has been hired by Chariot; Odd Eye calls him "Unit 4" (032-042).
Falcon offers two missions (054-083). 056-066 = raid; 068-076 = sniping; 067 is a lead-in fragment that runs into the next text.
Battle: trucks and jeeps must not reach Point B. Win 010-015 (Rain: a bigger operation may be coming), fail 016-019.

## 05 - Convoy Chase (M-05, route A)
scripts: station_05.json tactics_05.json
Rain: some missions limit the number of pilots. Champ does sit-ups in the ready room (009-018). Odd Eye loves wanzers as "robots": choice "Robots?" (000 -> 027-038, suit / "person inside" joke) or "I don't think so." (001 -> 039-045, they talk past each other).
Ellen Tyler visits: works with the regular army, uses her real name, taught Rain, wanted her but "Lancer" took her first (051-065). Her job is to inspect the border bases, so Falcon is being graded.
Falcon: burn a convoy in the Locusta Desert (070-076).
Hidden speakers st05:077-081: a boss and a subordinate ask about the two survivors of "that mercenary squad" (Buggy in hospital, Rain at base) and decide to send a "Number" who is good at infiltration (= Alchemist, slot 08).
Battle: wanzers hidden in the containers (015-020). 018-021 = trucks destroyed first; 022-024 = otherwise, Champ grumbles at the "good" intelligence.

## 06 - Sniping Operation (M-04, route B)
scripts: station_06.json tactics_06.json
Station talk = slot 04 except 016, 045, 048-049 (Yes/No) and 065.
Battle: [v0] alone, posing as an unidentified machine, snipes the command car of a survey mission. 005-006 hit, 007 miss. It was a trap (010-011); Rain guides the pickup helicopter and pleads with the pilot.
Endings: 016-022 helicopter leaves by order, [v0] prepares to be captured and cuts the line; 023-027 Rain flies in person and lifts him out. 028-037 turn countdown.

## 07 - Cutting the Supply Line (M-05, route B)
scripts: station_07.json tactics_07.json
Station talk = slot 05 except: 002-007 (Rain on pilots' aptitudes: Champ = melee, Odd Eye = long range), 069 and the briefing 070-076 (Grey Rock mountains, big supply unit). It has no hidden-speaker scene.
Battle: hit the command car first; three wanzers are hidden in containers (002-004). 008-013 = enemy wanzers get out. Win 017-022 (Odd Eye: fighting is like a puzzle); fail 023-026.

## 08 - Weapons Factory Defense (M-06)
scripts: station_08.json tactics_08.json
Rain introduces Buggy (old squadmate, back from hospital) and Alchemist (top score in the exercise, tied with [v0]). Buggy asks if "that headache" is gone (003-004; plot seed).
Champ drank "special protein" left out of the fridge and has to run (012-023). Odd Eye and [v0] on Akihabara, first time they agree (024-033).
[v0] senses a special-forces air in Alchemist; he deflects smoothly: he is lying (045-050).
Battle: protect containers from helicopters, then ground units; Buggy and Alchemist support in missile carriers. Win 017-022: drinks; Buggy reveals Rain was the old squad's heaviest drinker. Poor result 023-027.

## 09 - The Hunt (M-07)
scripts: station_09.json tactics_09.json
[v0] had a violent headache in the night; he has had them for about two years (003-005). Champ eats steak for breakfast, Odd Eye was up all night in an online clan final (011-030). Buggy is back to wanzer rehab; Alchemist keeps to himself (036).
Alchemist reminds [v0] of his former unit, and remembering it brings on the headache (040-041).
Rain asks Ellen about the missing mercenaries: the regulars do not investigate, and Ellen was ordered to stay away from it (043-057). Rain loses her temper, [v0] overhears.
Mission: capture three deserters in the Wayne mountains (061-071).
Hidden speakers 072-081: spy X-26 (= Alchemist) reports to his boss. "Two survivors" = Rain and Buggy, "the sharp one" = [v0], who has a bat-wing tattoo. The boss is shocked and in 081 thinks "Barrett [v0]... he cannot have come back". 081 is thought, not spoken.
Battle: nobody likes it; Champ and Odd Eye go so that others will not simply kill the runaways (000-007). All surrender and will be deported (019-023).

## 10 - Suspicion (M-08)
scripts: station_10.json tactics_10.json
Buggy went on an easy solo mission and is overdue (004-013). Odd Eye: rather die fighting than be hunted by your own side; [v0]: a mercenary does not choose how he dies; she decides to live for films (014-026).
Falcon: the missing pilot is Buggy, bring him back before he is declared a deserter or spy (031-045). Alchemist is "on another solo mission".
Battle: empty wanzer, blood on the seat, footprints, and tracks of an unknown wanzer (009-013). Gryphon and his scout Gryphon Eye hunt the squad with orders to capture unharmed (015-017).
Two endings. A (Gryphon Eye shot down, 020-024 then 028-044): Buggy is found alive, tells of a pitch-black wanzer, asks Rain to send his money to his mother, dies. B (scout escaped, 026-027 then 045-049): he is found dead, beaten beyond recognition, shot in the head at close range: tortured. Tone: no jokes.

## 11 - Urban Assault (M-09)
scripts: station_11.json tactics_11.json
At the bar Rain drinks Spirytus, sober as ever; Odd Eye tried to keep up to cheer her and is drunk (006-018, slurred). [v0] takes a gulp and chokes. Rain is now the only survivor of her squad (021). Odd Eye wakes confused (025), next day hung over (033-034).
Mission with the regular army: Delta (special forces) seizes a VIP in the Pacific Huffman Hotel, Freedom City; the squad draws off armed guerrillas and may fire only when fired upon (038-050). Gray joins (ex special forces sniper).
Scene 053-056: Gryphon reports to the masked boss; the target he lost and who died is Buggy, "the last one" is Rain; the boss is now sure it is "Barrett [v0]" and is amused.
Battle: Delta 1 = Faceless. Odd Eye is distracted: his voice (003, 005, 013). Mutual respect between Faceless and [v0] (028-033). The squad's helicopter is destroyed, they break out to a new Point C (035-053), joking about a welcome party for "the rookie" Gray.

## 12 - Battle for the Mail River Bridge (M-10, route A)
scripts: station_12.json tactics_12.json
Champ wants more Strikers; Odd Eye calls him muscle-brained (003-015). Odd Eye asks machine guns or shotguns: choices 000/001/002 -> 021-024 / 025-028 / 029-037 ("tool" misunderstanding).
Champ learns that [v0] really does not know him and slinks off (040-047); Odd Eye thinks he was a pro wrestler; Rain: three-year champion of stand-up mixed martial arts (050). Odd Eye is a world-ranked FPS player (052-059). Gray is a Champ fan (063-071).
Briefing 085-107: both missions. Battle: helicopters are a decoy, hover wanzers attack from the river (010-014). Win 015-019, trucks lost 020-024.

## 13 - Fierce Battle in the Valley (M-11, route A)
scripts: station_13.json tactics_13.json
Rain asks what happens to missions not chosen; [v0] on mercenary freedom and self-funding (000-011). The squad watches Champ's triple-crown fight against Ox (013-033); Odd Eye shouts wrestling moves, [v0] mutters "armbar", Rain asks whether he is getting fired up.
Odd Eye will check [v0]'s computer because Rain's broke (035-044). Gray asks about the unit emblem on [v0]'s right arm; [v0] admits a short-lived, disbanded special unit; Gray needs money "for a reason" (046-059; later: his sister is in a coma, st32).
Peter and Matt: an unknown wanzer seen near the border (064-065; leads to slot 16).
Mission: support allies in the "Valley of Scrap Iron". Battle: three waves; supply truck. Endings 020-026 (clean) and 027-033 (hard-won).

## 14 - Tank Hunt (M-10, route B)
scripts: station_14.json tactics_14.json
Station talk = slot 12 with small differences: 005 (Gray is "gunner", not sniper), 014, 043 ("some sport", not "martial art"), 050, 074, 079/081 (full choice text), 087 (Rivers Gate Bridge links New Milgan port with friendly territory), 095, 096 (East Peseta, not north Menasa), 100/107 (12 turns, enemy reserves).
Battle: hit the command car, enemies panic (009-011). Win 014-021: Champ wants to drink with Gray, then "in Rain's room"; Rain: "...Don't come." (020, flat). Hard-won 022-026.

## 15 - Destroying the Supplies (M-11, route B)
scripts: station_15.json tactics_15.json
Station talk = slot 13 except the briefing 066-076: enemy supplies hidden in a private company's factory; covert, about 5 turns, enter from the north.
Battle: night raid; Champ dislikes sneaking, "muscle-brain" jokes again (000-009). Guards A and B take them for another company's agents "at this critical time" (015-017). Win 021-024, hard-won 025-027.


Ids: `S16:004` = station_16 entry 004, `T16:004` = tactics_16 entry 004. "Hero" = `[v0]`.
Facts marked (later) come from slots after 30: keep the line consistent with them, never reveal them early.

Route: 16-26 are common to every playthrough. In slot 27/30 the player picks one of two M-23 missions:
- Route A: 27 (Arena bomb threat) -> 28 (Champ) -> 29 (Heavy wanzer pack).
- Route B: 30 (Journalist) -> 31 -> 32.
- Both join again at slot 33. Champ's friend Ox dies only on route A; Rachel is a character of route B (30-32).
station_27 and station_30 are near copies of one another (same base talk, same mission menu).

Layout of every station file: opening talk; short single lines = what a person says when spoken to AGAIN; then
"mission understood" lines after the briefing; hero's thoughts in brackets; optional staff (Peter/Thresh, Matt, Gabriel);
Falcon's briefing; Falcon's last line = the briefing repeated in short. Only the opening talk and briefing are real scenes.

## 16 - M-12 New Model
scripts: station_16.json tactics_16.json
- S16:000-010 Rain and Gray say Alchemist is looking for the hero and asking about "the previous unit". Gray guesses he is ex-special forces.
- S16:011-024 Alchemist confesses to the hero he is ex-special forces, and asks which unit the hero's emblem (tattoo) belongs to. He is fishing: he is a spy (slot 17). Rain interrupts before the hero answers.
- S16:025-026 (optional) Peter and Matt: Alchemist has been asking everybody about the hero's old unit and about new-part deliveries.
- S16:027-035 Falcon: guard the transports unloading new friendly wanzer parts at Dock 16; armed guerrillas want them; an unidentified heavy wanzer has been seen.
- T16:000-015 convoy loads, guerrillas come from the west, reinforcements.
- T16:016 ??? = pilot of the black heavy wanzer. It calls the guerrillas a "training target" and collects combat data on them; "that mercenary unit" = the hero's. Probably Chimera (S19-20). First sight of the "Numbers".
- T16:022 and T16:036 = two versions of ???'s retreat. T16:023-032 = all enemies beaten, T16:033-041 = trucks got out, T16:042-043 = failure.
- T16:029-032 Oddeye recorded the fight and will "edit it so it is easy to watch": set-up for the joke in S20.

## 17 - M-13 Arresting a Spy
scripts: station_17.json tactics_17.json
- S17:000-010 the hero finds an empty base and overhears Alchemist ending a radio report. At S17:008 "No, it's nothing... / I see you saw through me" he drops the polite act: polite before, blunt and mocking after.
- S17:011-014 the hero out-draws and shoots him (fast draw). S17:014-015 Alchemist sets off a planted bomb and escapes, wounded.
- S17:016-026 Falcon: the spy stole one of the hero squad's wanzers. The hero names Alchemist. Capture him, kill if you must.
- T17:000-009 all squad wanzers but the hero's are sabotaged and the hangar door is jammed. Champ says he punched Alchemist, who was "trying to hug Rain"; Gray guesses he wanted a hostage. Champ asks 5 turns to break the door, Rain says 3. T17:016-020 door broken, hero goes out.
- T17:012-015 Alchemist reports to Griffon Eye: capture of the target failed. (The target = Rain, survivor of the previous unit.)
- T17:026-038 the true ending: Alchemist cornered, asks Griffon Eye to missile his own position, then fakes surrender at T17:033 ("my hatch won't open") to hold the hero there. Rain's warning saves the hero. Alchemist dies.
- T17:023-025 and T17:039-041 = he reaches the gate and gets away: defeat.

## 18 - M-14 Crash Site Survey
scripts: station_18.json tactics_18.json
- S18:000-019 squad talk. Champ had no clue about the spy, he just hit a man grabbing Rain. S18:011 Alchemist told Rain in the hangar "your former captain is alive" (true: Lancer, later). S18:016 Rain tells how the previous unit vanished: she and Buggy had a violent headache at the same moment, Captain Lancer ordered them out, the rest never came back.
- S18:028-033 the hero has headaches too; says he got his old unit wiped out by a wrong decision, and trying to remember brings them on. He says it has nothing to do with Rain's case. (Later: false memory, and it is connected.)
- S18:035-048 Ellen asks about the spy. The hero suspects he was after his secret special unit. She could learn nothing on the missing mercenaries.
- S18:049-050 Peter was up all night repairing the wanzers; Matt on Alchemist.
- S18:051-057 Falcon: a transport helicopter of a company said to back the enemy crashed in the Wayne mountains; recover the cargo before the enemy does.
- T18:017-022 (and T18:027) cargo has a medical maker's emblem; inside are what look like animal spinal cords. T18:021 the hero recognises Sakata and orders everyone to forget it.

## 19 - M-15 Intrusion
scripts: station_19.json tactics_19.json
- S19:000-021 about the cargo. Gray: Sakata Industries emblem. Oddeye: androids? alien technology? Hero, straight-faced: he can't rule out being silenced for it. Oddeye hears that as "so alien technology is real!?". Rain: "she drifts off topic sometimes", Oddeye: "Rain-san just said something mean".
- S19:029 hero worries that Oddeye and Champ still think like civilians.
- S19:031-032 Gabriel stays in his room, something about a "clan" (online-game clan; he plays against Oddeye's, see S29:028).
- S19:033-039 Falcon: mop up beaten enemy remnants in the Cadins jungle; other units vanished there.
- T19:003-008 Champ warns of "bandits"; Oddeye keeps the word as a running joke (T19:016, T19:022). T19:014-015, T19:019 who buys the drinks, Champ or Gray (callback in S/T29).
- T19:012-021 the easy fight ends, then three black machines come: the heavy one from slot 16 plus two unknown.
- T19:023-032 first named Numbers: Chimera, Wizard, Berserker. Lich lured the squad there. Orders: capture the target; today only data.
- T19:027-042 = retreat variants, by which of the three is damaged; same exchange repeated.

## 20 - M-16 Desert Ambush
scripts: station_20.json tactics_20.json
- S20:000-026 comedy: Oddeye turned the combat record into a Hollywood film (beams, lightning, hundreds of missiles, end credits). Rain and Gray appalled; the hero, deadpan, says it was good and takes both versions. S20:021 "he" with too much time on his hands = Falcon. S20:041 "give the brass whichever they like".
- S20:036-038 Peter loves new wanzers; Matt puzzled; Gabriel wants to see Oddeye's film.
- S20:039-050 Falcon: ambush the unknown black unit while it resupplies in the Roxta desert. Wreck the "mechanic type" (Wizard) and the enemy cannot repair.
- S20:051-056 cutaway: Berserker reports to Lich. He plans to hit the base next. "The client" is losing patience.
- T20:000-009 orders. T20:012-017 enemy talk: Golem (woman) appears, Chimera is under repair and can only be a gun battery.
- T20:018-021 retreat lines for each. T20:025-032 Wizard's ejection fails; Golem wants to help, Berserker forbids it, Wizard says a calm goodbye ("see you" / "see you, Wizard"). (Later T47:031: Lich rigs Numbers' machines with explosives.)

## 21 - M-17 Mercenary Base Defense
scripts: station_21.json tactics_21.json
- Four optional talks at the shooting range, any order: S21:000-020 Rain asks for pistol lessons; S21:022-033 Champ trusts only his fists, and is told "don't worry, I'll go easy on you"; S21:035-053 Oddeye shows a tuned vintage M1911, the hero a custom .357 revolver; S21:055-066 Gray was a special-forces sniper and covets Oddeye's gun.
- S21:071-083 Falcon: the unknown unit is neither O.C.U. nor U.S.N. Missiles hit during the briefing. S21:081-082 only the squad's own hangar is unharmed; the hero sees a purpose in it but there is no time.
- T21:000-011 the squad sees it as a declaration of war, and blames Alchemist's leaks.
- T21:014-023 enemy: they spared Hangar B on purpose, to draw out the target. Golem wants revenge for Wizard; Chimera needs money for (artificial) body; Golem plans to see her younger brother in Europe and has bought the souvenir (death flag, play it straight).
- T21:026-031 all three die with respect for the squad; T21:032 blast wave. T21:037 Rain: we have stepped into something mercenaries should not.

## 22 - M-18 Repair Work
scripts: station_22.json tactics_22.json
- S22:000-026 clearing rubble. Oddeye would sleep in her wanzer, eat rations and drive it to a beach hut for a shower. Everybody wants something from Falcon: pay, parts, leave.
- S22:031-041 Ellen's border investigation has been cancelled, "a job for the regular army". Oddeye starts to dislike the army.
- S22:042 (optional, but later talk relies on it) Matt: PETER IS DEAD, direct missile hit, no body. S22:043 Yuji is on leave.
- S22:044-055 Falcon: enemy mercenaries attack while the base is weak; heavy wanzers run dry after about 10 turns: hold that long. S22:054 Falcon commands in person.
- S22:057 ??? = Lich (cutaway): Berserker's team, the top of the Numbers, has failed; "Bullet [v0], still in my way".
- T22:000-007, T22:012-018 each member claims somebody else asked for the bonus / better food / leave; Falcon cornered into "I will do my best".
- T22:019-028 turn counter.

## 23 - M-19 New Weapon Test 1
scripts: station_23.json tactics_23.json
- S23:000-012 the squad is on leave. Rain hesitates to go home: a military family that dislikes her mercenary work, and a marriage interview. Hero: live for your parents or for the way you believe in, you decide.
- S23:013 Thresh introduces himself as Peter's replacement. S23:014 Matt's joke: Thresh and Peter look alike because of the same overalls (same sprite).
- S23:016-022 Falcon: a sponsor company wants a test pilot for a melee weapon, at the kill house.
- T23 Rykov runs the test; his asides in brackets (T23:008, T23:012): this is no ordinary pilot.

## 24 - M-20 New Weapon Test 2
scripts: station_24.json tactics_24.json
- S24:000-001 player choice: Oden / Ramen. S24:002-008 Oddeye is back early from Tokyo with canned food from Akihabara. S24:008-010 = oden picked, S24:011-013 = ramen picked. The can is close to its best-before date.
- S24:014-020 she envies the hero's weapon test; he will recommend her.
- S24:023-033 Rykov admires Captain Sana of the Chariot squad and asks whether she is the hero's type. Hero: no men or women on a battlefield, only comrades.
- S24:034 Thresh was Peter's best friend and hands over the weapon Peter was improving for the hero.
- S24:035-037 Falcon tastes the can: "not bad... better if warmed up". Must fit both oden and ramen: say "it" / "can".
- S24:037-044 Falcon: test a backpack in simulated combat, two people, hero plus a Launcher (Oddeye).
- T24:015-019 fast result: Oddeye gets spare parts. T24:020-026 slow result: Rykov says the parts "seem to be broken", she asks for the junk.

## 25 - M-21 Through the Sandstorm
scripts: station_25.json tactics_25.json
Ruling: "katana" and "sword" stay lowercase in talk (ta25:011, 031-032, 037-038); capitals are for part names in menus.
- S25:000-005 Rain brings tea from home. S25:006-015 Champ's Malaysian sunburn nobody can see.
- S25:016-027 Oddeye asks about the hero's tattoo (dagger, bat wings, "BATS"). He was a test pilot in a secret special-duty test organisation, now disbanded.
- S25:027-041 Oddeye tells her past while Rain (rule-minded) is away: police, wanted to shoot and shout "Suspect secured!", was put in traffic, moved to the Japanese defense force as radar operator; 16 languages. Gray: isn't she actually amazing?
- S25:047-048 hero's thoughts: head wants to forget, body carries the emblem; the company of others helps.
- S25:050-059 Thomas Norland, caught by Champ taking food from the storehouse, claims to be a lieutenant of the 1st Army with Falcon's key. HE IS LYING / A CHANCER (later S37:043-053: same trick with weapons, a colleague recognises him). Write it so it is plausible now and funny in hindsight. Champ turns into comic over-polite speech, S25:054.
- S25:060-070 Falcon: destroy the anti-air group that robs transports, at an abandoned mine works in the Parunta desert.
- T25:010-016 a lone black wanzer with a KATANA comes in; it attacks the same target. It is Dark Knight. T25:016 he judges the squad. Champ and Oddeye make it a contest.
- T25:024-027 he leaves; T25:028-033 and T25:034-039 = two versions of the end.

## 26 - M-22 Arena Guard
scripts: station_26.json tactics_26.json
- Optional lunch talks: S26:000-007 Rain offers to cook; S26:008-015 Champ's meat; S26:017-030 Oddeye and the hero on MRE types (cocoa, beans, noodles like Tokyo ramen); S26:032-045 Gray calls Rain scary and she overhears.
- S26:047-049 Thresh thinks a war is coming (grows each slot); Matt: he changed after Peter died.
- S26:050-058 Falcon: somebody hunts Arena-entry wanzers; find them.
- T26:008 Ogre has shot down two; the squad steps in. T26:016-018 he calls for help, Dark Knight comes.
- T26:021-027 Dark Knight orders him back twice; Ogre disobeys, he must "capture an Arena pilot". T26:033-036 Ogre dies begging; Dark Knight gives no help.
- Bracketed lines T26:021, 027, 036, 043 are Dark Knight's thoughts. (Later: he is an undercover investigator: his coldness to Ogre and "a coincidence this time" have a second meaning.)

## 27 - M-23 Arena Bomb Threat (route A)
scripts: station_27.json tactics_27.json
- Optional talks on the base's own battle simulator and the public Arena: S27:000-005 Rain, S27:008-013 Champ (will enter the Arena: leads to 28), S27:016-020 Oddeye (specialised or all-round setup), S27:023-030 Gray.
- S27:032-034 Thresh on stockpiles; Matt; Gabriel got no souvenir from Oddeye.
- S27:035-044 menu labels: "Stop the Arena bombing" / "Rescue the journalists" / accept / hear the other one.
- S27:045-069 Falcon offers both. 046-055 = Arena; 057-064 = journalists; 056, 065 = "what is the other mission?"; 066 = repeat. Another team takes the one not chosen. S27:049, S27:064 hero is dry: "a clean group, they said", "the media is the strongest weapon".
- T27:000-010 five old wanzers; containers are time bombs; protect the disposal vehicle. T27:019-021 a lost vehicle costs money.
- T27:022-024 bombs all defused, T27:025-026 enemies beaten, T27:027-029 time ran out: defeat.
- T27:030-044 turn counter (reused in slot 47).

## 28 - M-24 Champ (route A)
scripts: station_28.json tactics_28.json
- S28:000-015 the squad cheers Champ's Arena entry. Oddeye: be a REAL champion; "fighting champion is only the human level".
- S28:017-019 Thresh sure of war, Matt, Gabriel fed up with him.
- S28:020-029 Falcon: Champ went missing after his match, wanzer and all. Follow his tracker signal.
- T28:000-009 cutaway: Monk (black unit) has caught Champ. Monk = Ox Warrior, Champ's old rival, and calls him STAN (real name). He blames Champ for quitting and killing the business.
- T28:012-021 squad arrives; Champ asks to settle it alone; Monk sends hired Arena wanzers at the others.
- T28:022-033 = Champ wins; T28:034-051 = Champ loses. Both: Champ invites him to join; Ox accepts ("bargain price").
- T28:052-059 Manticore (X-17), who was told to wait, shoots Monk (X-12) as a traitor and calls Champ unfit "material".
- T28:066-089 Ox dies in Champ's presence. T28:076 "have you seen... my body from the belly down?" is grim, not a joke. He gives Champ the Destroyer knuckle in place of a champion belt.

## 29 - M-25 Pack of Heavy Wanzers (route A)
scripts: station_29.json tactics_29.json
- S29:000-005 Champ is drinking alone.
- S29:006-024 Champ's confession to the hero: trained with Ox from the start; loans from the underworld to save the dying sport; was told to throw a match, could not, and put the boss's idiot son in hospital; fled to Huffman; pays back a benefactor from his pay. Hero: remembering is all we can do for the dead; tell this at his grave.
- S29:026-028 Thresh: "I'll be gone without trace like Peter". Gabriel: Oddeye is hardly online lately.
- S29:029-037 Falcon: Manticore's heavy machine was found in the desert, joining more heavies.
- T29:000-012 Champ says he will do his job properly; Gray proposes a beach day.
- T29:016-021 Manticore destroyed at once, T29:022-025 it holds out: two variants, six heavies come in both.
- T29:027-043 comedy end: Oddeye takes Rain and the hero swimsuit shopping ("sexy or cute?"), Champ begs to come and is refused; callback to who buys the drinks (T29:031 vs T19:015).

## 30 - M-23 Journalist (route B)
scripts: station_30.json tactics_30.json
- station_30 = station_27 again. Own text only at S30:019, 024, 032, 033, 037, 038, 046, 049, 064, 067, 068: small wording changes. Reuse the station_27 English and change as little. S30:064/068 "information is the strongest weapon" (station_27 says "the media").
- T30:000-003 Rachel and Johnston flee from three armoured cars whose crews ignore the press marking.
- T30:004-012 the squad covers them. T30:008 Gray thinks she looks like somebody he knows (later: somebody he failed to save); T30:009 Rain: a famous TV journalist.
- T30:016-023 the press car takes an anti-wanzer shell and all are thought dead. T30:021 "I failed to protect someone AGAIN". Gray goes berserk and charges; the others follow. Usually calm: this is a break in his voice.
- T30:019-020 the "guerrillas" are too well armed and drilled: real soldiers in disguise.
- T30:028-042 survivors: Rachel, Johnston (hit in one lung, jokes "I've got another one"), driver badly hurt. The car was armoured. Sling helicopter in 5 minutes.

How a station file is laid out: group conversation(s) first, then short lines each person says when talked to again or once
the sortie is accepted, then the base staff (Thresh / Matt / Gabriel, later Sam / Dean), then the command-room briefing with
Falcon. The last Falcon entry is usually a repeat of the briefing for a second talk. "Repeat lines" below means that block.
In tactics files, entries that contradict each other are outcomes (won / failed / timed out), not one conversation.
Route: 31-32 (M-24, M-25, journalist route, starts at slot 30) are the ALTERNATIVE to 28-29 (M-24, M-25, arena route, starts
at slot 27). From 33 (M-26) on there is one route. 40 and 41 are not alternatives: they are one operation seen by two teams.
Facts marked (slot 47), (slot 56), (slot 58) come from looking ahead; keep them hidden in 31-45.
## 31 - Press Cooperation (M-24, journalist route)
scripts: station_31.json tactics_31.json
- 000-042: Rachel, rescued in slot 30, visits the mercenaries' lounge to say thanks. She is starstruck by Champ, the famous fighter "Stan" (007-010). Oddeye calls him "just a weird drunk muscle-brain" (011): start of a running gag (33, 38, 39).
- 016-020: hero is curt; Rain apologises for him. 022: Rachel's aside: she has seen the hero's tattoo design somewhere (BATS).
- 030-033: hero and Gray say no to interviews with mercenaries. 033-040: whispered talk (in brackets), Rachel teases Rain about the hero ("love is blind"); Rain denies it. Callback at 32:055-056.
- 043-053 repeat lines. 054-056 staff; 056 Gabriel recognises Rachel. 057-065 briefing: escort her around O.C.U. territory.
- tactics 000-009: the "coverage" is a pretext: she looks for something in a ruined Huffman pioneer facility and finds it (003, 007 are asides). Hero already knows the place (004, aside). What she found is never named here.
- 011-047: Death of the black unit, sent to kill Rachel, uses optical camouflage (019-025), then snipes at her. Gray's machine takes the shot (048-065). Gray, passing out, says she resembles someone (063) - his sister, see 32:052.
- 027-033 her vehicle is hit; 033-041 repeats the vanishing scene for a different trigger.
## 32 - Escort (M-25, journalist route)
scripts: station_32.json tactics_32.json
- 000-012: Gray is awake; the others guess Rachel looks like his girlfriend. 013-018 repeat lines.
- 019-030: hero visits Gray in hospital. 024 has Gray's name as speaker but the words are the HERO's ("As expected of an ex-special forces man"). Gray regrets getting a civilian hurt.
- 034: Gabriel: Oddeye is rarely online lately (first hint of his crush). 035-043 briefing: get Rachel to the airport today.
- tactics 000-014 the airport; Death again (017), backpack broken. Gray wants payback (018-020).
- Outcomes: 021-023 Death shot down; 025-030 Rachel gets out; 031-033 Rachel's vehicle destroyed (failure).
- 034-057 win, then "One hour later..." (039) farewell. 048 Oddeye asks for tonkotsu ramen. 052 REVEAL: the lookalike is Gray's younger sister, in a coma since an accident. 055 Rachel teases Rain again. 057 hero: she is the only reporter who covered it.
- Rachel is later reported a suicide in slot 58; do not make 32:055-057 sound like a safe goodbye or an obvious death flag.
## 33 - Reunion (M-26)
scripts: station_33.json tactics_33.json
- 000-012: supplies pour in from home as if for war; mercenaries are "a shield", contract money pays for that. Rain bitter. 012-015 repeat lines.
- 016-028: comic half: Champ "signed his contract thinking it was an autograph"; Oddeye's insult for him has grown to "drunken show-off weird muscle-brain" (025); 030 she will find a shorter name. 034 Gabriel giggles at the same phrase.
- 035-043 briefing: guard transports on the highway against an unseen sniper.
- 044: narration, no speaker label, told by GRAY (僕ら): Rachel's news never came out. Refers to 31-32.
- tactics 011-029: Nightmare attacks ("Lich's information was right"). Faceless of Delta arrives (016).
- 019, 023-025, 034-042 REVEAL: Faceless is David, Oddeye's former boyfriend; he recognises her by voice and by her habit of explaining her eyes. He calls her Kate. Hero and Rain do not know until 042-046.
## 34 - Code Name (M-27)
scripts: station_34.json tactics_34.json
- 000-011: awkward air in the lounge; 012-028 Oddeye and Faceless alone. He says "two and a half years", she corrects: "three years and two months". He was listed as killed in action and his records wiped. 016 "our promise". 020 "former acquaintance" hurts her. 023-025: 024 he promises to keep the promise after this mission; 025 "...Idiot."
- 029: Gabriel: "so she knows Delta..." 030-039 briefing: joint operation; Delta poses as mercenaries to bait the black unit.
- tactics 000-018: no contact from Delta. 007 hero: a code name means the past is thrown away (title).
- 019-023 Nightmare says he already beat Delta. 024-038: Faceless, sole survivor, says military secrets leaked, refuses to retreat; Oddeye breaks down on the open channel. 037-042: he is shot down; Nightmare takes him away barely alive (039).
- 043-052: too worn down to chase. 046 hero tells everyone to delete the log of Oddeye and Faceless talking (kindness).
## 35 - Oddeye (M-28)
scripts: station_35.json tactics_35.json
- 000-018: Oddeye went out alone. Repeat lines 011-016. 018 Gabriel had told her about new weapons, she did not change gear.
- 019-028: rare anger: hero blames Falcon for letting her go; Falcon: headquarters denies any leak.
- tactics 000-005 Oddeye and Nightmare alone; vulgar taunts. 013-018 the Delta men are dead; Nightmare tortured them one by one. 004 and 017 are QUOTED word for word in 36:023: keep them identical.
- 021 Nightmare burns to death begging. 026 hero: bring "my dear comrades" home, leave no trace of Delta.
- 028-033: no body of Faceless, only belongings; Oddeye finds a message capsule addressed to her; hero "saw nothing".
## 36 - Guerrilla Sweep (M-29)
scripts: station_36.json tactics_36.json
- 000-005 one line pairs for each person (before / after the briefing). 006 Oddeye is talking to her wanzer ("you got hurt too").
- 007-032: her past: an operator in the Japanese forces, dating Faceless; she looked up his erased record, quit before being caught, and came to Huffman hoping to find him. 021-024 hero: he may be alive, Nightmare never said he died.
- 023: no speaker: the battle log, quoting 35:004 + 35:017. 027 she hands over his letter, hero gives it back.
- 034-044 briefing: guerrilla headquarters southwest of Peseta; new supply vehicle, driver Hephaestus, Falcon's old friend.
- 045-047: "Faceless's note": his LETTER, one text over three entries, no speaker. REVEALS: death faked for an internal affairs job; best friend Roy; the black unit is Vampires, private mercenaries of Sakata Industries; captured pilots are used in experiments; help from the military's upper ranks. Ends "Kate, I love you."
- tactics: long fight with reinforcement waves; Hephaestus's first lines, he calls Oddeye おじょうちゃん.
## 37 - Comrades (M-30)
scripts: station_37.json tactics_37.json
- 000-035: Hephaestus meets the squad: flirts with Rain and Oddeye, tells Gray he is the least noticeable member (010). 015-022 Rain threatens a harassment report, hero sees no need. 031/037 Oddeye is pleased: "all beauties".
- 023-030 HINT: he recognises the hero's BATS insignia. He heard BATS was DISBANDED after a failed experiment; hero insists it was wiped out and he was there; headache. (The hero is wrong: false memory, slot 47.) 030 "you talk as if it were someone else".
- 033-042 repeat lines. 043-052: Lt. Thomas Norland talks Gray into letting him empty the armoury; he LIES that the commander agreed (049). 053 Hephaestus recognises him. Second visit (first: 25:051-059). Pays off at 40:050-063.
- 057-063 briefing: destroy containers and transports at a Sakata factory; hero uneasy at the name (060-062).
- tactics 000-011: hero has a headache mid-mission and withdraws; Rain takes command, Oddeye takes the radar.
- 015-024 transports: 020-022 = one escaped, 023-024 = all destroyed. 025-030 "Grandpa" gag. 031-049 hero returns.
## 38 - Anti-Vampires Unit (M-31)
scripts: station_38.json tactics_38.json
- 000-010 hero ashamed about the headache. 011-039: Champ's fighting philosophy "Enemy! Punch!" practised with Oddeye; hero takes it for the samurai "state of no-self". 020-026 are a word game, see Traps.
- 042-051: hero and Hephaestus: "fighting machine" is the hero's ideal. Echoed at 45:042 and in slot 47.
- 054-055: Gabriel confessed to Oddeye and was turned down.
- 056-070 briefing: the military now recognises the "Vampires"; the squad becomes the anti-Vampires unit, targets are their elite, the "Numbers". Planner is a government body, not the army. An informant waits at the enemy forward base.
- tactics 010-017: one of four guards raises the alarm, whichever is met first (Salamander / Amy / Ukobach / Shaitan), each followed by the same Ifrit line. 018 Ifrit, fire weapons.
- 024-038 REVEAL: the katana user is Dark Knight, the informant. 039 / 040 depend on who downs Ifrit.
- 042-059: 050-052 REVEAL: Rain's former captain Lancer is alive and is X-24 Dragoon.
## 39 - Anti-Vampires Prototype Trial (M-32)
scripts: station_39.json tactics_39.json
- 000-009 Rain about Lancer; hero: professionals change sides. 008 she will ask him herself.
- 011-038 comic: can Dark Knight be trusted? They only remember long black hair and glasses. 035 Oddeye: "that's me too".
- 039-047 Hephaestus admires Raikov, a famous genius; 047 he sits this mission out. 048 Thresh owed Lancer; 049-050 Gabriel quits.
- 051-063 briefing: test special parts in the kill house against machines Raikov tuned with Numbers data.
- tactics 000-019 Raikov proudly shows his private wanzers. Won: 020-030 (he is crushed: "...you're demons"). Time over: 031-043 (he gloats, they wave it away).
## 40 - Assault on the Airborne Base (M-33, Team B)
scripts: station_40.json tactics_40.json
- 000-017 Hephaestus's magazine of a woman named Catherine; pun and "deep" gag, see Traps. 048-049 he mourns "Catherine-tan".
- 019-047 Oddeye wants a new squad name; 039 hero admits he minded that his own code name became the squad's name.
- 050-063: hero confronts Thomas: he takes supplies for war orphans and wounded. Hero lets him have a third of the food, no weapons, and tells him not to come back. Lines in brackets are Thomas's thoughts.
- 064-065 staff. 066-087 briefing: two strongholds at once. Team A = hero, Oddeye (fortress factory, slot 41); Team B = Rain, Champ, Gray, Hephaestus (airborne base, this slot).
- 088-099 HIDDEN SPEAKER ？？？？: Lich and his client's man (says "our company"; Sakata side, name not given in 31-45). Half the Numbers are gone, military cover is ending. 095 Lich sees both sides are expendable. 097 "my promise with Raven"; he starts to call the hero something else and stops (see Traps). 098-099 they suspect a spy.
- tactics 000-012: radio with Team A (same talk as 41:000-010). 013-028 Dragoon meets Rain and is ready to die by her hand; Lich orders him back with a threat (023). Rain is held back by Champ. 029-034 control tower taken.
## 41 - The Fortress (M-34, Team A)
scripts: tactics_41.json
- 000-010 same radio talk as 40, now Team B's lines break up. 016-024 Dark Knight arrives; his plan: break all containers, bombs under the fortress go off a minute later. The place is his own (X-03).
- 025-036 X-19 Demon shows up although he should not. Dark Knight advises retreat; hero and Oddeye go on.
- 037-046 Demon leaves, now sure Dark Knight is the spy; Lich already suspected it (038).
- 047-059 fortress destroyed; 056 on to the real forward base, Falcon is there.
## 42 - Bridge of Hell (M-35)
scripts: station_42.json tactics_42.json
- New base from here (Sam and Dean replace Thresh and Matt). 000-006 Rain: she will shoot Dragoon.
- 008-057 hot spring farce: Hephaestus peeps on Oddeye (in a swimsuit) and calls it a "mission simulation", leaves Gray to be caught by the hero. 041 It is a mixed bath, nobody was peeping on anything. 050, 056 he ends up in there with burly soldiers.
- 060-061 REVEAL: Dark Knight = Roy, investigator of the C.I.S.U. (hero did not know; the reader could guess from 36:046).
- 064-083 briefing: take the bridge that leads to the enemy base. 079-081 Roy spent a year inside the Vampires and helped with kidnappings. 082 hero asks him to speak to Oddeye.
- tactics 000-013 "emotional corps" joke about a volunteer unit. 018-026 Demon, Dragoon, Lich: Lich holds Dragoon's old squad hostage (023, 024 aside). 027-033 they retreat; Lich starts "that thing".
- 037-050 it looks like bait; the B2 prototype is mentioned (043-047).
## 43 - Vampire (M-36)
scripts: station_43.json tactics_43.json
- 000-005 Rain on Lancer; 008-019 guesses about the volunteer unit, Hephaestus only asks about girls.
- 023-045: Roy apologises to Oddeye: Faceless was his friend; HE gave Delta the order (037). David may be alive in the facility.
- 046-051: hero gives Roy the letter; 047 repeats 36:046 without speaker: same wording needed. 048 Roy realises his cover may have been known: why was he left alone?
- 059-069 briefing: the prototype; B1 burned a research site to ash in seconds. Drive it off, do not insist on killing it.
- tactics 000-007: Demon's side starts the white machine. ？？？ = its pilot = FACELESS / David, brainwashed (slot 47). Give no hint beyond the Japanese; do not name a sex. 040 "I'm... sorry. Can't... save..." is his broken memory. 045 Roy wonders who it is.
- 018-039 Dragoon falls. Demon rams at Rain, Dragoon shields her and dies: his squad had been hostages and were already killed (030-032). Rain's goodbye 038: "you had not changed".
- 046-069 reinforcements: Hyun (helicopter) and Bacchus (old tank), Hephaestus's "pupils", hold the line. They seem to be part of the volunteer unit of 42:004.
## 44 - The Mage Squad (M-37)
scripts: station_44.json tactics_44.json
- 000-031 farce: Hephaestus accused of groping; he has excuses (worn harness, dry holster), then is seen wearing Rain's harness. 017 Rain and 025 hero guess he did it to loosen everybody up; 028 he says as much.
- 032-041 briefing: X-00 B2 fled to a fortress that belonged to Wizard (X-07; 037 says the squad already destroyed it).
- tactics 000-012 mage squad: Necromancer (leader), Druid, Shaman, Witch. 006 X-00's "base body" is linked to the hero's squad: hint at Faceless. 010 Witch liked Dark Knight.
- 025-043 sling helicopter takes X-00 away; hero sends Roy after it. 044-053 trap: remote-controlled WAPs rise from the ground.
- 060-092 bio-jammer: everyone but the hero collapses with headaches. 076 the hero is a "dud".
- 070-074 FLASHBACK mixed into the battle: 070, 072 a soldier of BATS; 074 is a different ？？？ = GREG (named at 45:011).
- 088-092 the squad tells the hero to run with Rain. Champ, Oddeye, Gray, Hephaestus are captured.
## 45 - Rescue (M-38)
scripts: station_45.json tactics_45.json
- 058-060 play first in story order: hero brings Rain home unconscious. Then 000-005 Doctor: her brainwaves look like the hero's.
- 006-013 the hero's NIGHTMARE of BATS: ？？？ are soldiers, 009 calls him "Bullet [v0]". 011 Greg: "it was your plan, you drew the dud". (Greg = LICH, slot 47; the memory is false. No hint in English.)
- 014-029 Rain wakes. She stops herself at contract article 32; hero cites 32 and 58 and will break the contract anyway. She would follow him; he makes her rest. 029 aside.
- 033-057: Falcon: this is Rain's second time (035-037). 040-046 hero on his old squad: he trusted nobody, was like a machine. 047 Falcon makes the rescue an official job, "as a friend". 052 the hero makes a JOKE (boxes of paperwork), Falcon laughs. 055 mechanics have built identical wanzers for the captured four.
- tactics 000-028 exposition by Roy: bio-jammer picks out "compatible" pilots; they become "biological parts" of next-generation weapons, minds erased. Rain and Buggy were compatible, so the Vampires kept hunting them (019-021).
- 035-044 Champ and Gray inside the vehicle, comic. Won: 045-052; Oddeye and Hephaestus were moved elsewhere. Lost: 053-056.

Entry ids: `s47:012` = station_47 entry 012, `t47:012` = tactics_47 entry 012 (`t53_1`, `t53_2` = the two battle files of 53).
Route: no alternative missions in this block. Order is 46, 47, 49-60; slot 48 is an unused draft (see there).
Variants INSIDE a slot do exist: 53 (partner Oddeye or Rain), 54, 57, 58 (Rachel met or not).
Every station file mixes: (a) one scene, (b) single short lines per person shown when you talk again, before the briefing and
after it ("sortie" lines), (c) one line each from Sam / Dean / John, (d) the briefing with Roy (or Falcon), whose last entry
repeats the order in short. (b) and (c) are optional talk, not a conversation.
Background from 45: the unit was wiped out by the Mage unit's Biojammer; Falcon sent Storm to free Champ and Gray against
regulations; Oddeye and Hepaist are still captive; Rain is in a coma. Storm's nightmare (s45:005-016): BATS dying, "Greg" sneering.

## 46 - Entanglement (M-39)
scripts: station_46.json tactics_46.json
- s46:000-018 Gray and Champ thank Storm; he says thank Falcon, who broke regulations for them. Rain still unconscious (s46:020-022: at her bed).
- s46:027-037 Roy calls through Falcon: Oddeye and Hepaist will be shipped out through the port. Roy will meet them there.
- t46:000-024 At the port: the Mage unit (Necromancer, Witch, Druid, Shaman), caught by surprise, releases the unmanned "Undead" machines, which go out of control and attack their own side (Witch rages, t46:022).
- t46:026-035 Roy radios: the client has dropped the Vampires, the organisation has collapsed. The two captives are in a medical facility near Grayrock with the mastermind, Lich. Roy will act alone if Lich starts X-00B2. Signal lost.
- t46:036-043 Mage unit destroyed, last words. t46:044-050 the team returns to base for news before going to Grayrock.
- The title means tangled / conflicting information (Roy uses the word at s46:030 and t46:032).

## 47 - Memory (M-40) - climax of the Vampires arc
scripts: station_47.json tactics_47.json
- s47:000-005 optional lines. s47:006-013 Falcon: Roy found Oddeye, Hepaist and Lich; Rain, recovered, has already gone ahead. Falcon ashamed he can only supply weapons.
- t47:000-013 Oddeye and Hepaist (he offers her a job as his assistant, she laughs it off) are about to escape in a truck with home-made explosives. Lich catches them, orders the Vampire pilot to stop them, brains undamaged ("material").
- t47:014-043 Roy breaks in. Lich knew Dark Knight was Roy of C.I.S.U. and used him. t47:025 Lich calls the Vampire pilot "Faceless": he is David, Roy's friend and Oddeye's dead love. Roy is shot down. Lich gloats: the client is not only Sakata but the very TOP of the military, and BOTH armies. Roy has been transmitting it all to Storm (t47:040).
- t47:044-050 Oddeye runs out calling "David"; Hepaist drives the explosives-laden truck in and dies saving her (t47:047, "tell the captain...!!!" cut off).
- t47:051, 055 are David's MEMORIES of Oddeye talking (her odd eyes, being bullied, her mixed-up grammar), not present speech. t47:053, 057, 071 David refuses orders, screams, says "...Kate..." (her real name).
- t47:060-072 Rain, then Storm, Gray, Champ arrive. Oddeye: "everybody died". Storm brings her wanzer.
- t47:074-087 REVEAL: Lich is Greg, Storm's former BATS comrade. He brainwashed Storm during a Biojammer prototype test and planted the false memory of defeat (the nightmare). Greg sold BATS's research to Sakata; that became the Vampires ("the bat grew into a vampire").
- t47:088-101 Time bombs. Storm stays for a duel, everyone else withdraws with Roy's and Faceless's machines.
- t47:102-117 Storm stops Lich's machine from exploding; the team is back. Lich: "you'll be erased" (t47:108; recalled in 49 and 58). He admits Storm was his ideal of a soldier, tells him to get clear, last words to "Raven" (t47:117).
- t47:118-130 Roy alive but unconscious; Oddeye says "welcome back, David", his heart is beating. Mission over.
- t47:131-133 = failure (time ran out: Storm dies with Lich). t47:134-138 turn counters.

## 48 - (no title, M-48) - UNUSED DRAFT
scripts: station_48.json
- s48:000-002 say outright "this is a placeholder message for the mercenary quarters". s48:003-025 an early draft of the 49 briefing.
- Contradicts the real story: Falcon still commands, Roy is "lieutenant colonel" and bedridden, David alive but lost in his memories. Hero is written ストーム, not [v0]. Do not take facts from here; translate plainly.

## 49 - Mopping Up (M-41)
scripts: station_49.json tactics_49.json
- s49:065 narration, shown first: days after Lich.
- s49:000-029 Mercenary base disbanded, everyone fired, Falcon missing. Packing; Hepaist's pin-up magazine (s49:005-007 = flashback to slot 40, s49:007 is dead Hepaist speaking in memory), Rain could not throw it away. Oddeye phones from Huffman: bad line, "a girl... suspicious people... I'm going to help!" - cut off.
- s49:038-064 Roy (alive, can no longer fight): Falcon was struck from the military rolls and vanished; the mastermind is erasing the units involved. He hires the team privately as C.I.S.U. "action unit" agents: hunt the Vampire remnants. s49:058 David died three days ago. Hepaist is replaced by a repair backpack.
- s49:035 Storm keeps the news about Falcon to himself.
- t49:000-049 Escort: an APC is chased; Oddeye is driving with the girl, Aisha. Joyful reunion. Aisha was a researcher for the Vampires (t49:038). Rain suspects a secret order; Oddeye: "you watch too many movies" - pure coincidence (but see s50:052). t49:013-014 and 048-049 = escort in danger / failure.

## 50 - Aisha (M-42)
scripts: station_50.json tactics_50.json
- s50:000-034 Oddeye has mourned David and fights so there are no more victims. She made Aisha a white-cat pendant, "Shishi-san", with a "secret weapon" inside (homing transmitter, told only at t50:037 and s51:008). Champ drags Gray to the hot spring (Gray: he only shows off his muscles).
- s50:043-064 Aisha to Roy: Zaftran genius of neurology, forced to work on the control system of the experimental machine; escaped during a transfer; she had recognised Oddeye from a photo on test-subject papers (s50:052-054). Order: escort her to the airport and home.
- t50:000-025 Aisha is 18 (born 2071), looks 14, four doctorates at 14; Oddeye is two years older and shocked. Farewells, then an ambush by a disciplined "unknown unit".
- t50:033-042 Won, but Aisha's vehicle has vanished: abducted by helicopter; the pendant's signal fades. t50:043-044 = failure.

## 51 - Midnight Rescue (M-43)
scripts: station_51.json tactics_51.json
- s51:000-019 Gloom: they got careless after beating the Vampires. The pendant's transmitter ("in case she got lost") is the only lead. s51:026 John mentions Royd Clive of the regular army (hero of the first Front Mission).
- s51:027-039 Roy: researchers are held in an office building near Grayrock.
- t51:000-016 Inside the building: an unnamed officer presses Dr. Brown and Aisha to merge their work (control of adult brains), claiming it is for medicine. Both give in unwillingly.
- t51:017-053 Storm's team fights waves of reinforcements. Aisha sees them (whisper in brackets t51:038, 042), finds the transmitter and boosts it; she is flown off. Team withdraws to resupply.

## 52 - Search (M-44)
scripts: station_52.json tactics_52.json
- s52:000-016 Gray and Storm: too disciplined for special forces, maybe regular navy or marines. s52:019 John is secretly checking the team's pasts and asks Storm to keep quiet.
- s52:020-025 Roy: signal went south, follow it. Other departments are blocking information.
- t52:000-030 The signal stops in empty desert: a decoy, and an ambush by the same unit (t52:018 their leader respects Storm's team). Champ says Oddeye is the opposite of fragile Aisha; she pouts, he meant it as praise.

## 53 - Gathering Intelligence (M-45) - comedy, two versions
scripts: station_53.json tactics_53_1.json tactics_53_2.json
- s53:000-031 Oddeye (with Rain asleep beside her) worked all night: Aisha boosted the transmitter, the enemy noticed and swapped it. Champ understands nothing (s53:017) and goes jogging.
- s53:045-054 Roy: undercover visit to a medical facility to the north. Take a woman. PLAYER CHOICE s53:043 Oddeye / s53:044 Rain. s53:007-009, 032-034 = the chosen partner on clothes; s53:006, 035 = the one left behind. s53:055-064 = a second version of the briefing with Rain fixed as the partner.
- t53_1 = with ODDEYE: Storm is hopelessly stiff (t53_1:020, 022, 028, 032); Oddeye claims he is a foreigner and they speak Russian (t53_1:039-041). Guard A lets slip: Building B, 10 km on, has dozens of new staff. Champ's group trips the sensors: battle. Rain listened in and laughed.
- t53_2 = with RAIN: "you look like newlyweds", Oddeye makes them walk arm in arm, Rain flustered; hiding in the guard post Storm covers her mouth (t53_2:031-038). They learn of Building B. She is red afterwards, Oddeye suggests milk egg-nog.
- t53_1:004-010 Rain confiscates holsters; "not even a knife?".

## 54 - Assault on Building B (M-46)
scripts: station_54.json tactics_54.json
- s54:000-024 = after the ODDEYE version; s54:025-049 = after the RAIN version (Rain blushes again; "acting practice" joke in both).
- s54:023 / 048 Dean has bet on Aisha's rescue. s54:024 John: the team was gathered on purpose.
- s54:050-056 Roy: an allied unit that destroyed the Vampires' main base will attack while Storm fetches Aisha.
- t54:000-018 It is Chariot, led by Tornado, the trainee from slots 03-04, now confident.
- t54:020-032 Aisha talks Guard A (the same poor man, just transferred here) out of guarding her with a noble speech, then a cheeky "bye-bye"; he feels good about himself. Trick, not sincere.
- t54:036-039 Rain / 040-043 Champ / 044-047 Oddeye / 048-051 Gray / 052-055 Storm = VARIANTS by whoever picks her up. t54:056-063 end; t54:064-074 = failure, one variant per pilot.

## 55 - Seed of the Devil (M-47)
scripts: station_55.json tactics_55.json
- s55:000-022 Talk about Chariot; Champ or Oddeye might have been picked for it, but it wanted an assault pilot.
- s55:023-040 Aisha moves in at the base and says how she used and lost the transmitter.
- s55:044-064 Roy: Chariot lost its base and captain; it is hunting a missing Number who may be worse than Lich. The Vampires' research = "PS (Puppet Soldier) Plan"; the new kidnappers are named "B Organisation". Search the old medical facility.
- t55:000-018 Creepy ruin (ghost talk), more factory than hospital, countless small culture cases (= brain growing, understood only in 57-58). RDX trap.
- t55:019-029 REVEAL: "Raven" is alive and orders the Sweepers to erase them, then to blow themselves up. t55:030-031 the ground explodes, as with Lich.

## 56 - Runaway Unit (M-48)
scripts: station_56.json tactics_56.json
- s56:012-047 KEY SCENE. Aisha: X-00B1 "Ghost" ran wild; B2 = "Vampire"; her research was a momentary revival of the brain-dead so they could testify; her grandfather's death began it. Oddeye tells her the B2 pilot was David, the one she loved, and THANKS her: she could hear his farewell. Aisha is crushed ("people must not become gods"). "Someone who says welcome home".
- s56:054-061 Roy: unknown machines gather in desert ruins. s56:053 John: a medical body crossed into U.S.N. territory.
- t56:000-029 Ambush, huge machine, then the enemy leader refuses to surrender: "Sorry, everyone... Eraser" - self-destruction.

## 57 - The Larcus Tragedy (M-49)
scripts: station_57.json tactics_57.json
- s57:000-014 Terror as control. Storm: step by step. s57:015-021 Oddeye worries for Aisha, who hides in analysis work.
- s57:027-032 Roy: the research site is a medical facility in Larcus, U.S.N. territory; go in illegally by the coast, do not get found.
- s57:033-041 Falcon found dead, officially suicide with a handgun, drugs in his blood. Roy and Storm do not believe it; Storm hides it from the team until after the mission. s57:034 = Storm "What?".
- t57:000-009 "Germ" joke: Gray hates disinfectant smell, so he is a germ (see Traps). Guards look like U.S.N. regulars.
- t57:021-026 Rain / 027-032 Champ / 033-038 Oddeye / 039-044 Gray / 045-049 Storm = VARIANTS by whoever reaches the filming point; Oddeye always breaks the jamming.
- t57:050-056 REVEAL: a wall of glass cases full of brains. Withdraw. t57:057-063 the guards think they saw nothing; the chief is due in an hour.
- The title points at the later Larcus Incident (58-59), not at this mission.

## 58 - Experimental Machine (M-50)
scripts: station_58.json tactics_58.json
- s58:000-021 = version if the RACHEL route (slots 30-32) was played: news of journalist Rachel Perkins' "suicide" (s58:003 = article text), then Storm admits Falcon's death. s58:022-037 = version WITHOUT her: Falcon and base staff. Both: a warning from the mastermind.
- s58:042-056 Oddeye asks Storm's advice about Aisha; he envies her gift for people. s58:058 "I'll protect Aisha".
- s58:059-073 Ellen brings a prototype part and warns: war is coming, get off the island; she goes home to Lark Valley.
- s58:077-095 Aisha: the brains are the "Core System", an artificial brain and spinal cord replacing the pilot, meant for X-00 machines. She insists on coming.
- t58:000-061 Raid. The commander throws half-finished X-00s in; Gilmore (researcher, cynical) warns him, plans to slip away (bracket part of t58:040). t58:023-033 Aisha spots her assistants, comic rewinding with Champ. Commander surrenders. Dr. Brown fled 3 days ago; Gilmore declines the base and leaves.
- t58:061-067 TV: the Larcus site was blown up, blamed on the O.C.U. Not them. Storm suspects a script behind the coming war.

## 59 - Outbreak of War (M-51)
scripts: station_59.json tactics_59.json
- s59:055 narration: this is what history calls the Larcus Incident. s59:000-020 Live TV: Brig. Gen. Winger ends the ceasefire: Second Huffman Conflict. Media manipulation. Aisha: their footage is never shown.
- s59:033 John: Royd Clive's unit was used to start the war (opening of the first Front Mission).
- s59:034-054 Roy ordered home. Storm asks him to take the team into C.I.S.U. for good. Last job: beat the U.S.N. marines on live TV, make an impression.
- t59:000-029 Marines are terrified recruits; all four pilots deliberately missed the cockpits. Storm approves.
- t59:030-056 Everyone joins. Rain hesitates (father and brother in the military, she avoided public bodies); Storm: "I need you. Come with me." - Champ thought it was a proposal; "so I'm the unit's mom after all". Oath-like exchange, "all missions cleared".

## 60 - And Then... (Epilogue)
scripts: station_60.json tactics_60.json
- t60:000 narration: three years later, 2093. The PS Plan became the "B.D." weapon. The team is now Special Unit Delta, 2nd Army of the O.C.U. Ground Defense Force (the unit David once led).
- t60:001-032 Oddeye runs operations (grown up, her grammar normal), Gray and Champ lead squads, Tornado is in the assault squad, Storm is a MAJOR. They find a new B.D.-like cockpit; Aisha, at HQ, is alarmed. Champ misses strong enemies, Rain threatens him with the Major's joint locks, he grovels.
- s60:000 narration for 2094: both nations admit their part in the Sakata Industries incident; the new B.D. throws a shadow. Read it AFTER tactics_60.

# Traps 00-15

- `―` is the font's stand-in for the kanji 一: ―人 = 一人, ―つ = one, ―緒 = together, ―対― = one on one, ―般人 = civilian, ―番 = most, 万が― = by any chance. It is not a dash. Likewise 〇 = O, Ⅰ = I.
- st15:068 is labelled [v0] but is Falcon's answer to st15:067 ("Normally, yes. But..."). Speaker error in the original.
- st15:071 has the hard-coded name ストｰム, not [v0]; a renamed hero would show the wrong name. Report to the controller.
- st14:095 「端の防衛任務」 is a typo for 橋: "bridge defense".
- st02:000/001, st05:000/001, st12:000-002, st04/st12/st14 mission choices are menu options; [v0]'s next line repeats the option, so wording must agree.
- st04:067 「もう―つのミッションは、」 is unfinished and leads into a description.
- バレット[v0]: hidden callsign of the hero, 「バレット」 = Bullet or Barrett; it is written before the player's name and used as a first name ("Captain Barrett Storm", st47:075, 113). Pick one spelling everywhere; do not explain it before slot 47.
- Bat motif: bat-wing tattoo (st09:076), "sword and ornament" on the right arm (st13:050), dagger that looks like a bat (st25:016-018). It is one emblem: unit BATS (st47:080). "From bats to vampires" is a pun by Lich (st47:083). Always say "bat", never a synonym.
- [v0] believes he wiped out his own unit by a mistake; that memory is false (st47:079-081). "Defect" (st03:033), "erased past", headaches, ignorance of the world: leave them vague, do not write that he is guilty as fact.
- Headaches: Rain and Buggy had one at the same moment on the lost mission (st08:003, st18:016). st08:003 「あの頭痛」 = that headache, a definite event.
- Omitted subjects: st05:077-081 and st09:072-074, "survivors" = Rain and Buggy; ta10:016 "target" = the squad's machines and Buggy; st11:053-054, the lost target who died = Buggy, "the last one" = Rain; st09:079 and st11:056 = [v0].
- Alchemist's cover: st08:045-051, st09:035-040, st10:025, 042-043, st12-15 (absent). Ambiguous hints are fine, a giveaway is not. Falcon does not know.
- Odd Eye recognises Delta 1's voice (ta11:003, 005, 013): she must not say whose. Faceless shows no reaction yet.
- Sirna: no pronoun appears in this block. If English needs one, use "she".
- ランサー in st05:056 is a person's codename, not a unit or weapon.
- "Assault" in ta03:004 is a person addressed by class; "Unit 4" in st04:035 is the same man, Tornado.
- Jokes that need a rewrite: 着ぐるみ / 中の人 (st05:028-031, "the person in the suit"); ツール (st12:031-036, gun as tool vs software tool); ふれいむすろうわー (st12:036, English word sounded out); 脳筋 (st12:009, ta15:003, "muscle for brains"); 腕ひしぎ逆十字 / STF / moonsault press (st13:022-030, all illegal in Champ's sport).
- 指きり (st12:022) = tapping the trigger for short bursts, not a pinky promise.
- レクチャー targets in st02:025 are 下士官 (NCOs), yet the leader is a 少尉 (Second Lieutenant): use "junior officers".
- Odd Eye drunk (st11:008-025): れす for です, たいちょー, なんれも; slur the English to the same degree. Rain in the same scene is perfectly clear.
- Route twins differ in small facts (see 12/14, 13/15): translate each file's own text, do not copy across when it is not marked `= same as`.
# Traps 16-30

- The dash `―` in the script is the kanji for ONE (一): ―部 = 一部, ―人 = 一人, 唯― = 唯一, ―致 = 一致. Likewise `□` is 口: 45□径 = .45 calibre, □数 = few words, ―□ = a bite; `又ードル` = noodles; 〇.C.U. = O.C.U.
- Codenames with a meaning. Hero side: Champ (was one), Oddeye (her eyes differ in colour, told only later), Buggy. Enemy: monsters and fantasy classes (Alchemist, Berserker, Chimera, Wizard, Golem, Ogre, Monk, Manticore, Dark Knight, Lich, Griffon). BATS -> Vampires (slot 38 on, T47:083): keep "bat" in the tattoo lines so it pays off.
- バレット[v0] (S22:057) = "Bullet [v0]", the hero's name in BATS. With the default name it is "Bullet Storm". Only Lich uses it before slot 47; the squad never hears it.
- 前隊 / 前の隊 has two owners. S16:002-003 and S25:017 = the HERO's old unit (BATS). S17/S18 "previous unit", "former captain" = RAIN's squad under Lancer (S18:011-018). Say whose in English.
- 例の部隊 depends on the speaker (see Terms). T16:016, 022, 036 = the hero's squad.
- "The target" in T17:012 = Rain; in T17:039 = the hero's machine as missile target; in T19:023-027, S20:051, T21:019 = the squad's pilots, Lich above all wants the hero. Leave it unspecified there.
- ??? speakers: T16 = heavy wanzer pilot (likely Chimera, from the "..." style and T19:018); S22:057 = Lich. Do not give away the sex or name.
- Sex unknown: Wizard, Berserker, Chimera, Manticore, Griffon Eye. No he/she; use the codename.
- Griffon Eye was already shot down once in T10:020; the callsign returns in T17. Do not remark on it.
- "A company's helicopter" (S18:051) and "medical maker" (T18:018) come before the name Sakata (T18:021, S19:001): keep the order.
- T17:001-002 Champ hitting Alchemist is played for comedy, but S18:011 shows Rain was nearly taken. Same event, both readings must hold.
- S18:032 the hero says he destroyed his unit by a misjudgement. False (later, T47:079-081), but he believes it. No doubt in the English.
- Peter's death is only in one optional line (S22:042). S23:013, S24:034, S26:048, S29:026 assume it.
- Thomas (S25:050-059) must sound genuine; the only clue is that Falcon's key is his own claim.
- Dark Knight: the squad thinks he stole their kill (T25:021) or fell out with Ogre (T26:029). Do not explain.
- Win/lose variants lie one after the other in tactics files with near-identical text (T16, T19, T25, T28, T29). Use the same English for the same Japanese.
- Champ's drinks bet runs T19:014-015, T19:019, T29:030-032, T29:040-043. Same wording for おごり ("on you" / "you're buying").
- T28:006-009 is prize-fight trash talk (マイクパフォーマンス = ring-mic banter).
- S24:035-037 must fit both cans. S26:020 the hero has eaten "Type D"; Oddeye's favourites are A (beans) and E (noodles).
- S25:054 Champ's broken keigo: render as mangled formality, not as a stutter only.
- T28:015-019 `シングルバトル` = one-on-one match, S16:023 `シングルミッション` = solo mission.
- Menu labels in S24:000-001 and S27/S30:035-044 have no speaker and must stay short. The label says 救助, the briefing 救出: both "rescue".
- T27:022 has a raw code `[g1140]` before the text: leave it where it is and report it.
- S30:019 has a slip in the Japanese (だろうだ, missing line break); translate as S27:019.
# Traps 31-45
- The dash ― in this script often stands for the kanji 一 (―人 = one person, ―緒 = together, ―時 = temporarily, ―撃 = one hit). 傷□ in 32:025 is 傷口 (wound). Do not render either as a dash or a blank.
- Wrong speaker label: 32:024 says Gray, the words are the hero's. 38:035 has "ダークナイト" as its first line without a colon: it is the speaker name.
- No speaker: 33:044 (Gray's narration), 36:023 (battle log), 36:045-047 (letter), 43:047 (letter read again).
- Texts that must match: 36:023 = 35:004 + 35:017; 43:047 = middle of 36:046; 40:000-010 = 41:000-010 (radio); 40:030-031 = 41:051-052. In 40 the hero's lines are broken by static and Team B is clear; in 41 it is the reverse. Write the sentence once, then add the dots on the right side.
- Hidden speakers: ？？？ in 43 = X-00's pilot = Faceless. ？？？ in 44:070, 072 = a BATS soldier; 44:074 = Greg. ？？？ in 45:006, 008, 009 = BATS soldiers. ？？？？ in 40 = Lich's client contact. In 44:071 the hero says 曹長 "Sergeant Major" to the BATS soldier.
- Late reveals, keep neutral: Lich = Greg; the end of BATS is a planted memory (so 37:029, 38, 45:040 are what the hero BELIEVES); the white machine's pilot; Rachel's fate; why Roy was left alone (43:048).
- 40:097 Lich: それにアー…いや、[v0]とは. A cut-off word in katakana. In slot 47 he calls the hero バレット[v0] "Bullet [v0]", which does not start with アー, so this is either a drawl ("ah...") or a name that is never completed. Suggest "And ah- ...no, with [v0]".
- バレット[v0] (45:009) is the hero's old name with [v0] inside: "Bullet [v0]". It must read well with any player name.
- Code names with a meaning: Faceless (a man erased from the records), Oddeye (her eyes), Lancer to Dragoon (lance), Hephaestus (hero explains "god of the forge" 36:043; Gray 44:023), Dark Knight. The Numbers are monsters, demons and spell-casters: 44:077 術に 落ちる = "under the spell", 44:011-022 magic words are part of the joke.
- 40:004 pun: キャサリン、モウこまっちゃう (moo + もう "oh, really"), a woman in cow costume. 40:013 he reuses it on Rain, 40:017 she answers "I'm not a cow!". Needs one English cow pun that also works with Rain's name. Hero's "Deep." (007, 014) is sincere.
- 38:015-026: 敵だ！殴れ！ said by Champ, then Oddeye repeats it in kanji (021), then in hiragana, i.e. with an empty head (023), then みかたは？ "And friends?" - "Friends, pun... don't punch?" Show the empty head by spelling ("enemypunch").
- 33:025 the insult grows each time: 31:011 weird + drunk + muscle-brain, 33:025 adds show-off. 33:027 the hero agrees it is long.
- 40:032 にんにくと銀弾ズ "Garlic and the Silver Bullets" sounds like a comedy act; Garlic = Champ. 40:037 Gray puns on にく (garlic / meat).
- 37:011-012 Oddeye's set speech "my eyes are odd..." is broken off because Hephaestus is already staring from very close. The set speech matters: David recognises her by it (33:039-040) and it returns in slot 47.
- 34:013-014: "two and a half years" / "three years and two months": keep both numbers.
- "約束" (promise) between Oddeye and Faceless (34:016, 024, 36:047) is never explained: keep it vague. "The words I couldn't say" (36:025) = "Welcome back" (36:018), said at last in slot 47: use the same words.
- 長生きの秘訣 / 歴戦の勇士の秘訣 (38:049-051, 40:016, 43:016, 44:015): the hero takes Hephaestus's lechery for a veteran's secret. Same English phrase each time.
- 戦闘マシーン (38:046-047) and 機械のような存在 (45:042) link to slot 47: "fighting machine".
- Omitted subjects: 31:056 "that person" = Rachel. 35:002 "you" plural = the hero's side. 39:053 "he" = Dark Knight. 42:003 "it" = Dragoon. 43:052 Oddeye's line repeats after the talk. 45:035 "second time" = Rain. 44:074 "you" is the dream-Greg speaking to the hero.
- 38:048, 45:052 the hero's humour: only 45:052 is meant as a joke by him.
# Traps 46-60
- Lich = Greg, and バレット[v0]: the word バレット stands before the hero's (renameable) name. It is what BATS people called him. Lich also says plain バレット (t47:113). Decide "Bullet [v0]" or "Barrett [v0]" once; it already occurs in s09:081, s11:056, s22:057, s45:009 with speaker ？？？. Never reveal Greg before t47:078.
- Bat -> vampire pun t47:083: BATS, bats, "grew up into vampires". Needs the letters BATS kept.
- "You'll be erased / 消される" t47:108 is quoted at s49:024 and s58:015: same verb each time; Raven's 「消せ。」 t55:020 and イレイサー belong to the same family.
- アナログ t47:033, 037, 117: "analog" soldiers = flesh and skill, against brain-controlled ones. The last use admits analog is stronger; keep one word.
- Raven is named without explanation in t47:117 and s40:097; revealed as living boss only in 55. In the first Front Mission "Raven" is Driscoll's wanzer, so this may be Driscoll: likely, never stated. Do not add it, do not give a sex.
- "He" / "she": Vampire pilot = David = Faceless. Speaker label stays "Vampire" after the reveal. Keep Vampire (one pilot) apart from Vampires (the group) and Dark Knight from Roy.
- David: t47 ends with him alive, s49:058 says he died; s50:001 and s56:033 "proper goodbye" refer to between the two.
- Oddeye's "Kate" (t47:071) comes from the letter in 36. The team never uses it.
- t47:051, 055: memory lines, no reply expected; t47:051 also explains the codename (odd eyes = heterochromia).
- Omitted subjects: t47:019 "the Vampires are finished thanks to you" is sarcasm to Roy; t47:041 "shoot" = Faceless shoots Roy; t47:132 "couldn't keep the promise" is to Rain (t47:098 "I will win").
- s49:035 what Storm hides is that Falcon was struck off and may be dead; the team already knows he vanished. The death itself is hidden in s57:038 and told in 58. Sam, Dean, John and Gray (s50:033) must not hint at it earlier.
- Roy vs Royd: two men. ロイ = our Roy, ロイド･クライブ = Royd Clive. t58:061 "O.C.U. wanzers" at Larcus are Royd's unit, not ours.
- Germ joke t57:004-009: 脳筋 (Champ, "muscle-brain", running gag since 12) and バイ菌 (Gray, "germ") share キン, so "we キン should stick together". Needs a new pun pair, e.g. "meathead" ... ; the slot-12 word for 脳筋 must allow it.
- Shishi-san: probably 獅子 (lion) or just a cat name; a -san name for a thing. Keep "Shishi-san" as a name.
- Oddeye's acting advice (t53_1:021-032) is in brackets = whisper; lines in 「」 with （ロシア語） = "in Russian". Storm's stiff phrase t53_1:028 slips between rude and polite: make it audibly wrong.
- ミルクたまご酒: warm milk with egg and alcohol. Comes back in s54:022 (Sam survived it) - same name in both.
- "Proposal" t59:042-047: Storm's 「君が必要だ。一緒に来てくれ。」 must read as a proposal at first; "I need you" works. Refers to his first-day words to Rain (early slots).
- Aisha's speech in t54:028 is a con on the guard; the punchline is her casual 「またね～」 t54:030.
- t60 is three years on: Oddeye's quirks gone, Storm addressed as Major. Rank "lieutenant colonel" for Roy exists only in draft slot 48.
- Glyph look-alikes in the text dump: □ = 口 (手口 method, 糸口 lead, 心臓が口から "heart in my mouth", 口を押さえて covered her mouth, 口調 tone); ― at a word start = 一; 〇.C.U. = O.C.U.; Ⅰ in C.Ⅰ.S.U. = I.
- Typos in the Japanese: 武装ケリラ (guerrillas); 仕官 for 士官 (officer); 本体 for 本隊 (main force, t54:004, t55:021, 026); 大型起動兵器 for 機動 (s58:094); 単独で機動 for 起動 (start up, s58:091); 日後 (s58:003) = "数日後", some days later; 最も (s56:022) = もっとも, "not that I could have refused".
- s52:013 / s51:020 and other "same as" repeats: one Japanese line, one English line.
- Numbers to keep: 62 workers, 20,000 troops, four O.C.U. wanzers (s59:007-009); born 2071, 18, four doctorates (t50:007-010); 30+ staff (t53_2:033) but "dozens" in t53_1:045.
