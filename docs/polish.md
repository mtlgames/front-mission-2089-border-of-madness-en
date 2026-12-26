# Polish

Small things left over from reviews. Phase 7 ends with every box ticked (done, or ruled out with the reason).

- [x] Name entry opens on the katakana page; the letters are further down. Ruled out (D25): the grid is drawn by overlay
  code, not by the cell table (swapping the table changed what a cell types, not what it shows).
- [x] Moved to phase 8, whose done-when needs every graphics-text row in a zoomed shot (D25): ending scroll (`Ending/ed_text.msur.pk`): not yet seen in game. It follows a win in the epilogue battle (state
  after `go_59` + 16,000 frames of credits; `tools/debug/win.lua` kills enemies, but the far ones never approach).
- [x] Name entry: "Storm" is drawn with full-width gaps like every typed name. Looked at (cold boot): fixed cells of the
  entry box, readable; kept (D25).

## Reviewer notes already settled (batch reviews and first story round; the rest of their Minors were applied)

- [x] station_03:033 - "one of only two to return" against "survivor" - waived: 帰還者 is one who came back.
- [x] station_08:062 - "recon... recon helicopters" - waived: the repetition is worse; reconnaissance once is fine.
- [x] station_13:024 - moonsault line - waived: taste.
- [x] tactics_17:010 - "is lost" against "is shot down" - waived: the longer form needs a fifth row.
- [x] station_25:035 - "Yes, it is" against "No, they are not" - waived: it answers "pretty hard, isn't it?".
- [x] tactics_25:011, 031, 032, 037, 038, tactics_26:020 - KATANA / SWORD in capitals - waived: spoken words, not menu names.
- [x] station_27:036 - "Rescue reporters" - waived: 93 px in a 91 px cell.
- [x] station_31:062 - "everyone is ready" against "the crew is ready" - waived: same sense.
- [x] tactics_41:037 - contractions for Demon - waived: Demon never contracts (`docs/style-reference.md`); 039 reworded.
- [x] station_48:019 - "Only Roy's unit is willing to act" - waived: same sense, clearer.
- [x] tactics_52:029, tactics_58:040 - waived: taste.

## Minors of the final story round

The reviewer's wording for each is in the MINOR block of `work/qa/story/reviews/<chapter>.md`. A fix reopens its chapter:
apply them all in one `batches.py fix`, then `tools/review.py story` once.

- [x] station_02:029 - Render the trainees unable to attack - "Disabling" loses the precise wording the captain repeats in 030 to clarify Falcon's instructions. - done.
- [x] tactics_04:006 - Destroy all enemies - "Shoot down" sounds incongruous when the squad has just identified every target as a ground vehicle. Use wording that also suits the shared entry. - done.
- [x] station_05:041 - Isn't that still talking about weapons? - "In other words" makes the captain sound as though he's restating Oddeye's denial, slightly muddying the joke that he can't separate WAPs from weapons. - done.
- [x] station_06:019 - Oddeye's eye colors are natural, not a fashion choice - "It isn't a fashion" sounds unnatural in Rain's otherwise composed correction. - done.
- [x] station_14:079 - Accept the bridge defense mission - Identical to the initial briefing selection, losing the distinction between requesting details and committing to the mission. - done.
- [x] station_14:081 - Accept the tank elimination mission - Same loss of distinction between briefing selection and acceptance. - done.
- [x] station_18:015 - Oddeye asks how Rain survived when her previous unit disappeared - "that mission you survived with your previous unit" can imply the unit survived alongside her, muddying the setup for Rain's account. - done.
- [x] station_27:045 - Another team takes whichever mission is declined - "The mission you leave" sounds unnatural in Falcon's otherwise measured briefing. - done.
- [x] station_27:066 - Another team takes whichever mission is declined - The repeated briefing has the same awkward phrasing. - done.
- [x] station_31:043 - Rachel seems to have said something to Rain - "Something juicy" adds speculation where Oddeye is still wondering what was said at 048. - done.
- [x] station_33:023 - Champ drunkenly mistook the recruiters for fans - "Them" has no clear antecedent, making the autograph joke slightly harder to follow. - done.
- [x] station_36:018 - Oddeye wonders whether her one reproach could really have made David happy - "that one remark" sounds detached for someone reliving a painful reunion. - done.
- [x] tactics_38:050 - Rain's former captain is now one of the Numbers - "The former captain of your unit" could mean the predecessor to [v0]. Explicitly connect Lancer to Rain's previous unit. - done.
- [x] tactics_40:023 - Lich trails off about Rain's compatibility - "Anybody like that's" makes the ominous hint sound generic and awkward. Keep Rain as the focus without completing the thought. - done.
- [x] tactics_42:035 - Rain wonders whether Lancer can even put up a proper fight anymore - "the way you used to" softens her dismay at his repeated retreats into nostalgia for his former abilities. - done.
- [x] tactics_43:032 - Dragoon learned that all the hostages had been executed - "The researchers told me they had all been executed" momentarily suggests the researchers themselves were executed. Clarify the referent at this emotional turning point. - done.
- [x] tactics_47:055 - Oddeye draws out David's name in affectionate protest - The plain "David?" loses the playful delivery that contrasts with her anguished scream in the next entry. - done.
- [x] tactics_50:027 - Destruction of either vehicle means defeat - "Lost" creates ambiguity when the successful ending explicitly has Rain lose track of Aisha's intact vehicle. - done.
- [x] tactics_55:026 - The Sweeper Leader hesitates before reporting defeat - The consecutive ellipses read like duplicated punctuation in English. - done.
- [x] station_58:030 - Abduction and murder disguised as suicide - On the non-Rachel route, only Falcon's death has been reported. The plural "killed them" extends the staged suicide claim to the missing base staff. - done.
- [x] tactics_59:015 - We're already doing that, sir! - Marine B's strained insistence and deference are muted, weakening the shift to outright panic at :017. - done.
- [x] tests/test_gfx.py - only the headers have a check on which pixels a redraw changed. Add a before/after check of every clear rectangle (the skill's `rectcover.py`, or asserts) for each picture of `tools/gfx.py`, exceptions noted. - done (decoded from the rebuilt ROM; 10 exceptions, D26).
- [x] Pilot caption "Joe the Apache": the panel under the portrait holds about 12 letters, so its end is clipped (the original clips "Joe the Apach" too). Shorten the caption alone, or leave it. - ruled out: the original clips it the same way (D25).
- [x] hanger:054 - Choose a trading partner - stiff prompt; try "Who will you trade with?[n][v6]". - done.
- [x] hanger:055 - Choose the item to get in exchange - stiff prompt; try "What will you take for this?[n][v6]". - done.
- [x] tactics_06:003 - Turn limit in the defeat condition - "turns run out" is awkward; try "[v0]'s unit is shot down or you run out of turns." (chapter 07 needs its story pass again). - done.
