"""English for parts_help_* (about 2,200 stat lines on a handful of patterns) -> script/, by rule instead of by batch.

    python -X utf8 tools/parts_en.py            fills empty entries only; prints every line it has no rule for
    python -X utf8 tools/parts_en.py --names    the Japanese -> Latin part names it goes by

A part's Latin name is the one its parts_menu_* entries carry most often: the two tables run one entry apart in places
(built-in weapons, late frames), so an index alone would pair a description with its neighbour's name.
"""
import collections
import functools
import json
import re
import sys
import unicodedata

import build
import fit
import layout
import msg

FRAMES = {"アーム": "Arm", "ボディ": "Body", "レッグ": "Legs"}
KINDS = {**FRAMES, "MG": "Machine Gun", "SG": "Shotgun", "FT": "Flamethrower", "MS": "Missile", "CN": "Cannon",
         "ライフル": "Rifle", "バズーカ": "Bazooka", "シールド": "Shield", "Mランチャー": "Missile Launcher",
         "Rランチャー": "Rocket Launcher", "ショットガン": "Shotgun", "キャノン": "Cannon", "打撃機構": "Arm Punch",
         "グレネード": "Grenade", "バルカン": "Vulcan", "RF": "Rifle", "BZ": "Bazooka", "ランチャー": "Launcher"}
TYPES = {"腕": "Arm", "胴体": "Body", "脚部": "Legs", "背部": "Backpack", "手武器": "Hand", "肩武器": "Shoulder",
         "COM": "Computer", "アイテム": "Item", "格": "Fight", "近": "Short", "遠": "Long", "盾": "Shield",
         "リペア機能": "Repair function"}
STATS = {"防": "Def", "HP": "HP", "的": "Hit", "重": "Weight", "出": "Power", "移": "Move", "攻": "Atk",
         "射程": "Range", "弾": "Ammo", "アイテム": "Items", "格闘": "Fight", "近": "Short", "遠": "Long", "回避": "Agility"}
FILES = "arm body bp cp grip ig ip item leg shoulder".split()
# where the vote is a tie, or no parts_menu_* entry belongs to the name
NAMES = {"ツィーゲライフルP": "ZIEGE P Rifle", "ヘキサファイアMkーII": "HEXAFIRE-MkII",
         "プロトタイプVPー6Gr": "SI Prototype", "イノーヴァ": "INNOVA", "シーキング": "SEAKING", "ガベル": "GAVEL", "バンヤン": "BANYAN", "コンラード": "CONRADO",
         "フェザント": "PHEASANT", "ギガス": "GIGAS", "コング": "K.O.N.G.", "プロトタイプ": "PROTOTYPE", "ビューレン": "BUREN",
         "クリントンタイプ": "CLINTON", "クリントン型": "CLINTON", "クリントン試作型": "PROTOTYPE",
         "T.C.K.アサルト": "T.C.K. ASSAULT", "T.C.K.強襲型": "T.C.K. ASSAULT", "ウルス": "OURS", "ゴッドウィット": "GODWIT",
         "TYPE301GOUSAlXM": "TYPE301 GOUSAI XM", "TYPE301GOUSAlXN": "TYPE301 GOUSAI XN",
         "TYPE301GOUSAlRS": "TYPE301 GOUSAI RS", "TYPEX/H": "TYPE-X H", "TYPEX/A": "TYPE-X A",
         "301TYPEXM": "TYPE301XM", "301TYPEXN": "TYPE301XN", "302TYPEXN": "TYPE302XN", "312TYPEXN": "TYPE312XN",
         "301TYPERS": "TYPE301RS", "レイヴン": "RAVEN", "レイヴンA": "RAVEN A", "レイヴンB": "RAVEN B", "レイヴンC": "RAVEN C",
         "レイヴンD": "RAVEN D", "レイヴンE": "RAVEN E", "ダミー": "Dummy", "グロップSPV": "GROPPE SPV",
         # built-in weapons shorten their frame's name
         "ゾラ": "ZOLA", "モス": "MOTH", "ハスキーIII": "HUSKY Mk.III", "ハスキーIV": "HUSKY Mk.IV", "ストークIV": "STORK Mk.IV",
         "ゼニスVSP": "ZENITH V-SP", "65式": "TYPE 65", "67式": "TYPE 67", "67式改": "TYPE 67C", "90式": "TYPE 90",
         "90X式": "TYPE 90X", "103式": "TYPE 103", "105式": "TYPE 105", "105式改": "TYPE 105C", "150式": "TYPE 150",
         "ダスラーアイアンクロウ": "DASLER Iron Claw", "ダスラークローII": "DASLER II Claw", "ダスラークローIII": "DASLER III Claw"}
ABBREVIATIONS = {"MG", "SG", "FT", "MS", "CN", "BZ", "RK"}  # a menu name's own kind: written out in the description


def plain(text):
    """Half-width, without the marks of second glyphs."""
    return re.sub(" +", " ", unicodedata.normalize("NFKC", re.sub("[\ufe00-\ufe0f]", "", text))).strip()


def latin(name):
    """A parts_menu_* name in ASCII without its +N: a small l stands for a capital I between capitals."""
    name = re.sub(r" ?\+\d+$", "", plain(name))
    letters = re.sub("[^A-Za-z]", "", name).replace("l", "")
    return name.replace("l", "I") if letters and letters.upper() == letters else name


def split(help_text):
    """(name, +N, kind of part in Japanese, rest) of a description; the name without its built-in or kind word."""
    name, _, rest = plain(help_text).partition(":")
    bonus = re.search(r"\+\d+$", name.strip())
    name = name.strip()[:bonus.start()].strip() if bonus else name.strip()
    kind = next((k for k in sorted(KINDS, key=len, reverse=True)
                 if name.endswith(k) and name != k), "")
    return re.sub("[ -]|内蔵", "", name[:len(name) - len(kind)]), bonus[0] if bonus else "", kind, rest


def rows(prefix, kind):
    return json.loads((build.ROOT / "script" / f"{prefix}_{kind}.json").read_text(encoding="utf-8"))


@functools.lru_cache
def names():
    """(frame or weapon, Japanese name) -> Latin name."""
    votes = collections.defaultdict(collections.Counter)
    for kind in FILES:
        if kind in ("ig", "ip"):  # built-in weapons carry their frame's name
            continue
        menu = {e["id"].split(":")[1]: e["jp"] for e in rows("parts_menu", kind)}
        for e in rows("parts_help", kind):
            i, name = e["id"].split(":")[1], split(e["jp"])[0]
            if i in menu and not i.endswith("b") and not re.search("[ぁ-んァ-ヶ一-龥]", menu[i]):
                votes[kind in ("arm", "body", "leg"), name][latin(menu[i])] += 1
    out = {}
    for key, v in votes.items():
        best = v.most_common(2)
        out[key] = NAMES.get(key[1]) or (best[0][0] if len(best) == 1 or best[0][1] > best[1][1] else None)
    return out


@functools.lru_cache
def font():
    return fit.english_font()


def english(jp):
    """The English of one description, or None when no rule covers it."""
    if plain(jp) == "ダミー":
        return "Dummy"
    name, bonus, kind, rest = split(jp)
    built_in = "内蔵" in jp
    if not (m := re.fullmatch(r"([^\[]+)\[n\](.+)", rest)):
        return None
    kinds = [TYPES.get(k) for k in re.split("[／/]", m[1])]
    pairs = re.findall(r"([^\d\s∞.×-]+) ([\d×∞.-]+)", m[2])
    label = names().get((built_in or kind in FRAMES, name)) or NAMES.get(name) or names().get((True, name))
    if None in kinds or not label or any(s not in STATS for s, _ in pairs) or " ".join(f"{a} {b}" for a, b in pairs) != m[2]:
        return None
    if kind and label.split()[-1] in ABBREVIATIONS:
        label = label.rsplit(" ", 1)[0]
    fitted = "Built-in" if built_in and kind != "打撃機構" else ""  # an arm punch always is
    title = " ".join(filter(None, (label, fitted, KINDS.get(kind), bonus)))
    stats = [f"{STATS[s]} {v.replace('×', 'x')}" for s, v in pairs]
    if kinds[0] == FRAMES.get(kind):  # "ZENITH Body: Body"
        kinds = kinds[1:]
    # two rows, like the original: the hangar's panel holds no more, and the battle adds a third for the ammo left
    fits = lambda row: layout.line_width(row, msg.table(), font()) <= build.boxes()["parts_help_arm"][0]
    mount = kinds[0] if kinds and kinds[0] in ("Hand", "Shoulder") else None
    short = " ".join(filter(None, (label, fitted and "Arm", KINDS.get(kind), bonus)))  # built into the arm, so "Arm Cannon"
    titles = [": ".join(filter(None, (t, "/".join(k)))) for t in (title, short) for k in (kinds, kinds[1:] if mount else kinds)]
    first = next(filter(fits, titles), None)
    second = next(filter(fits, (gap.join(stats) for gap in ("  ", " "))), None)
    return f"{first}[n]{second}" if first and second else None


def main():
    if "--names" in sys.argv:
        for (frame, jp), en in sorted(names().items()):
            print("frame" if frame else "other", jp, en or "?", sep="\t")
        return
    left = 0
    for kind in FILES:
        entries = rows("parts_help", kind)
        for e in entries:
            if e["en"] or build.group(e) not in build.shown() or not re.search("[ぁ-んァ-ヶ一-龥]", e["jp"]):
                continue
            e["en"] = english(e["jp"]) or ""
            if not e["en"]:
                left += 1
                print(e["id"], plain(e["jp"]))
        (build.ROOT / "script" / f"parts_help_{kind}.json").write_text(
            json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{left} lines without a rule")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
