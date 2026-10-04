# AGENTS.md – závazná pravidla pro AI agenty

Tento soubor je jediný zdroj pravdy pro všechny agenty (Claude Code, Codex, Copilot…).
Pravidla jsou závazná. „Musí“ a „nesmí“ znamenají přesně to.

## Projekt

Překladač jazyka Grznar++ (`.grz`) do PL/0 s vlastním interpretem, Python 3.12, jen
standardní knihovna. Semestrální práce KIV/FJP, autoři Jakub a Adam.

Pipeline: `analysis/` (`lexer.py → parser.py → semantics.py`) → `synthesis/` (`optimizer.py → generator.py`) → `interpreter.py`, spojuje je `cli.py`.

| Příkaz | Účel |
|---|---|
| `pytest` | testy včetně všech `examples/*.grz` |
| `ruff check` | lint |
| `python -m grznar <soubor.grz> [--slusne] [--vypis-instrukce] [--bez-optimalizace]` | spuštění |
| `python build.py` | build `dist/grznar.exe` (jen Windows, jen na pokyn) |

Skilly pro opakované úlohy jsou v `.claude/skills/` (branch-review, verify, new-example,
build-exe, sync-main). Jsou to obyčejné Markdown návody, použitelné i mimo Claude Code.

## Pravidla

### 1. Rozhraní

Rozhraní jsou `tokens.py`, `ast_nodes.py`, `symbol_table.py` a `instructions.py`. Upravovat je
může kdokoli, ale agent v odpovědi vždy vypíše, které další moduly změna ovlivní, a změna musí
být označená v PR.

### 2. Žádné generátory parserů

Zakázané jsou generátory parserů a parsovací knihovny (lark, ply, antlr, pyparsing apod.).
Parser je ručně psaný rekurzivní sestup. Runtime kód používá jen standardní knihovnu.

### 3. Kód musí jít obhájit

Žádné chytré zkratky, metaprogramování ani zbytečné abstrakce. Preferuj přímočarý kód,
který autor vysvětlí cvičícímu. U netriviálních částí (rekurzivní sestup, doplňování adres
skoků, výpočet báze, statické/dynamické řetězce…) agent v odpovědi stručně vysvětlí princip.

### 4. Jazyk v kódu a hlášky

- Kód je anglicky: názvy souborů a složek, identifikátory (`line`, `stack`, `SymbolTable`),
  komentáře a docstringy. Výjimkou je obsah `docs/` a názvy ukázkových programů `.grz`,
  které jsou česky.
- Interní výjimky, které nejsou určené uživateli (`NotImplementedError`, `assert`,
  chyby v samotném překladači), mají message anglicky.
- Texty pro uživatele jsou česky: chybové hlášky překladače, nápověda a přepínače CLI
  (`--slusne`, `--bez-optimalizace`).
- Uživatelské chybové hlášky jdou jen přes `errors.py` (`GrznarError` + `message`).
  Žádný `print` chybových textů jinde.
- Každý nový kód chyby musí mít hlášku v `MESSAGES_RUDE` i v `MESSAGES_POLITE`.

### 5. Nová jazyková konstrukce

Znamená vždy: aktualizaci `docs/gramatika.ebnf` a aspoň jeden příklad
(`examples/<nazev>.grz` + `.out`).

### 6. Architektura

Vstupní bod pro orientaci v projektu je `docs/architektura.md` (moduly, rozhraní, kam co patří).
Před větší změnou ho agent přečte. Když změna mění strukturu projektu nebo rozhraní,
agent v odpovědi navrhne úpravu `architektura.md`, ale sám ji provede jen na výslovné zadání.

### 7. Styl

- Typové anotace všude (parametry i návratové hodnoty).
- `dataclasses` pro data.
- `match` pro průchod AST a pro dispatch instrukcí.
- Žádné globální proměnné kromě konstant psaných velkými písmeny (`STACK_SIZE`).
- Každé `open()` má explicitně `encoding="utf-8"`. Kód musí fungovat na Windows, Linuxu
  i macOS, cesty jen přes `pathlib`.
- Každý modul začíná docstringem podle šablony (Role, Input, Output, Responsible for,
  Not responsible for). Když se mění zodpovědnost modulu, agent docstring aktualizuje.

### 8. Ověření

Po každé změně kódu agent bez ptaní spustí `pytest` a `ruff check` a výsledek uvede
v odpovědi. Build exe dělá jen na pokyn.

### 9. Git

- Agent bez pokynu necommituje, nepushuje a nemění větve.
- Větve se jmenují `<jmeno>/dev` (`jakub/dev`, `adam/dev`). Každý další souběžně
  rozpracovaný úkol dostane další číslo: `<jmeno>/dev2`, `<jmeno>/dev3`…
- Než agent založí nebo přepne větev, zeptá se, za koho pracuje (Jakub, nebo Adam),
  pokud to v konverzaci ještě nezaznělo.
- `<jmeno>/dev` je dlouhodobá větev. Po mergi PR do `main` se nezakládá nová, ale do dev
  se mergne `origin/main` a pokračuje se na ní.
- `<jmeno>/dev2`, `<jmeno>/dev3`… se zakládají vždy z `origin/main`, ne z jiné dev větve.
- Commit message česky ve tvaru `<oblast>: <co se mění>`, např. `lexer: rozpoznávání čísel`,
  `parser: cyklus vod...do`. Oblast je modul nebo `docs`, `testy`, `ci`.
- Do `main` se jde jen přes PR schválený druhým členem.

### 10. Konflikt s pravidlem

Když je požadavek v rozporu s pravidlem, agent pravidlo neobchází. Popíše konflikt
a navrhne řešení (např. „změna potřebuje upravit interpret – navrhuji tento diff, ať ho
Jakub/Adam zapracuje“).
