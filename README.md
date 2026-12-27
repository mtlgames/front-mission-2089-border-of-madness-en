# Front Mission 2089: Border of Madness English translation

Unofficial English fan translation of **Front Mission 2089: Border of Madness** (Nintendo DS, Square Enix, 2008): the
source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | State |
|---|---|
| Dialogue, story, mission briefings | English |
| Menus, setup screens, system messages | English |
| Parts, weapons, skills: names and descriptions | English |
| Name entry | English |
| Text drawn as pictures (headers, buttons, mission cards, banners) | English; the small Japanese subtitle under the English logo is removed |

Tested in the DeSmuME emulator, not on real hardware. Progress: [docs/status.md](docs/status.md).

Base ROM: `Front Mission 2089 - Border of Madness.nds`, game code YFLJ, 67,108,864 bytes, CRC32 `03BAFA3D`,
MD5 `e965ed696171d327656dac3adf6c6221`, SHA-1 `2e89b8351f125025dcd148e2be4f6b2fc8a16f95`.

## What's here

| Path | What it is |
|---|---|
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/front-mission-2089-border-of-madness-en
cd front-mission-2089-border-of-madness-en
pip install ndspy pillow pytest
# copy your dump to: rom/Front Mission 2089 - Border of Madness.nds
#   (67108864 bytes, SHA-1 2e89b8351f125025dcd148e2be4f6b2fc8a16f95; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/fm2089bom_en.nds
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Square Enix's and is included only so
the translation can be checked against it. Front Mission 2089: Border of Madness is (c) Square Enix; this project is not
affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
