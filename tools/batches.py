"""Translation batches (docs/translator-brief.md): split untranslated text, check translator output, merge it back.

    python -X utf8 tools/batches.py split [--size 3500]   work/tl/bNNN.tsv and build/terms_bNNN.txt for untranslated JP
    python -X utf8 tools/batches.py check [bNNN ...] [--overflow-out FILE]   a batch's output; with no batch, all
                                                          shipped English; FILE: only the lines over their box, for
                                                          a fit agent to shorten and `fix` to apply
    python -X utf8 tools/batches.py merge bNNN ... [--overwrite]   check, then write the English into script/
    python -X utf8 tools/batches.py fix FILE [--dry] [--since PAIRS]   review fixes, id<TAB>English rows from any
                                                          batches: check, then overwrite (--dry: check only); --since:
                                                          skip and list rows whose English changed after that pairs file
                                                          (default: the work/review/ one FILE is named after, as
                                                          fix_b012.tsv for b012.txt; `--since none` turns it off)
    python -X utf8 tools/batches.py lint                  whole script: check, and every JP line has English or a
                                                          script/keep_jp.txt line "id reason" (the one-command check)
    python -X utf8 tools/batches.py pairs bNNN ... --out FILE [--lang2 FIELD]   reviewer pairs file, +-2 context lines;
                                                          --lang2 also lists each entry's FIELD (the existing translation)
    python -X utf8 tools/batches.py chapters [--synopsis docs/synopsis.md] [--out work/qa/story/chapters]
                                                          one story-pass file per chapter, in story order
    python -X utf8 tools/batches.py fit "text" [--box GROUP | --id ID]   width per line against that box's limit;
                                                          --id: that entry's limit and every check, as check runs them
    python -X utf8 tools/batches.py unreviewed            shipped English differing from docs/reviewed.tsv; exit 1 if any
    python -X utf8 tools/batches.py approve               after a review: record in docs/reviewed.tsv the lines whose
                                                          current text a reviewer read (work/); `review.py rest` reviews
                                                          what is left
    python -X utf8 tools/batches.py terms                 names and term families in 2+ batches missing from glossary.md

Copied from the skill's assets/batches.py. Fit the ADAPTER section to this game's text format; the rest is shared.
script/ holds the English as translators write it; tools/layout.py adds the speaker's row and wraps it in the build.
Batch TSV: id, speaker, form, limit, JP.Output: work/tl/bNNN.out.tsv, id<TAB>English, every id once, same order
(or bNNN.out.json, one {"id": "English"} object in the same order).
"""
import csv
import functools
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import build
import fit as fit_lint
import layout
import msg

ROOT = Path(__file__).resolve().parents[1]
TL = ROOT / "work/tl"
SCRIPT = ROOT / "script"
GLOSSARY = ROOT / "glossary.md"
MAX_ENTRIES = 150
STUB = 6  # a multi-line entry's last line shorter than this is an orphaned word
JAPANESE = re.compile(r"[぀-ヿ一-鿿]")
BLANK = " 　"

# ---- ADAPTER: this game's text format ----
TOKEN = re.compile(r"\[[^\]\n]*\]")  # control codes and placeholders; must survive translation
FREE = {"[n]", "[se1]"}  # [se1]: Result's typing click, one per character. Layout codes the English may place freely; one ending in ":" frees every argument ("{pause:")
VARIABLE = r"\[v\d+\]"  # a number the game draws: "1st" comes out as "1th"
# variables holding a name: outside typed dialogue the game can drop one, or the text after it, that the Japanese starts a
# row with and the English doesn't (docs/re/text.md). Not [v5] [v8], the paints: seen whole behind a label
NAME_VARS = {f"[v{n}]" for n in (0, 1, 6, 9, 10, 12, 14, 15)}
PRINTF = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[cdiouxXeEfgGs]")  # sprintf'd text: EN keeps JP's conversions in order
HONORIFICS = {"さん": "-san", "くん": "-kun", "君": "-kun", "ちゃん": "-chan", "様": "-sama"}  # D1: kept
NEWLINE = "[n]"  # how the script writes a line break inside en, e.g. "[nl]"
PADS = set()  # codes that draw a blank cell (e.g. "[F4]"): placed freely, and count as blanks in the leading-blank check
WIDTH_UNIT = "chars"  # "bytes" when a limit is a byte budget (one-byte English in an SJIS/UTF-8 slot)
LISTS = set()  # box groups whose line breaks separate records (place lists, "NAME LVn" rows): EN keeps JP's line count
# script/*.csv and *.tsv: this game's header name for each field; a file without the id and jp columns
# (a name map, a lookup table) is not script and is skipped.
COLUMNS = {"id": "id", "jp": "jp", "en": "en", "max": "max", "speaker": "speaker", "box": "box", "dup": "dup"}
ENTRIES = "entries"  # script/*.json: a list of entries, or an object holding it under this key ("strings"); an object
# without the key (a width table) is skipped

_KEY = {}  # id(entry) -> (entry, its key): id, or file:id when the id repeats across script files; holding the
# entry keeps its id from being reused by another dict


def docs():
    """(path, doc, entries) per script file (JSON list / {"entries": [...]}, or CSV/TSV with COLUMNS);
    entries hold id, jp, en, and optionally speaker, box, max, dup."""
    loaded = []
    for path in sorted((p for ext in ("json", "csv", "tsv") for p in SCRIPT.rglob(f"*.{ext}")),
                       key=lambda p: (re.findall(r"^(?:station|tactics)_(\d+)", p.stem), p.stem)):  # story by mission
        if path.suffix == ".json":
            doc = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(doc, dict) and ENTRIES not in doc:  # a config beside the script (yggdra's windows.json)
                continue
            entries = doc[ENTRIES] if isinstance(doc, dict) else doc
        else:
            with open(path, encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f, **dialect(path))
                doc = {"fields": reader.fieldnames or [], "rows": list(reader)}
            if COLUMNS["id"] not in doc["fields"] or COLUMNS["jp"] not in doc["fields"]:
                continue
            entries = []
            for row in doc["rows"]:
                e = {k: row[c] for k, c in COLUMNS.items() if c in row and row[c] is not None}
                e.setdefault("en", "")
                if "max" in e:
                    e["max"] = int(e["max"]) if e["max"].strip().isdigit() else 0
                e["_row"] = row  # merge writes the English back here
                entries.append(e)
        loaded.append((path, doc, entries))
    files = Counter(i for _, i in {(p.stem, e["id"]) for p, _, es in loaded for e in es})  # files each id is in
    for path, doc, entries in loaded:
        for e in entries:
            _KEY[id(e)] = (e, f"{path.stem}:{e['id']}" if files[e["id"]] > 1 else e["id"])
    yield from loaded


def dialect(path):
    """TSV is plain tabs: csv's default quoting ate a quote opening a field (guardian: `"I'm starving!" she laughed`
    lost both quotes) and doubled the rest on write. CSV keeps standard quoting."""
    return dict(delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None) if path.suffix == ".tsv" else dict(delimiter=",")


def write_doc(path, doc):
    if path.suffix == ".json":
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, doc["fields"], lineterminator="\n", **dialect(path))
        w.writeheader()
        w.writerows(doc["rows"])


def needs_english(entry):
    """Only JP holding Japanese is "untranslated": codes and blanks ("[color][var][end]", 40 rows in tybo) or text
    already in English ("THE END") would be re-queued forever and fail lint. Add this game's non-text kinds here."""
    if build.group(entry) not in build.shown():  # docs/boxes.tsv: the game never draws it
        return False
    return bool(JAPANESE.search(TOKEN.sub("", entry.get("jp") or ""))) and not entry.get("en")


def group_of(entry):
    """Entries with the same value stay in one batch: fragments of one sentence, split around a drawn number."""
    return entry.get("dup") or entry["id"]


def entry_key(entry):
    """id; id@addr when the extractor records one; file:id when the id repeats across script files."""
    if "addr" in entry:
        return f"{entry['id']}@{entry['addr']}"
    known = _KEY.get(id(entry))
    return known[1] if known and known[0] is entry else entry["id"]


def limit_label(entry):
    """The box as a translator sees it: rows x characters for the English (the build wraps), the speaker row left out."""
    px, rows = build.boxes()[build.group(entry)]
    rows = max(rows, entry["jp"].count("[n]") + 1) if rows <= fit_lint.SCROLLS else \
        max(fit_lint.SCROLLS, entry["jp"].count("[n]") + 2)
    return f"{rows - bool(layout.speaker(entry))}x{px * 10 // 58}"


def batch_kind(entry):
    """Batches hold one kind: the story in slot order, or one file group."""
    return "story" if entry["box"] in ("station", "tactics") else entry["box"]


def batch_jp(entry):
    """The Japanese for a translator: no speaker row (the build adds it), breaks as " / "."""
    return layout.jp_body(entry).replace("[n]", " / ")


def lines(en):
    """The English as the box shows it, one string per line."""
    return TOKEN.sub("", en.replace(NEWLINE, "\n")).split("\n")


def width(line, entry):
    """One line's width in pixels of the game's font."""
    return layout.line_width(line, glyphs(), font(), entry.get("id"))


@functools.lru_cache
def glyphs():
    return msg.table()


@functools.lru_cache
def font():
    return fit_lint.english_font()


def width_problems(entry, en):
    """tools/fit.py's lint on this line: pixels and rows after the wrap."""
    if any(not encodable(c) for c in TOKEN.sub("", en)):  # reported by problems()
        return []
    return [p.split(": ", 1)[1] for p in fit_lint.problems([{**entry, "en": en}], build.boxes(), glyphs(), font())]


def moved_names(entry, en):
    """Name variables that start a row in the Japanese but not in the English, outside typed dialogue."""
    if entry.get("box") in layout.DIALOGUE:
        return []
    first, start = (set(re.findall(rf"(?:^|\[n\])({VARIABLE})", t)) for t in (entry["jp"], en))
    return [f"{v} must start a row, as in the JP" for v in sorted((first - start) & NAME_VARS) if v in en]


def story(synopsis):
    """[(chapter, [entries in story order])]: each `## heading` of the synopsis with a `scripts: GLOB ..` line (globs
    under script/, in story order). Replace when chapters split inside one script file or follow a route table."""
    out, heading = [], None
    for line in synopsis.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()  # "Who is who" has no scripts line: no empty chapter to review
        elif heading and line.lower().startswith("scripts:"):
            out.append((heading, []))
            for g in line.split(":", 1)[1].split():
                for path in sorted(SCRIPT.glob(g)):
                    doc = json.loads(path.read_text(encoding="utf-8"))
                    out[-1][1].extend(doc[ENTRIES] if isinstance(doc, dict) else doc)
    return out


def encodable(char):
    """ASCII but the backslash (it draws a yen sign), or a symbol of the game's font English text may use."""
    return " " <= char <= "~" and char != "\\" or char in "ⓍⓎⓁⓇ⚠∞—\ufe00Ø" \
        or "\u0370" <= char <= "\u04ff" and char in glyphs()  # part names in Greek and Cyrillic letters
# ---- end of ADAPTER ----


def kind(char):
    if "぀" <= char <= "ゟ":
        return "hiragana"
    if "゠" <= char <= "ヿ":
        return "katakana"
    if "一" <= char <= "鿿" or char == "々":
        return "kanji"
    return "other"


def has_term(jp, term):
    """term occurs as a whole kana or kanji run: ミン isn't in タイミング, くも isn't in ぼくも."""
    jp = jp.replace(" / ", "")
    if term not in jp:  # past 512 terms re's cache overflows and every call compiles: lint took minutes
        return False
    for m in re.finditer(re.escape(term), jp):
        a, b = m.start(), m.end()
        if (a == 0 or kind(jp[a - 1]) != kind(term[0])) and (b == len(jp) or kind(jp[b]) != kind(term[-1])):
            return True
    return False


def glossary():
    """[(JP forms, EN forms, avoid forms)] from glossary.md's | JP | EN | max | notes | Avoid | tables. The
    "## Phrasing (from play)" table (| Avoid | Prefer | why | from |, humanqa.py rule) gives ([], [prefer], avoid):
    no JP form, so its Avoid applies to every line."""
    rows = []
    if not GLOSSARY.exists():
        return rows
    phrasing = False
    for line in GLOSSARY.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            phrasing = line.strip() == "## Phrasing (from play)"
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if phrasing:
            if line.startswith("|") and cells[0] not in ("Avoid", "") and not set(cells[0]) <= set("-: "):
                rows.append(([], [cells[1]] if len(cells) > 1 and cells[1] else [],
                             [x.strip() for x in cells[0].split("/") if x.strip()]))
            continue
        if line.startswith("|") and len(cells) >= 2 and cells[0] not in ("JP", "") and not set(cells[0]) <= set("-: "):
            # commas too: "Bran, Plann" read as one form never matched, so the Avoid check passed silently
            avoid = [x.strip() for x in re.split(r"[/,]", cells[4]) if x.strip()] if len(cells) > 4 else []
            rows.append(([x.strip() for x in cells[0].split("/")], [x.strip() for x in cells[1].split("/")], avoid))
    return rows


def problems(entry, en, terms):
    """Every rule, on one line of English."""
    jp = layout.jp_body(entry)
    if entry.get("box", "").startswith("parts_"):  # named after the game's own Latin list (tools/parts_en.py)
        terms = []
    if not en.strip():
        return ["empty English"] if TOKEN.sub("", jp).strip(BLANK) else []  # blank padding stays blank
    out = []
    plain = TOKEN.sub("", en)
    if JAPANESE.search(plain):
        out.append("Japanese left in the English")
    if bad := sorted({c for c in plain if not encodable(c) and c != "\n" and not JAPANESE.match(c)}):
        out.append(f"unencodable characters {bad}")
    padded = [TOKEN.sub(lambda m: " " if m[0] in PADS else m[0], t) for t in (jp, en)]
    # PADS count only as leading: a centring pad code; trailing pads of a fixed-width field are the build's job
    for side, cut, (j, e) in (("leading", str.lstrip, padded), ("trailing", str.rstrip, (jp, en))):
        if cut(j, BLANK) != j and cut(e, BLANK) == e:  # a pad the layout needs was lost; an added one centres
            out.append(f"{side} blank differs from the JP")
    if re.search(r"\\u[0-9a-fA-F]{4}", en) or "\t" in en:
        out.append("escape sequence or tab in the English")
    # beet: descs padded with spaces to a measured wrap of 36 split words in a box that wraps at 38
    if re.search(r" {3,}", plain.strip(BLANK)) and not re.search(f"[{BLANK}]{{2,}}", jp):
        out.append("run of spaces inside the English (padding to force a wrap? use the line-break code)")
    want = Counter(t.lower() for t in TOKEN.findall(jp) if not free(t))  # [color 0f] == [color 0F]
    have = Counter(t.lower() for t in TOKEN.findall(en) if not free(t))
    if want != have:
        out.append(f"control codes differ: JP {dict(want)} EN {dict(have)}")
    # only where the JP has conversions: elsewhere an English "100%" is plain text (guardian, printed by shot)
    if (fmt := [c[-1] for c in PRINTF.findall(jp)]) and fmt != [c[-1] for c in PRINTF.findall(en)]:
        out.append(f"printf conversions differ: JP {fmt} EN {[c[-1] for c in PRINTF.findall(en)]}")
    if re.search(VARIABLE + r"(st|nd|rd|th)\b", en):
        out.append('ordinal suffix after a variable (write "No. [var]")')
    out += moved_names(entry, en)
    jp_plain = TOKEN.sub("", jp)
    en_terms = " ".join(TOKEN.sub(lambda m: " " if free(m[0]) else m[0], en).replace(NEWLINE, " ").split()).lower()
    for jps, ens, avoid in terms:
        hit = any(has_term(jp_plain, j) for j in jps)
        if hit and not any(" ".join(e.split()).lower() in en_terms for e in ens):
            out.append(f"glossary: {jps[0]} -> {ens[0]}")
        # only where the JP names the term: "Gang" the English word is no misspelt Gangr (gloria-union-en)
        if not jps:  # a Phrasing rule from play: any case, phrases that start or end in punctuation too
            out += [f"phrasing Avoid: {a}" + (f" (prefer {ens[0]})" if ens else "") for a in avoid
                    if re.search(rf"(?<!\w){re.escape(a)}(?!\w)", en, re.I)]
            continue
        out += [f"glossary Avoid: {a}" for a in avoid if (hit or not any(jps)) and re.search(rf"\b{re.escape(a)}\b", en)]
    # only right after a glossary name: お疲れさん, みなさん, 許さん are no honorifics (52 false hits on guardian);
    # a glossary row for name + honorific (a title: 海賊王様 | Pirate King) rules that pair itself
    names = [j for jps, _, _ in terms for j in jps]
    for jp_form, en_form in HONORIFICS.items():
        if any(n + jp_form in jp_plain and n + jp_form not in names for n in names) and en_form.lower() not in en.lower():
            out.append(f"honorific {jp_form} needs {en_form}")
    if entry.get("box") in LISTS and len(lines(en)) != len(lines(jp)):  # a reflow joined records: blank rows in game
        out.append(f"list has {len(lines(en))} lines, JP {len(lines(jp))}")
        return out + width_problems(entry, en)
    return out + width_problems(entry, en) + stub(en, jp)


def free(token):
    return token == NEWLINE or token in FREE or token in PADS or any(f.endswith(":") and token.startswith(f) for f in FREE)


def stub(en, jp=""):
    """An orphaned last word of a wrapped paragraph ("vũ / trụ."). Not one: a line holding a variable (it draws a
    name or number), punctuation only ("...."), a line after a finished sentence, one not starting lowercase (a cry
    "Huh?", a name, a line under a speaker label), or a fixed layout whose JP last line is as short ("Attack / up")."""
    shown = [line.strip() for line in lines(re.sub(VARIABLE, "\0", en)) if line.strip()]
    if len(shown) < 2 or len(shown[-1]) >= STUB:
        return []
    jp_shown = [line.strip(BLANK) for line in lines(jp) if line.strip(BLANK)]
    if len(jp_shown) > 1 and len(jp_shown[-1]) <= STUB:
        return []
    last, prev = shown[-1], shown[-2]
    if "\0" in last or not re.search(r"\w", last) or prev[-1] in ".!?…‼:" or not last[0].islower():
        return []
    return [f"stub last line {last!r}"]


def index():
    result = {}
    for _, _, entries in docs():
        for e in entries:
            key = entry_key(e)
            if key in result:
                raise ValueError(f"duplicate batch key {key!r}: repeated within one file: supply a unique addr or adapt entry_key")
            result[key] = e
    return result


def read_tsv(path):
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def existing():
    return sorted(TL.glob("b[0-9][0-9][0-9].tsv"))


def split(size):
    """Numbers on from the last batch and leaves out ids already batched, so a repeat run can't duplicate work."""
    index()  # reject ambiguous ids before writing any batches
    TL.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    taken = {r[0] for p in existing() for r in read_tsv(p)}
    n = max((int(p.stem[1:]) for p in existing()), default=0)
    groups = {}
    for _, _, entries in docs():
        for e in entries:
            # merge copies a repeated line's English to its "dup" entries
            if needs_english(e) and not e.get("dup") and entry_key(e) not in taken:
                groups.setdefault(group_of(e), []).append(e)
    batches, cur, chars = [], [], 0
    for group in groups.values():
        c = sum(len(TOKEN.sub("", e["jp"])) for e in group)
        if cur and (chars + c > size or len(cur) + len(group) > MAX_ENTRIES or batch_kind(cur[0]) != batch_kind(group[0])):
            batches.append(cur)
            cur, chars = [], 0
        cur += group
        chars += c
    if cur:
        batches.append(cur)
    terms = glossary()
    for batch in batches:
        n += 1
        name = f"b{n:03d}"
        path = TL / f"{name}.tsv"
        if path.exists():
            sys.exit(f"{path} already exists")
        rows = [f"{entry_key(e)}\t{layout.speaker(e)}\t{build.group(e)}\t{limit_label(e)}\t{batch_jp(e)}"
                for e in batch]
        path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        jps = " ".join(TOKEN.sub("", e["jp"]) for e in batch)
        used = [(j, ens[0]) for jpl, ens, _ in terms for j in jpl if has_term(jps, j)]
        # the user's phrasing rulings (glossary Phrasing table): every batch, checked by check
        never = [f"never write\t{a}" + (f"  (write: {ens[0]})" if ens else "") for jpl, ens, av in terms if not jpl
                 for a in av]
        (ROOT / f"build/terms_{name}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used)
                                                      + "".join(f"{x}\n" for x in never)
                                                      or "(no glossary terms in this batch)\n", encoding="utf-8", newline="\n")
    print(f"{len(batches)} new batches in {TL}, {len(taken)} ids already batched")


def read_out(batch):
    """[(id, English)] from bNNN.out.tsv, else bNNN.out.json ({"id": "English"}); [] when neither exists."""
    tsv, js = TL / f"{batch}.out.tsv", TL / f"{batch}.out.json"
    if tsv.exists():
        return [(r[0], "\t".join(r[1:])) for r in read_tsv(tsv)]
    if not js.exists():
        return []
    rows = list(json.loads(js.read_text(encoding="utf-8")).items())
    if bad := [k for k, v in rows if not isinstance(v, str)]:
        sys.exit(f"{js}: values must be strings: {bad[:8]}")
    return rows


def check_batch(batch, entries, terms):
    want = [r[0] for r in read_tsv(TL / f"{batch}.tsv")]
    rows = read_out(batch)
    bad = []
    if [r[0] for r in rows] != want:
        got = [r[0] for r in rows]
        dup = sorted(i for i, c in Counter(got).items() if c > 1)
        bad.append(f"ids differ: missing {sorted(set(want) - set(got))[:8]} extra {sorted(set(got) - set(want))[:8]} "
                   f"duplicate {dup[:8]} (order must match too)")
    for eid, en in rows:
        if eid in entries:
            bad += [f"{eid}: {p}: {en!r}" for p in problems(entries[eid], en, terms)]
    return bad, dict(rows)


def merge(new, overwrite):
    """Refuses to replace different English unless told to, before anything is written. Repeats of a line ("dup") get
    its English too, unless `new` names them."""
    new = {entry_key(e): new[e["dup"]] for _, _, es in docs() for e in es if e.get("dup") in new} | new
    if not overwrite:
        for _, _, entries in docs():
            for e in entries:
                if entry_key(e) in new and e.get("en") and e["en"] != new[entry_key(e)]:
                    sys.exit(f"{e['id']} would lose {e['en']!r}: pass --overwrite if that is meant")
    changed = 0
    for path, doc, entries in docs():
        touched = False
        for e in entries:
            if entry_key(e) in new and e.get("en") != new[entry_key(e)]:
                if "_row" in e:
                    e["_row"][COLUMNS["en"]] = new[entry_key(e)]
                else:
                    e["en"] = new[entry_key(e)]
                    if "status" in e:  # a format without the field doesn't get one per merged entry
                        e["status"] = "done"
                touched = True
                changed += 1
        if touched:
            write_doc(path, doc)
    print(f"merged: {changed} entries changed")


def name_pairs(entries):
    """name:000-107 are Latin names, name:108-215 the same people in Japanese: what each pair draws must agree (an entry
    without English draws the original). The third list, the captions in overlay 3, takes its names from these in the
    build (build.pilot_captions; test_build.py compares them)."""
    def drawn(e):
        return build.letters(build.latin_name(e))
    # name:000 (NoPilot) / name:108 (Rick) are not a pair
    pairs = [(entries[f"name:{n:03d}"], entries[f"name:{n + 108:03d}"]) for n in range(1, 108)]
    return [f"{a['id']} / {b['id']}: paired names differ: {drawn(a)} / {drawn(b)}" for a, b in pairs if drawn(a) != drawn(b)]


def check_all(entries, terms, strict):
    """All shipped English; strict (lint) also fails JP with no English unless script/keep_jp.txt lists it."""
    bad = [f"{i}: {p}: {e['en']!r}" for i, e in entries.items() if e.get("en") for p in problems(e, e["en"], terms)]
    bad += name_pairs(entries)
    if strict:
        path = SCRIPT / "keep_jp.txt"
        rows = [line.split(None, 1) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        keep = {r[0] for r in rows if r and not r[0].startswith("#")}
        bad += [f"keep_jp.txt: {r[0]}: no reason" for r in rows if len(r) == 1 and not r[0].startswith("#")]
        bad += [f"{i}: no English (if meant, add `{i} <reason>` to script/keep_jp.txt)" for i, e in entries.items()
                if needs_english(e) and i not in keep and e["id"] not in keep]
    print(f"{len(entries)} entries, {len(bad)} problems")
    print("\n".join(bad[:200]))
    return 1 if bad else 0


def overflow(path, rows, entries):
    """id, limit, problem, JP, English for each line over its box: the fit agent's whole input, nothing that fits."""
    out = [f"{i}\t{limit_label(entries[i])}\t{'; '.join(w)}\t{entries[i]['jp']}\t{en}" for i, en in rows
           if i in entries and en and (w := width_problems(entries[i], en))]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(r + "\n" for r in out), encoding="utf-8", newline="\n")
    print(f"{len(out)} lines over their box to {path}")


def digest(en):
    return hashlib.sha1(en.encode("utf-8")).hexdigest()[:10]


def stale(rows, since):
    """Rows whose English changed after the pairs file `since` was written (script first, else the batch output it
    showed), and the fresh rest; a row the pairs file didn't cover counts as fresh."""
    seen = dict(r[:2] for r in read_tsv(ROOT / f"{since}.hashes"))
    now = {k: v for p in existing() for k, v in read_out(p.stem)}
    now.update((k, e["en"]) for k, e in index().items() if e.get("en"))
    old = [r for r in rows if r[0] in seen and now.get(r[0], "") != r[1] and digest(now.get(r[0], "")) != seen[r[0]]]
    return old, [r for r in rows if r not in old]


def reviewed(name):
    """The pairs file a fix file's name points to (fix_b012.tsv -> work/review/b012.txt), or None: story, polish and
    term fixes come from no pairs file and are never held back."""
    stems = [p.name[:-len(".txt.hashes")] for p in (ROOT / "work/review").glob("*.txt.hashes")]
    hits = [s for s in stems if re.search(rf"(?<![A-Za-z0-9]){re.escape(s)}(?![A-Za-z0-9-])", Path(name).stem)]
    return f"work/review/{max(hits, key=len)}.txt" if hits else None


def approved():
    """docs/reviewed.tsv, committed: key -> digest of the English a reviewer read. Written only by approve()."""
    path = ROOT / "docs/reviewed.tsv"
    return dict(read_tsv(path)) if path.exists() else {}


def unreviewed(entries):
    """{key: entry} of shipped English that is not the text docs/reviewed.tsv holds (a clone has no more evidence)."""
    ok = approved()
    return {k: e for k, e in entries.items() if e.get("en") and ok.get(k) != digest(e["en"])}


def evidence(entries):
    """Keys whose current English a reviewer read, per the local reports under work/: a pairs file with a report, a
    chapter whose report was written about its present text, or a repeat ("dup") of such a line with the same English."""
    read = set()
    for h in (ROOT / "work/review").glob("*.txt.hashes"):
        md = h.with_name(h.name[:-len(".txt.hashes")] + ".md")
        if md.exists() and md.stat().st_size:
            read |= {tuple(r[:2]) for r in read_tsv(h)}
    for p in (ROOT / "work/qa/story/chapters").glob("*.txt"):
        sha = ROOT / "work/qa/story/reviews" / f"{p.stem}.sha1"
        if sha.exists() and sha.read_text() == hashlib.sha1(p.read_bytes()).hexdigest():
            read |= {(k, digest(en)) for k, en in re.findall(r"(?m)^>> (\S+) \|.*\n   (.*)", p.read_text(encoding="utf-8"))}
    seen = {k for k, e in entries.items() if e.get("en") and (k, digest(e["en"])) in read}
    return seen | {k for k, e in entries.items() if e.get("dup") in seen and entries[e["dup"]].get("en") == e.get("en")}


def approve(entries):
    """Records in docs/reviewed.tsv every line whose current English has evidence (or is already recorded)."""
    ok, seen = approved(), evidence(entries)
    rows = {k: digest(e["en"]) for k, e in entries.items()
            if e.get("en") and (k in seen or ok.get(k) == digest(e["en"]))}
    (ROOT / "docs/reviewed.tsv").write_text("".join(f"{k}\t{v}\n" for k, v in sorted(rows.items())),
                                            encoding="utf-8", newline="\n")
    left = list(unreviewed(entries))
    print(f"{len(rows)} lines approved; {len(left)} unreviewed: {left[:20]}")
    return 1 if left else 0


def parts_pairs(entries, out):
    """Reviewer file for part descriptions (tools/parts_en.py writes them by rule): each different first row (name and
    type, "+1" left off), each different pattern of stat rows, and whole every entry whose numbers differ from the JP's."""
    def split_up(text):
        first, *rest = unicodedata.normalize("NFKC", re.sub("[\ufe00-\ufe0f]", "", text)).split("[n]")
        head, plus = re.sub(r" ?\+\d+", "", first), re.findall(r"\+\d+", first)
        return head, " / ".join(re.sub(r"\d+", "#", r) for r in rest), plus + re.findall(r"\d+", " ".join(rest))
    heads, stats, odd = {}, {}, []
    for k, e in entries.items():
        (jh, js, jn), (eh, es, en) = split_up(e["jp"]), split_up(e["en"])
        heads.setdefault((jh, eh), []).append(k)
        stats.setdefault((js, es), []).append(k)
        if jn != en:
            odd.append(k)
    text = [f"# {len(entries)} part descriptions by pattern; numbers and +N compared by script, {len(odd)} differ (listed whole)"]
    for title, rows in (("First rows", heads), ("Stat rows (# = a number)", stats)):
        text.append(f"## {title}")
        text += [f">> {ks[0]} | x{len(ks)} | {j}\n   {e}" for (j, e), ks in rows.items()]
    text += ["## Numbers differ"] + [f">> {k} | | {entries[k]['jp']}\n   {entries[k]['en']}" for k in odd]
    write_pairs(out, text, {k: e["en"] for k, e in entries.items()})


def write_pairs(out, text, shown):
    """The pairs file, and beside it the English each reviewed line had, so `fix --since` won't put a fix over a line
    edited after the review."""
    text.append(f"## END - {len(shown)} entries")  # reviewers stop after one Read pass; this tells them they did
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    (out.parent / f"{out.name}.hashes").write_text("".join(f"{k}\t{digest(v)}\n" for k, v in sorted(shown.items())),
                                                   encoding="utf-8", newline="\n")
    print(f"{len(shown)} entries to {out}")


def unreviewed_pairs(size=250):
    """work/review/ui_NN.txt for everything unreviewed() lists -> the files."""
    left, folder, files = unreviewed(index()), ROOT / "work/review", []
    parts = {k: e for k, e in left.items() if e["box"].startswith("parts_help")}
    plain = [k for k in left if k not in parts]
    jobs = [set(plain[i:i + size]) for i in range(0, len(plain), size)]
    boxes = sorted({e["box"] for e in parts.values()})
    by_file = [{k: e for k, e in parts.items() if e["box"] in boxes[i:i + 4]} for i in range(0, len(boxes), 4)]
    n = max((int(p.stem[3:]) for p in folder.glob("ui_[0-9][0-9].md")), default=0)
    for job in jobs + by_file:
        n += 1
        files.append(folder / f"ui_{n:02d}.txt")
        parts_pairs(job, files[-1]) if isinstance(job, dict) else pairs([], files[-1], want=job)
    return files


def pairs(names, out, lang2=None, want=()):
    """Reviewer pairs file: `>> id | JP` / EN for each batch entry (and each id of `want`), neighbours within 2 lines as
    context. EN is the batch output until the script holds something newer: after a merge and fixes it is old text."""
    want, new = set(want), {}
    for b in names:
        want |= {r[0] for r in read_tsv(TL / f"{b}.tsv")}
        made = max((f.stat().st_mtime for f in TL.glob(f"{b}.out.*")), default=0)
        new.update((k, (v, made)) for k, v in read_out(b))
    text, english = [], {}
    for path, _, entries in docs():
        keys, edited = [entry_key(e) for e in entries], path.stat().st_mtime
        for k, e in zip(keys, entries):
            v, made = new.get(k, ("", 0))
            english[k] = v if v and (made >= edited or not e.get("en")) else e.get("en") or ""
        show = sorted({j for n, k in enumerate(keys) if k in want for j in range(max(0, n - 2), min(len(keys), n + 3))})
        if show:
            text.append(f"## {path.relative_to(SCRIPT).as_posix()}")
        for j, n in enumerate(show):
            if j and n != show[j - 1] + 1:
                text.append("   ...")
            e, k = entries[n], keys[n]
            text.append(f"{'>>' if k in want else '  '} {k} | {layout.speaker(e)} | {batch_jp(e)}")
            text.append(f"   {english[k]}")
            if lang2:
                text.append(f"   [{lang2}] {e.get(lang2, '')}")
    write_pairs(out, text, {k: english.get(k, "") for k in want})
    return 0


def chapters(synopsis, out):
    """One file per chapter for the story pass, `>> id | speaker | JP` / EN in story order (story() maps them)."""
    out.mkdir(parents=True, exist_ok=True)
    placed, written = set(), set()
    for n, (name, entries) in enumerate(story(synopsis), 1):
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "chapter"
        path = out / f"{n:02d}_{slug}.txt"
        # a repeated line is written out too: the reviewer reads one or two chapters, not the one it repeats
        rows = [f">> {entry_key(e)} | {layout.speaker(e)} |{batch_jp(e)}"
                + (f" | same text as {e['dup']}" if e.get("dup") else "")
                + f"\n   {e.get('en') or '(drawn as in the original)'}\n" for e in entries if e.get("jp")]
        path.write_text("".join(rows) + f"## END - {len(rows)} entries\n", encoding="utf-8", newline="\n")
        placed |= {entry_key(e) for e in entries}
        written.add(path.name)
    lost = [k for k, e in index().items() if e["box"] in layout.DIALOGUE and k not in placed]
    stray = sorted(p.name for p in out.glob("*.txt") if p.name not in written)
    print(f"{len(written)} chapters in {out}")
    if stray:
        print(f"warning: old chapter files not written this run: {stray[:8]}")
    if lost:
        print(f"{len(lost)} entries in no chapter (add `scripts:` globs to {synopsis}): {lost[:8]}")
    return 1 if lost or not written else 0


def fit(text, box=None, key=None):
    """Dry run for translators: width per line against the limit of an entry in that box; with key, that entry's
    own limit and every check problems() runs (codes, glossary, stub against its JP), as check would see it."""
    entry = index().get(key) if key else next((e for e in index().values() if e.get("box") == box), None) if box else {}
    if entry is None:
        sys.exit(f"no entry {key!r}" if key else f"no entry has box {box!r}")
    for line in (layout.shown({**entry, "en": text}, glyphs(), font()) if entry else text).split("[n]"):
        print(f"{width(line, entry):5}  {line}")
    bad = problems(entry, text, glossary()) if key else width_problems(entry, text) + stub(text)
    print(f"limit {limit_label(entry) if entry else 'none'}: " + ("; ".join(bad) or "OK"))
    return 1 if bad else 0


def terms():
    """Katakana runs, 『』/「」 names and 弱/中/強, 小/中/大 families in 2+ batches that glossary.md lacks."""
    known = {j for jps, _, _ in glossary() for j in jps}
    seen, tiers = {}, {}
    for p in existing():
        jp = "\n".join(r[-1] for r in read_tsv(p))
        found = {t.strip("・") for t in re.findall(r"[ァ-ヺ][ァ-ヺー・]{2,}", jp)}
        found |= {a or b for a, b in re.findall(r"『([^』\n]{1,12})』|「([^」。、！？…\n]{1,12})」", jp)}
        for t in found - known:
            seen.setdefault(t, set()).add(p.stem)
        for stem, tier in re.findall(r"([ァ-ヺー]{2,}|[一-鿿]{2,})([弱中強小大])", jp):
            tiers.setdefault(stem, {}).setdefault(tier, set()).add(p.stem)
    for stem, by in tiers.items():
        for family in ("弱中強", "小中大"):
            got = [t for t in family if t in by]
            if len(got) > 1 and not any(stem in j for j in known):
                seen[f"{stem}{'/'.join(got)}"] = set().union(*(by[t] for t in got))
    rows = sorted(((len(b), t, sorted(b)) for t, b in seen.items() if len(b) > 1), key=lambda r: (-r[0], r[1]))
    for n, t, b in rows:
        print(f"{t}\t{n} batches\t{' '.join(b[:6])}")
    print(f"{len(rows)} terms in 2+ batches missing from {GLOSSARY.name}")
    return 0


def opt(args, flag, default=None):
    """The value after flag; both leave args."""
    if flag not in args:
        return default
    i = args.index(flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main(argv):
    if "-h" in argv or "--help" in argv:  # also `batches.py split --help`: never run a subcommand by accident
        print(__doc__)
        return 0
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], list(argv[1:])
    if cmd == "split":
        return split(int(args[args.index("--size") + 1]) if "--size" in args else 3500)
    if cmd == "terms":
        return terms()
    if cmd == "unreviewed":
        left = list(unreviewed(index()))
        print(f"{len(left)} shipped lines no reviewer has read: {left[:20]}")
        return 1 if left else 0
    if cmd == "approve":
        return approve(index())
    if cmd == "fit":
        box, key = opt(args, "--box"), opt(args, "--id")
        return fit(" ".join(args), box, key)
    if cmd == "chapters":
        return chapters(ROOT / opt(args, "--synopsis", "docs/synopsis.md"), ROOT / opt(args, "--out", "work/qa/story/chapters"))
    if cmd == "pairs":
        out, lang2 = opt(args, "--out"), opt(args, "--lang2")
        if not out or not args:
            sys.exit(__doc__)
        return pairs(args, ROOT / out, lang2)
    if cmd == "fix":  # a reviewer's corrections across batches: merge takes only whole batches
        dry, since = "--dry" in args, opt(args, "--since")
        names = [a for a in args if a != "--dry"]
        if len(names) != 1:
            sys.exit(__doc__)
        rows = [(r[0], "\t".join(r[1:])) for r in read_tsv(ROOT / names[0])]
        since = since or reviewed(names[0])
        if since and since != "none":
            old, rows = stale(rows, since)
            if old:
                print(f"{len(old)} rows skipped, English changed since {since} was reviewed (review them again; "
                      "--since none writes them anyway):")
                print("\n".join(f"  {i}" for i, _ in old))
        entries, terms_ = index(), glossary()
        bad = [f"{i}: {p}: {en!r}" for i, en in rows
               for p in (problems(entries[i], en, terms_) if i in entries else ["unknown id"])]
        print(f"{names[0]}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if not bad and not dry:
            merge(dict(rows), True)
        return 1 if bad else 0
    overwrite = "--overwrite" in args
    over = opt(args, "--overflow-out")
    names = [a for a in args if a != "--overwrite"]
    entries, terms_ = index(), glossary()
    if over:
        overflow(ROOT / over, [r for b in names for r in read_out(b)] if names else
                 [(i, e.get("en", "")) for i, e in entries.items()], entries)
    if cmd == "lint" or cmd == "check" and not names:
        return check_all(entries, terms_, cmd == "lint")
    if cmd not in ("check", "merge") or not names:
        sys.exit(__doc__)
    failed = 0
    for batch in names:
        bad, rows = check_batch(batch, entries, terms_)
        failed += bool(bad)
        print(f"{batch}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if cmd == "merge" and not bad:
            merge(rows, overwrite)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
