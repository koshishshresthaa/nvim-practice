#!/usr/bin/env python3
"""Daily drill generator for the Neovim practice course.

Builds a fresh, randomised practice file from the skills of the lessons
that are already ticked in PROGRESS.txt.

    python3 tools/drill.py            create a NEW variation, print its path
    python3 tools/drill.py --last     print the path of the most recent drill
"""

import datetime
import pathlib
import random
import re
import sys
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
DRILLS = ROOT / "drills"

FRUITS = [
    "apple",
    "banana",
    "cherry",
    "mango",
    "papaya",
    "orange",
    "grape",
    "lemon",
    "melon",
    "peach",
    "plum",
    "kiwi",
]
ANIMALS = [
    "otter",
    "falcon",
    "badger",
    "heron",
    "lynx",
    "walrus",
    "gecko",
    "bison",
    "marmot",
    "raven",
]
NAMES = [
    "anna",
    "ben",
    "cara",
    "dev",
    "emma",
    "finn",
    "gita",
    "hari",
    "ines",
    "jon",
    "kira",
    "leo",
]
VARS = [
    "total",
    "count",
    "index",
    "buffer",
    "result",
    "payload",
    "offset",
    "cursor",
    "record",
    "token",
]
FUNCS = [
    "load",
    "save",
    "parse",
    "render",
    "fetch",
    "merge",
    "filter",
    "validate",
    "export",
    "resolve",
]
CITIES = [
    "Kathmandu",
    "Pokhara",
    "Lisbon",
    "Oslo",
    "Kyoto",
    "Lima",
    "Nairobi",
    "Hanoi",
    "Quito",
    "Tallinn",
]
INTRUDERS = ["HELICOPTER", "SPAGHETTI", "VOLCANO", "TROMBONE", "PENGUIN"]
WRONG_RIGHT = [
    ("green", "blue", "The sky is {} today."),
    ("seven", "four", "Two plus two is {}."),
    ("Monday", "Sunday", "The week ends on {}."),
    ("cold", "hot", "Fresh coffee is {}."),
    ("slow", "fast", "Neovim makes editing {}."),
    ("square", "round", "A wheel is {}."),
    ("north", "south", "Penguins live in the far {}."),
]
STEPS = [
    [
        "Boil the water",
        "Add the tea bag",
        "Wait three minutes",
        "Pour into a cup",
        "Drink",
    ],
    [
        "Create a branch",
        "Write the code",
        "Run the tests",
        "Commit",
        "Open a pull request",
    ],
    [
        "Open the file",
        "Find the bug",
        "Fix the bug",
        "Save the file",
        "Close the editor",
    ],
]
PY_FILES = ["pricing.py", "inventory.py", "report.py", "main.py"]
PY_SYMBOLS = [
    ("apply_tax", "report.py"),
    ("line_total", "pricing.py"),
    ("available_items", "report.py"),
    ("is_available", "inventory.py"),
    ("load_items", "main.py"),
    ("order_total", "main.py"),
    ("find_item", "main.py"),
]


def ex(day, skill, instr, lines, expect, hint):
    return {
        "day": day,
        "skill": skill,
        "instr": instr,
        "lines": lines,
        "expect": expect,
        "hint": hint,
    }


# ---------------------------------------------------------------- week 1


def t_append(r):
    names = r.sample(NAMES, 3)
    city = r.choice(CITIES)
    lines = ["My colleague is called", "We met in", "The third name is"]
    ends = [names[0], city, names[2]]
    return ex(
        1,
        "Insert at end of line",
        ["Finish each sentence with the word shown under EXPECT."],
        lines,
        [f"{a} {b}" for a, b in zip(lines, ends)],
        "A  type the word  Esc",
    )


def t_insert_word(r):
    word = r.choice(["really", "truly", "very", "quite"])
    animal = r.choice(ANIMALS)
    return ex(
        1,
        "Insert in the middle",
        [f'Insert the word "{word}" before the word "clever".'],
        [f"The {animal} is clever."],
        [f"The {animal} is {word} clever."],
        "move onto the c of clever, i, type, Esc",
    )


def t_typos(r):
    sentence = f"the {r.choice(ANIMALS)} watched the {r.choice(ANIMALS)} near the river"
    words = sentence.split()
    idx = r.sample([i for i, w in enumerate(words) if len(w) > 3], 3)
    broken = list(words)
    for n, i in enumerate(idx):
        w = broken[i]
        p = r.randrange(1, len(w) - 1)
        if n % 2 == 0:
            broken[i] = w[:p] + w[p] + w[p:]  # doubled letter -> x
        else:
            repl = r.choice([c for c in "qzxvk" if c != w[p]])
            broken[i] = w[:p] + repl + w[p + 1 :]  # wrong letter -> r
    return ex(
        3,
        "Fix single characters",
        ["Three words are broken. Fix them with x and r only."],
        [" ".join(broken)],
        [sentence],
        "x deletes a character, r{letter} replaces one",
    )


def t_open_line(r):
    start = r.randrange(1, 6)
    seq = [start + i for i in range(5)]
    missing = r.choice(seq[1:4])
    lines = [f"item {n}" for n in seq if n != missing]
    return ex(
        3,
        "Open a new line",
        ["One number is missing from the sequence. Add its line in the right place."],
        lines,
        [f"item {n}" for n in seq],
        "o opens a line below, O above",
    )


def t_intruders(r):
    items = r.sample(FRUITS, 5)
    bad = r.sample(INTRUDERS, 2)
    lines = list(items)
    for b in bad:
        lines.insert(r.randrange(1, len(lines)), b)
    return ex(
        4,
        "Delete lines",
        ["Delete the two lines that are not fruit."],
        lines,
        items,
        "dd",
    )


def t_reorder(r):
    steps = r.choice(STEPS)
    numbered = [f"{i + 1}. {s}" for i, s in enumerate(steps)]
    shuffled = list(numbered)
    i = r.randrange(0, len(shuffled) - 1)
    shuffled[i], shuffled[i + 1] = shuffled[i + 1], shuffled[i]
    j = r.choice([k for k in range(len(shuffled)) if k not in (i, i + 1)])
    moved = shuffled.pop(j)
    shuffled.insert(0 if j else len(shuffled), moved)
    return ex(
        4,
        "Move lines",
        ["Put the steps back in order using dd and p (or ddp)."],
        shuffled,
        numbered,
        "dd cuts the line, p pastes it below the cursor, P above",
    )


def t_duplicate(r):
    f = r.choice(FUNCS)
    n = r.randrange(3, 6)
    return ex(
        4,
        "Copy and paste lines",
        [f"Make this line appear {n} times in total."],
        [f"run_{f}()"],
        [f"run_{f}()"] * n,
        f"yy then {n - 1}p",
    )


def t_delete_words(r):
    extra = r.sample(INTRUDERS, 2)
    a, b = r.sample(ANIMALS, 2)
    good = f"The {a} and the {b} share the same forest."
    bad = f"The {a} {extra[0]} and the {b} share {extra[1]} the same forest."
    return ex(
        4,
        "Delete words",
        ["Delete the two UPPERCASE words."],
        [bad],
        [good],
        "cursor on the first letter of the word, dw",
    )


# ---------------------------------------------------------------- week 2


def t_change_word(r):
    picks = r.sample(WRONG_RIGHT, 3)
    return ex(
        6,
        "Change a word",
        ["One word in each sentence is wrong. Change it (see EXPECT)."],
        [s.format(w) for w, _, s in picks],
        [s.format(g) for _, g, s in picks],
        "cursor on the first letter of the word: cw  new word  Esc",
    )


def t_change_rest(r):
    v = r.sample(VARS, 2)
    n = r.sample(range(10, 99), 2)
    return ex(
        6,
        "Change to end of line",
        ["Replace everything after the = with the value in EXPECT."],
        [
            f"{v[0]} = some old value that is far too long",
            f"{v[1]} = another value nobody wants",
        ],
        [f"{v[0]} = {n[0]}", f"{v[1]} = {n[1]}"],
        "cursor after the = : C  new value  Esc",
    )


def t_ci_quote(r):
    v = r.sample(VARS, 3)
    new = r.sample(CITIES, 3)
    lines = [
        f'{v[0]} = "replace this whole string"',
        f'{v[1]} = "and this one, however long it is"',
        f'{v[2]} = "the cursor can be anywhere inside"',
    ]
    return ex(
        7,
        "Change inside quotes",
        ["Replace the text inside the quotes. Do not start at the first quote."],
        lines,
        [f'{a} = "{b}"' for a, b in zip(v, new)],
        'ci"  new text  Esc',
    )


def t_brackets(r):
    f = r.sample(FUNCS, 3)
    a = r.sample(VARS, 4)
    return ex(
        7,
        "Text objects with brackets",
        [
            "Line 1: empty the brackets.  Line 2: change the arguments to  x, y.",
            "Line 3: delete the brackets AND their contents.",
        ],
        [
            f"{f[0]}({a[0]}, {a[1]}, {a[2]})",
            f"{f[1]}({a[1]}, {a[3]})",
            f"{f[2]}({a[0]})",
        ],
        [f"{f[0]}()", f"{f[1]}(x, y)", f"{f[2]}"],
        "di(    ci(    da(",
    )


def t_daw(r):
    bad = r.sample(["extra", "useless", "surplus"], 2)
    a = r.choice(ANIMALS)
    return ex(
        7,
        "Delete a word cleanly",
        ["Remove the two unnecessary words without leaving double spaces."],
        [f"The {bad[0]} {a} crossed the {bad[1]} road."],
        [f"The {a} crossed the road."],
        "cursor anywhere on the word: daw",
    )


def t_dip(r):
    a = r.sample(FRUITS, 3)
    return ex(
        7,
        "Paragraph object",
        ["Delete the middle paragraph with one command."],
        [
            f"{a[0]} one",
            f"{a[0]} two",
            "",
            "DELETE this paragraph",
            "all three lines",
            "of it",
            "",
            f"{a[2]} one",
            f"{a[2]} two",
        ],
        [f"{a[0]} one", f"{a[0]} two", "", f"{a[2]} one", f"{a[2]} two"],
        "cursor inside the paragraph: dap",
    )


def t_till(r):
    v = r.sample(VARS, 2)
    n = r.sample(range(2, 60), 2)
    return ex(
        8,
        "Change up to a character",
        ["Replace the value between = and ; using a t motion."],
        [f"int {v[0]} = wrong_value_here;", f"int {v[1]} = another_wrong_one;"],
        [f"int {v[0]} = {n[0]};", f"int {v[1]} = {n[1]};"],
        "cursor on the first letter of the value: ct;  new value  Esc",
    )


def t_delete_till(r):
    f = r.sample(FUNCS, 2)
    a = r.sample(VARS, 3)
    return ex(
        8,
        "Delete up to a character",
        ["Remove the LAST argument (and the comma before it) on each line."],
        [f"{f[0]}({a[0]}, {a[1]}, {a[2]})", f"{f[1]}({a[1]}, {a[0]})"],
        [f"{f[0]}({a[0]}, {a[1]})", f"{f[1]}({a[1]})"],
        "f, (then ; if needed) to reach the last comma, then dt)",
    )


def t_dot(r):
    v = r.sample(VARS, 5)
    lines = [f"let {x} = {i}" for i, x in enumerate(v)]
    return ex(
        9,
        "The dot command",
        ["Add a semicolon to the end of every line. Type it only ONCE."],
        lines,
        [x + ";" for x in lines],
        "A;  Esc   then  j .  j .  j .",
    )


def t_cgn(r):
    old, new = r.sample(VARS, 2)
    f = r.sample(FUNCS, 2)
    lines = [f"{old} = {f[0]}()", f"{old} = {f[1]}({old})", f"print({old})"]
    return ex(
        9,
        "Rename with search and dot",
        [f'Rename "{old}" to "{new}" everywhere in the block.'],
        lines,
        [x.replace(old, new) for x in lines],
        f"cursor on {old}: *  then  cgn {new} Esc  then  . . .",
    )


def t_block_prefix(r):
    items = r.sample(FRUITS, 5)
    return ex(
        10,
        "Visual block insert",
        ['Add "- " in front of all five lines in ONE edit.'],
        items,
        [f"- {x}" for x in items],
        "Ctrl-v (Ctrl-q in Windows Terminal), 4j, I, type '- ', Esc",
    )


def t_block_column(r):
    names = r.sample(NAMES, 4)
    tag = r.choice(["XX", "##", "??"])
    return ex(
        10,
        "Visual block delete",
        [f"Delete the {tag} column from every line."],
        [f"{i + 1} {tag} {n}" for i, n in enumerate(names)],
        [f"{i + 1}  {n}" for i, n in enumerate(names)],
        "cursor on the first character of the column: Ctrl-v, 3j, l, d",
    )


def t_indent(r):
    f = r.choice(FUNCS)
    v = r.sample(VARS, 2)
    body = [f"{v[0]} = 1", f"{v[1]} = {v[0]} + 1", f"return {v[1]}"]
    return ex(
        10,
        "Indent a selection",
        ["Indent the three body lines once (one press of >)."],
        [f"def {f}():"] + body,
        [f"def {f}():"] + ["  " + b for b in body],
        "V, 2j, >",
    )


# ---------------------------------------------------------------- week 5


def t_percent(r):
    f = r.sample(FUNCS, 2)
    v = r.sample(VARS, 3)
    return ex(
        21,
        "Matching brackets",
        ["Delete the outer call's bracket group, from ( to its matching )."],
        [f"{v[0]} = {f[0]}({f[1]}({v[1]}, [1, 2]), {v[2]})"],
        [f"{v[0]} = {f[0]}"],
        "cursor on the first ( : d%",
    )


def t_case_numbers(r):
    v = r.choice(VARS)
    n = r.randrange(10, 80)
    k = r.randrange(3, 9)
    return ex(
        22,
        "Case and numbers",
        [
            "Line 1: make the constant name uppercase.",
            f"Line 2: increase the number by {k} without retyping it.",
        ],
        [f"max_{v}_size = 100", f"retries = {n}"],
        [f"MAX_{v.upper()}_SIZE = 100", f"retries = {n + k}"],
        f"gUiw     {k} Ctrl-a",
    )


def t_join_move(r):
    a = r.sample(ANIMALS, 3)
    return ex(
        22,
        "Join and move lines",
        [
            "Join the first two lines into one sentence, then move the LAST line to the top."
        ],
        [
            f"The {a[0]} sleeps",
            "all day long.",
            f"The {a[1]} hunts at night.",
            f"FIRST: the {a[2]}",
        ],
        [
            f"FIRST: the {a[2]}",
            f"The {a[0]} sleeps all day long.",
            f"The {a[1]} hunts at night.",
        ],
        "J joins. Alt-k moves the current line up.",
    )


def t_registers(r):
    new = r.choice(CITIES)
    return ex(
        23,
        "Registers",
        [
            "Copy the word on line 1 and paste it over BOTH words OLD."
        ],
        [new, "The first OLD and the second OLD."],
        [new, f"The first {new} and the second {new}."],
        'yiw, go to OLD: viw p, go to next OLD: viw "0p  (or use P instead of p both times)',
    )


def t_substitute(r):
    y1 = r.randrange(2019, 2024)
    y2 = y1 + r.randrange(1, 4)
    months = ["01", "02", "03"]
    lines = [f"report-{y1}-{m}.csv  backup-{y1}-{m}.csv" for m in months]
    return ex(
        24,
        "Substitute in a selection",
        [f"Change every {y1} to {y2} in the three lines with one command."],
        lines,
        [x.replace(str(y1), str(y2)) for x in lines],
        f"V, 2j, :s/{y1}/{y2}/g Enter",
    )


def t_global(r):
    level = r.choice(["DEBUG", "TRACE"])
    msgs = r.sample(FUNCS, 6)
    lines = []
    for i, m in enumerate(msgs):
        lines.append(f"{level if i % 2 else 'INFO '} {m} finished")
    return ex(
        24,
        "Delete matching lines",
        [f"Delete every {level} line with one command."],
        lines,
        [x for x in lines if not x.startswith(level)],
        f"select the block: V, 5j, :g/{level}/d Enter",
    )


def t_macro_assign(r):
    items = r.sample(FRUITS, 5)
    nums = [r.randrange(1, 40) for _ in items]
    prefix = r.choice(["price", "stock", "count"])
    return ex(
        25,
        "Macro",
        [
            f"Turn every line into   {prefix}_name = number   by recording ONE macro and replaying it."
        ],
        [f"{a} {b}" for a, b in zip(items, nums)],
        [f"{prefix}_{a} = {b}" for a, b in zip(items, nums)],
        f"qa 0 w i{prefix}_ Esc e a =  Esc j q   then 4@a   (w skips the arrow)",
    )


def t_macro_checklist(r):
    tasks = r.sample(
        [
            "write tests",
            "fix the bug",
            "update docs",
            "open pull request",
            "review code",
            "deploy to staging",
            "tag the release",
        ],
        5,
    )
    return ex(
        25,
        "Macro with a count",
        ["Turn every line into a checklist item:   - [ ] task"],
        tasks,
        [f"- [ ] {t}" for t in tasks],
        "qa 0 w i- [ ]  Esc j q   then 4@a",
    )


def t_numbering(r):
    v = r.sample(VARS, 5)
    return ex(
        25,
        "Increasing numbers",
        ["Make the indexes count up 0, 1, 2, 3, 4 without typing any digit."],
        [f"{x} = row[0]" for x in v],
        [f"{x} = row[{i}]" for i, x in enumerate(v)],
        "select lines 2 to 5 (V, 3j), then g Ctrl-a",
    )



# ---------------------------------------------------------------- extra early-lesson drills

MISSING = [
    "The {a} sleeps under the old wooden bridge.",
    "Every morning the {a} walks slowly to the river.",
    "My friend {n} bought three fresh {f}s at the market.",
    "The small {a} quietly watched the big {b} all night.",
    "Yesterday {n} finally fixed the broken garden gate.",
]
ORDINALS = {2: "second", 3: "third", 4: "fourth"}


def t_missing_word(r):
    full = r.choice(MISSING).format(a=r.choice(ANIMALS), b=r.choice(ANIMALS), n=r.choice(NAMES).title(),
                                    f=r.choice(FRUITS))
    words = full.split()
    i = r.randrange(2, len(words) - 1)
    broken = " ".join(words[:i] + words[i + 1:])
    return ex(1, "Insert a missing word", [f'The word "{words[i]}" is missing. Put it back (see EXPECT).'],
              [broken], [full], "move onto the first letter of the word AFTER the gap, i, type the word and a space, Esc")


def t_word_hop(r):
    words = r.sample(FRUITS + ANIMALS, 8)
    n = r.randrange(3, 8)
    marked = list(words)
    marked[n - 1] = "*" + marked[n - 1]
    return ex(2, "Hop by words (counted w)",
              [f"Put a * directly in front of word number {n}. Get there with ^ and ONE counted w."],
              [" ".join(words)], [" ".join(marked)], f"^   {n - 1}w   i*   Esc")


def t_line_ends(r):
    a, b = r.sample(ANIMALS, 2)
    lines = [f"the {a} crossed the river", f"the {b} stayed behind"]
    return ex(2, "Line start and end (^ and $)",
              ["Add  START:  before the first word and  :END  after the last word of each line. "
               "Reach the start with ^ (try 0 as well and see the difference)."],
              lines, [f"START: {x} :END" for x in lines], "^  i  START:  space  Esc      A  space  :END  Esc")


def t_relative_jump(r):
    words = r.sample(FRUITS + ANIMALS, 9)
    k = r.randrange(3, 9)
    expect = list(words)
    expect[k] = words[k] + " <-- found"
    return ex(2, "Relative line jump",
              [f'Put the cursor on the first line of the block. Jump to "{words[k]}" in ONE move (read its '
               f"relative number, then number + j) and add   <-- found   at its end."],
              words, expect, f"{k}j   A  space  <-- found  Esc")


def t_back_words(r):
    words = r.sample(FRUITS + ANIMALS, 7)
    k = r.randrange(2, 5)
    marked = list(words)
    marked[-k] = "#" + marked[-k]
    return ex(2, "Backwards by words (counted b)",
              [f"Put a # in front of the {ORDINALS[k]} word from the END. Use $ and ONE counted b."],
              [" ".join(words)], [" ".join(marked)], f"$   {k}b   i#   Esc")


def t_prefix_suffix(r):
    tasks = r.sample(["write tests", "fix the login bug", "update the docs", "review the pull request",
                      "clean the build folder"], 3)
    return ex(3, "Insert at line start and end (I and A)",
              ["Add  TODO:  at the start and  (today)  at the end of every line. No walking: I and A."],
              tasks, [f"TODO: {t} (today)" for t in tasks], "I  TODO:  space  Esc      A  space  (today)  Esc")


def t_append_after(r):
    a, b, c = r.sample(ANIMALS, 3)
    return ex(3, "Append after the cursor (a)",
              ["Make the three animal names plural by adding an s. Use e to reach the end of the word, then a."],
              [f"I saw three {a} and five {b} near two {c}."], [f"I saw three {a}s and five {b}s near two {c}s."],
              "cursor on the word:  e   a  s  Esc")


def t_delete_to_end(r):
    v = r.sample(VARS, 3)
    n = r.sample(range(2, 90), 3)
    junk = r.sample(["# remove this old comment", "# TODO delete everything from here", "# nobody needs this"], 3)
    return ex(4, "Delete to end of line (D)", ["Remove the comment at the end of each line (the # and everything after)."],
              [f"{a} = {b} {c}" for a, b, c in zip(v, n, junk)], [f"{a} = {b}" for a, b in zip(v, n)],
              "cursor on the # :  D")


def t_swap_chars(r):
    a, b = r.sample([w for w in ANIMALS + FRUITS if len(w) >= 5], 2)

    def swap(w):
        i = r.randrange(1, len(w) - 2)
        while w[i] == w[i + 1]:
            i = (i % (len(w) - 2)) + 1
        return w[:i] + w[i + 1] + w[i] + w[i + 2:]

    return ex(4, "Swap two characters (xp)", ["Two words have two letters in the wrong order. Fix each with xp."],
              [f"The {swap(a)} ate a ripe {swap(b)} today."], [f"The {a} ate a ripe {b} today."],
              "cursor on the first of the two swapped letters:  xp")


TEXT_TEMPLATES = [
    t_missing_word, t_word_hop, t_line_ends, t_relative_jump, t_back_words,
    t_prefix_suffix, t_append_after, t_delete_to_end, t_swap_chars,
    t_append,
    t_insert_word,
    t_typos,
    t_open_line,
    t_intruders,
    t_reorder,
    t_duplicate,
    t_delete_words,
    t_change_word,
    t_change_rest,
    t_ci_quote,
    t_brackets,
    t_daw,
    t_dip,
    t_till,
    t_delete_till,
    t_dot,
    t_cgn,
    t_block_prefix,
    t_block_column,
    t_indent,
    t_percent,
    t_case_numbers,
    t_join_move,
    t_registers,
    t_substitute,
    t_global,
    t_macro_assign,
    t_macro_checklist,
    t_numbering,
]

# ---------------------------------------------------------------- missions (weeks 3, 4, 6)


def missions(r):
    f1, f2 = r.sample(PY_FILES, 2)
    sym, sym_file = r.choice(PY_SYMBOLS)
    word = r.choice(ANIMALS)
    n = r.randrange(10, 99)
    return [
        (
            11,
            "Files and buffers",
            f"Open playground/{f1} and playground/{f2} with Space Space, typing at most 4 letters each. "
            f"Flip between them 5 times with Space b b, then close both with Space b d.",
        ),
        (
            12,
            "Explorer",
            f"In the explorer create playground/{word}.txt, rename it to {word}_notes.txt, then delete it.",
        ),
        (
            13,
            "Project search",
            f'Use Space / to find every line containing "{sym}". Open the match in {sym_file}, '
            f"then bring the results back with Space s R.",
        ),
        (
            13,
            "Find a key",
            f'Use Space s k to find the key for "{r.choice(["Zoom", "Lazygit", "Rename", "Format"])}".',
        ),
        (
            14,
            "Splits and terminal",
            f"Show {f1} on the left and {f2} on the right. Zoom the left one and restore it. "
            f"Run  python3 playground/main.py  in the built-in terminal, then close the split.",
        ),
        (
            15,
            "Code navigation",
            f"In playground/{sym_file} put the cursor on {sym}, jump to its definition (gd), list its references (gr), "
            f"and come back with Ctrl-o.",
        ),
        (
            15,
            "Rename a symbol",
            f"Rename {sym} to {sym}_v2 with Space c r, save all files (:wa), check the result with Space /, "
            f"then rename it back.",
        ),
        (
            16,
            "lazygit",
            f"Add a comment line to playground/{f1}. In lazygit stage it and commit it as "
            f"[config]: PROJ-{n} drill commit. Then undo the commit with z.",
        ),
        (
            17,
            "Hunks",
            f"Make three separate changes in playground/{f1}. Walk them with ]h, preview each with Space g h p, "
            f"reset the middle one with Space g h r, then reset the whole file with Space g h R.",
        ),
        (
            18,
            "Branches",
            f"In lazygit create bugfix/PROJ-{n}-{word}, commit a one-line change, switch back to main, "
            f"merge the branch and delete it.",
        ),
        (
            19,
            "Claude Code review",
            f"Ask Claude Code to add a docstring example to {sym}. Review it with Space g d, "
            f"then reject it with Space g h r or commit it from lazygit.",
        ),
        (
            26,
            "Project replace",
            f'With Space s r replace "item" with "{word}" in *.py, read the preview, apply it, '
            f"inspect with Space g d, then discard everything in lazygit.",
        ),
        (2, "tmux: detach and attach",
         "Detach from tmux (Ctrl-b d), run  tmux ls,  and come back with  ./practice tmux."),
        (3, "tmux: panes and zoom",
         f"Go to the shell pane (Ctrl-b Right), run  echo {word},  return to Neovim (Ctrl-b Left), "
         f"then zoom Neovim and unzoom it (Ctrl-b z twice)."),
        (5, "tmux: split and close",
         "From the shell pane split left / right (Ctrl-b %), run  date  in the new pane, "
         "then close it (Ctrl-b x, y)."),
        (7, "tmux: windows",
         f"Create a new window (Ctrl-b c), rename it to {word} (Ctrl-b ,), switch back and forth with "
         f"Ctrl-b p / Ctrl-b n, then close it with  exit."),
        (9, "tmux: scroll and search",
         f"In the shell pane run  seq 1 400,  enter scroll mode (Ctrl-b [), search for {n * 3} with /, "
         f"jump to the top with g, then leave with q."),
        (12, "tmux: resize and layouts",
         'Split the shell pane top / bottom (Ctrl-b "), make the top pane taller (Ctrl-b, then hold Ctrl '
         "and tap Up), cycle layouts with Ctrl-b Space, then close the extra pane."),
        (17, "tmux: copy from a pane",
         "In the shell pane run  git log --oneline,  copy one whole line in scroll mode "
         "(Ctrl-b [, 0, Space, $, Enter) and paste it into Neovim with Ctrl-b ]."),
        (22, "tmux: sessions",
         f"Detach, create a second session with  tmux new -s {word},  switch back to practice with "
         f"Ctrl-b s, then kill the extra one with  tmux kill-session -t {word}."),
        (28, "tmux: your config",
         "Split with your own keys (Ctrl-b | and Ctrl-b -), check with pwd that the new pane opened in "
         "the same folder, then find one unfamiliar key in Ctrl-b ? and try it."),
    ]


# ---------------------------------------------------------------- assembly


def max_completed_day():
    progress = ROOT / "PROGRESS.txt"
    done = (
        [
            int(m.group(1))
            for m in re.finditer(
                r"^\s*\[[xX]\]\s+Day\s+(\d+)", progress.read_text(), re.MULTILINE
            )
        ]
        if progress.exists()
        else []
    )
    return max(done) if done else 0


def pick(r, pool, count, recent_cut):
    """Choose `count` items, about half from recently learned skills."""
    recent = [p for p in pool if p["day"] >= recent_cut]
    older = [p for p in pool if p["day"] < recent_cut]
    r.shuffle(recent)
    r.shuffle(older)
    chosen = recent[: (count + 1) // 2]
    chosen += older[: count - len(chosen)]
    if len(chosen) < count:
        rest = [p for p in pool if p not in chosen]
        chosen += rest[: count - len(chosen)]
    seen, unique = set(), []
    for c in chosen:
        if c["skill"] not in seen:
            seen.add(c["skill"])
            unique.append(c)
    return sorted(unique, key=lambda c: c["day"])


PLAIN = {
    "Join and move lines", "Indent a selection", "Open a new line", "Hop by words (counted w)",
    "Line start and end (^ and $)", "Insert at line start and end (I and A)",
}


def choose(r, level, slots=8):
    """Pick drills that cover what has been learned: one from each of the five most
    recent lessons, then others from earlier lessons, most of them not yet covered."""
    by_day = {}
    for t in TEXT_TEMPLATES:
        day = t(random.Random(0))["day"]
        if day <= level:
            by_day.setdefault(day, []).append(t)
    days = sorted(by_day, reverse=True)
    chosen = [r.choice(by_day[d]) for d in days[:5]]
    per_day = {d: (1 if d in days[:5] else 0) for d in days}
    while len(chosen) < slots:
        # Next drill comes from the lesson that is least represented so far.
        open_days = [d for d in days if any(t not in chosen for t in by_day[d])]
        if not open_days:
            break
        fewest = min(per_day[d] for d in open_days)
        d = r.choice([d for d in open_days if per_day[d] == fewest])
        chosen.append(r.choice([t for t in by_day[d] if t not in chosen]))
        per_day[d] += 1
    everything = [t for d in days for t in by_day[d]]
    while len(chosen) < 6:  # very early: repeat skills with fresh content
        chosen.append(r.choice(everything))
    return sorted((t(r) for t in chosen), key=lambda e: e["day"])


def generate(date, level, variant=1):
    """Return the text of a drill for `date` covering lessons 1..level."""
    level = max(level, 1)
    r = random.Random(f"{date.isoformat()}-{variant}-{level}")
    exercises = choose(r, level)
    # One tmux mission and one editor mission, as soon as each is unlocked.
    unlocked_missions = [m for m in missions(r) if m[0] <= level]
    r.shuffle(unlocked_missions)
    tmux_m = [m for m in unlocked_missions if m[1].startswith("tmux")]
    other_m = [m for m in unlocked_missions if not m[1].startswith("tmux")]
    todo = sorted(tmux_m[:1] + other_m[: 2 if level >= 13 else 1])

    out = [
        f"DAILY DRILL - {date.strftime('%A %d %B %Y')}"
        + (f" (variation {variant})" if variant > 1 else ""),
        "=" * 46,
        f"Covers lessons 1 to {level}.  About 10 minutes.  No mouse, no arrow keys.",
        "",
        "Edit the lines marked -->  until they match EXPECT.",
        "Hints are at the very bottom. Scroll there only when you are stuck.",
        "",
    ]
    hints = []
    for n, e in enumerate(exercises, 1):
        out.append("-" * 78)
        out.append(f"DRILL {n} - {e['skill']}   (lesson {e['day']})")
        for line in e["instr"]:
            out += textwrap.wrap(line, 74, initial_indent="    ", subsequent_indent="    ")
        out.append("")
        if e["skill"] in PLAIN:
            # The arrow marker would get in the way of these edits.
            out.append("    (practise on the indented lines between the two markers)")
            out.append("    >>>")
            out += [f"    {line}" for line in e["lines"]]
            out.append("    <<<")
        else:
            out += [f"--> {line}" if line else "" for line in e["lines"]]
        out.append("")
        out.append("    EXPECT")
        out += [f"        {line}" for line in e["expect"]]
        out.append("")
        hints.append(f"    Drill {n}:  {e['hint']}")
    if todo:
        out.append("-" * 78)
        out.append(
            "MISSIONS - hands-on, outside this file (start with ./practice tmux)"
        )
        out.append("")
        for day, skill, text in todo:
            out.append(f"    [ ] {skill} (lesson {day})")
            words, line = text.split(), "        "
            for w in words:
                if len(line) + len(w) > 76:
                    out.append(line.rstrip())
                    line = "        "
                line += w + " "
            out.append(line.rstrip())
            out.append("")
    out.append("-" * 78)
    out.append("DONE?  Time yourself tomorrow and try to beat it.")
    out += [""] * 12
    out.append("HINTS (only if stuck)")
    out += hints
    out += ["", "vim: set nospell:"]
    return "\n".join(out) + "\n"


def drill_path(date, variant):
    return DRILLS / (
        f"{date.isoformat()}.txt"
        if variant == 1
        else f"{date.isoformat()}-{variant}.txt"
    )


def create(new=False, date=None):
    """Create today's drill (or the next variation) and return its path."""
    date = date or datetime.date.today()
    DRILLS.mkdir(exist_ok=True)
    level = max(max_completed_day(), 1)
    variant = 1
    while drill_path(date, variant).exists():
        variant += 1
    if not new and variant > 1:
        # Reuse today's latest drill, unless you have finished more lessons since.
        latest = drill_path(date, variant - 1)
        if f"Covers lessons 1 to {level}." in latest.read_text()[:400]:
            return latest
    path = drill_path(date, variant)
    path.write_text(generate(date, level, variant))
    return path


def latest():
    """The most recently created drill, or a new one if there is none."""
    files = sorted(DRILLS.glob("*.txt"), key=lambda f: f.stat().st_mtime) if DRILLS.exists() else []
    return files[-1] if files else create(new=True)


if __name__ == "__main__":
    print(latest() if "--last" in sys.argv else create(new="--same" not in sys.argv))
