# Architektura překladače Grznar++

Orientace v repozitáři: co kde je, kdo komu co předává a kam sáhnout při změně.
Pravidla spolupráce jsou v [AGENTS.md](../AGENTS.md), gramatika v [gramatika.ebnf](gramatika.ebnf).

## Přehled

```
zdroj .grz
  │  analysis/
  ├─ lexer.py      text      → tokeny        (tokens.py)
  ├─ parser.py     tokeny    → AST           (ast_nodes.py)
  ├─ semantics.py  kontrola AST              (symbol_table.py)
  │  synthesis/
  ├─ optimizer.py  AST       → AST           (vypíná --bez-optimalizace)
  ├─ generator.py  AST       → instrukce     (instructions.py)
  └─ interpreter.py  provede instrukce, výstup na stdout
```

Všechno spojuje `cli.py`: přečte soubor, pustí fáze v tomto pořadí a zachytí `GrznarError`.

```
src/grznar/
  analysis/   lexer.py, tokens.py, parser.py, ast_nodes.py, symbol_table.py, semantics.py
  synthesis/  optimizer.py, instructions.py, generator.py
  interpreter.py, cli.py, errors.py, __main__.py
```

## Moduly

### analysis/

- **`tokens.py`** – definice `TokenType` a `Token` (typ, text, řádek, sloupec). Jen data, žádná logika.
- **`lexer.py`** – převádí text na seznam tokenů zakončený `EOF`, přeskakuje bílé znaky a komentáře
  a hlídá pozici. Neřeší, jestli tokeny dávají syntakticky smysl.
- **`parser.py`** – ručně psaný rekurzivní sestup, jedna metoda na jedno pravidlo gramatiky
  (`block` → `_block`). Staví AST a hlásí syntaktické chyby. Nekontroluje deklarace ani typy.
- **`ast_nodes.py`** – uzly AST jako dataclassy, všechny dědí z `Node` s pozicí (`line`, `column`).
  Jen data, žádná logika.
- **`symbol_table.py`** – `Symbol` a `SymbolTable` se zásobníkem rozsahů (`enter_scope`, `exit_scope`,
  `add`, `find`). Sama AST neprochází.
- **`semantics.py`** – prochází AST a kontroluje deklarace, rozsahy platnosti a typy. AST nemění
  a negeneruje kód.

### synthesis/

- **`optimizer.py`** – AST → ekvivalentní AST: skládání konstant a odstranění mrtvých větví.
  Nesmí změnit chování programu a nehlásí sémantické chyby (ty už řešila `semantics.py`).
- **`instructions.py`** – definice PL/0 instrukcí (`Op`, `OprCode`, `Instruction`) a jejich
  textová podoba pro `--vypis-instrukce`.
- **`generator.py`** – AST → seznam instrukcí: přidělování adres, generování skoků a jejich
  zpětné doplňování. Předpokládá, že AST prošel sémantikou, sám nic nekontroluje.

### Ostatní

- **`interpreter.py`** – zásobníkový stroj PL/0 (registry `p`, `b`, `t`), provede instrukce
  a vypisuje výstup programu na stdout. O zdrojovém kódu nic neví.
- **`cli.py`** – argumenty příkazové řádky, spuštění fází, výpis chyb na stderr, přepnutí
  stdout/stderr na UTF-8. Žádná logika překladu.
- **`errors.py`** – `GrznarError` a obě sady chybových hlášek. Jediné místo s texty chyb.
- **`__main__.py`** – vstupní bod pro `python -m grznar` a pro build exe.
- **`build.py`** (v kořeni) – build `dist/grznar.exe` Nuitkou, jen na Windows.

## Rozhraní

Tyto soubory sdílí víc modulů. Změna v nich se musí označit v PR (AGENTS.md, pravidlo 1).

| Rozhraní | Produkuje | Konzumuje |
|---|---|---|
| `tokens.py` | `lexer.py` | `parser.py` |
| `ast_nodes.py` | `parser.py`, `optimizer.py` (vrací nový AST) | `semantics.py`, `optimizer.py`, `generator.py` |
| `symbol_table.py` | `semantics.py` | `semantics.py`; `generator.py` zatím ne (viz níže) |
| `instructions.py` | `generator.py` | `interpreter.py`, `cli.py` (výpis) |

Otevřené otázky:

- `analyze()` zatím vrací `None`, takže se tabulka symbolů (včetně `Symbol.address`) ke generátoru
  nedostane. Je potřeba rozhodnout, jestli ji bude vracet, nebo si generátor povede vlastní.
- Instrukce nenesou pozici ve zdroji, takže běhová chyba v interpretu (např. dělení nulou)
  nemá jak vyplnit `line` a `column` v `GrznarError`.

## Kam co patří (kuchařka)

Soubory v pořadí, v jakém je upravovat.

**Nové klíčové slovo**
1. `docs/gramatika.ebnf`
2. `analysis/tokens.py` – nový člen `TokenType`
3. `analysis/lexer.py` – rozpoznání slova místo identifikátoru
4. `analysis/parser.py` – použití v příslušném pravidle
5. `tests/test_lexer.py`

**Nový příkaz nebo výraz**
1. `docs/gramatika.ebnf`
2. `analysis/tokens.py` + `analysis/lexer.py` – jen pokud jsou potřeba nové tokeny
3. `analysis/ast_nodes.py` – nový uzel
4. `analysis/parser.py` – nová metoda pro pravidlo
5. `analysis/semantics.py` – kontrola nového uzlu
6. `synthesis/optimizer.py` – aspoň průchod nového uzlu beze změny
7. `synthesis/generator.py` – generování kódu
8. `tests/test_parser.py`
9. `examples/<nazev>.grz` + `.out`

**Nová chyba**
1. `errors.py` – nový kód v `MESSAGES_RUDE` i `MESSAGES_POLITE`
2. modul, který chybu hlásí – `raise GrznarError("KOD", line, column)`
3. test, který chybu vyvolá

**Nová PL/0 instrukce** (nejdřív ověřit, že ji varianta PL/0 ze zadání má)
1. `synthesis/instructions.py` – nový člen `Op` nebo `OprCode`
2. `interpreter.py` – nová větev v `_execute`
3. `synthesis/generator.py` – kde se instrukce generuje
4. `tests/test_interpreter.py`

**Nová optimalizace**
1. `synthesis/optimizer.py` – nová funkce a její volání v `optimize()`
2. test optimalizace (AST před a po)
3. příklad, jehož výstup musí být stejný s `--bez-optimalizace` i bez něj

**Nový přepínač CLI**
1. `cli.py` – `add_argument` s českým přepínačem a nápovědou, anglický `dest`
2. `README.md` a tabulka příkazů v `AGENTS.md`

**Nový příklad** (skill `new-example`)
1. `examples/<nazev>.grz` – na začátku komentář, co ukazuje
2. `examples/<nazev>.out` – očekávaný výstup napsaný ručně, ne zkopírovaný z překladače
3. ověřit `pytest tests/test_examples.py`

## Testy a příklady

- `tests/test_lexer.py`, `test_parser.py`, `test_interpreter.py` – jednotkové testy jednotlivých fází.
  Dokud fáze vyhazuje `NotImplementedError`, test se přeskočí (skip).
- `tests/test_examples.py` – end-to-end test celé pipeline.
- `examples/` – ukázkové programy `<nazev>.grz` a jejich očekávaný výstup `<nazev>.out`.

Jak funguje `test_examples`:

1. Najde všechny `examples/*.grz`, každý je samostatný test (ID = název souboru).
2. Spustí `python -m grznar <soubor>` jako podproces s `PYTHONPATH=src`, takže balíček nemusí
   být nainstalovaný.
3. Když je ve stderr `NotImplementedError`, test se přeskočí.
4. Jinak musí být návratový kód 0 a stdout přesně stejný jako obsah `.out`.

Příklady s očekávanou chybou (nenulový návratový kód) zatím test nepodporuje.

## Chyby

- **`GrznarError(code, line, column)`** – jediná výjimka pro chyby v překládaném programu.
  `code` je klíč do slovníků hlášek, `line` a `column` ukazují do zdrojového souboru.
- **`message(code, polite)`** – vrátí text z `MESSAGES_POLITE` (při `polite=True`), jinak
  z `MESSAGES_RUDE`. Obě sady musí mít stejné klíče, hlídá to `assert` přímo v `errors.py`.
- **`--slusne`** – přepne `cli.py` na slušné hlášky, výchozí jsou sprosté.
- Výjimku chytá jen `cli.py`. Vypíše na stderr `soubor:řádek:sloupec: hláška` a vrátí kód 1.
- Interní chyby překladače (`NotImplementedError`, `assert`, chyby v kódu) se nechytají
  a skončí tracebackem. Nejsou určené uživateli, a proto jsou anglicky.
