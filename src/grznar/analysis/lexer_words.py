"""

Word and character tables used by the lexer

"""

import string

LETTERS = set(string.ascii_letters + "_")
DIGITS = set(string.digits)
WHITESPACE = set(" \t\r\n")

FILLER_WORD = "PROSTE"

# words that may appear only inside a multi-word keyword
CONTINUATION_WORDS: dict[str, str] = {
    "NA": "JDEM NA TO",
    "TO": "JDEM NA TO",
    "VOLE": "HOTOVO VOLE",
}

# number words
UNITS: dict[str, int] = {
    "jedna": 1, "jeden": 1, "jedno": 1, "dva": 2, "dve": 2, "tri": 3, "ctyri": 4,
    "pet": 5, "sest": 6, "sedm": 7, "osm": 8, "devet": 9,
}
TEENS: dict[str, int] = {
    "deset": 10, "jedenact": 11, "dvanact": 12, "trinact": 13, "ctrnact": 14,
    "patnact": 15, "sestnact": 16, "sedmnact": 17, "osmnact": 18, "devatenact": 19,
}
TENS: dict[str, int] = {
    "dvacet": 20, "tricet": 30, "ctyricet": 40, "padesat": 50,
    "sedesat": 60, "sedmdesat": 70, "osmdesat": 80, "devadesat": 90,
}
# hundreds written as two words
HUNDRED_FORMS: dict[str, set[str]] = {
    "ste": {"dve"},
    "sta": {"tri", "ctyri"},
    "set": {"pet", "sest", "sedm", "osm", "devet"},
}
NUMBER_WORDS = (
    {"nula", "sto", "tisic", "tisice"} | set(UNITS) | set(TEENS) | set(TENS) | set(HUNDRED_FORMS)
)
