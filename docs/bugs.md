# Bugs from the agent playtest (release candidate)

release.py stops on an unticked line. Fixed or `waived: reason`. Every mission 00-59 except 40 and 47 (no base screen)
was played to at least its base screen; unit and system menus only on some.

- [x] base_00 - text - period after the hero name not drawn (the engine drops a lone glyph after a variable; layout.py pads it)
- [x] base_27-35 - wording - "Rain is listening." while you talk to them - city_common:024
- [x] base_00 - wording - Quarters menu "Other" beside "Other topics" - common:023
- [x] base_30 - wording - "Helping with the Story" for press assistance - mission_name:030
- [x] base_30 - wording - "Rachel...-san" - station_31:003 (now a question, so the hesitation reads; -san stays, D1)
- [x] base_42 - wording - "drive away the prototype" - station_43:069
- [x] base_38 - wording - "He would like..." with no referent - station_39:061/063
- [x] base_50 - wording - "I was right. We must never do that again" - tactics_51:009
- [x] base_45 - wording - "That them...?" - tactics_46:001
- [x] base_56 - waived: the germ/pinhead and "Us -heads" lines are the ruled pun (D16, synopsis) - tactics_57:004/005/009
- [x] base_24 - wording - two parenthesised thoughts run together - station_25:047
- [x] base_16 - wording - "Hangar door" capital - tactics_17:004
- [x] base_17 - waived: "Down all enemies" vs "Shoot down all enemies": the longer form needs a fifth row, the box has four
- [x] base_23 - waived: no one can be talked to on M-20 in the original either (no TALK tag, A does nothing)
- [x] base_18 - waived: "Huffman island" is the original game's own map picture
