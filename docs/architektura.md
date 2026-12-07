# Architektura překladače Grznar++

Orientace v repozitáři: co kde je, kdo komu co předává a kam sáhnout při změně.
Pravidla spolupráce jsou v [AGENTS.md](../AGENTS.md), gramatika v [gramatika.ebnf](gramatika.ebnf),
význam konstrukcí v [klicova-slova.md](klicova-slova.md) a kódy chyb s hláškami
v [chybove-hlasky.md](chybove-hlasky.md).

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
  analysis/   lexer.py, lexer_words.py, tokens.py, parser.py, ast_nodes.py, symbol_table.py,
              semantics.py
  synthesis/  optimizer.py, instructions.py, generator.py
  interpreter.py, cli.py, errors.py, __main__.py
```

## Moduly

### analysis/

- **`tokens.py`** – definice `TokenType` a `Token` (typ, text, řádek, sloupec, `value`). `value` je
  vypočtená hodnota čísla (`int`) nebo obsah řetězce (`str`). Víceslovná klíčová slova
  (`JDEM NA TO`, `HOTOVO VOLE`, `KASLU NA TO`) jsou jeden token. Obsahuje i tabulky slov
  a operátorů (`KEYWORDS`, `MULTI_WORD_KEYWORDS`, `TWO_CHAR_OPERATORS`, `ONE_CHAR_OPERATORS`,
  slovo → `TokenType`), podle kterých lexer rozpoznává tokeny, a obrácený `TOKEN_WORDS`
  (`TokenType` → slovo), ze kterého parser skládá hlášku „čekal jsem `TECKA`“. Jen data,
  žádná logika.
- **`lexer.py`** – převádí text na seznam tokenů zakončený `EOF`, přeskakuje bílé znaky a komentáře
  a hlídá pozici. Neřeší, jestli tokeny dávají syntakticky smysl.
- **`lexer_words.py`** – pomocné tabulky jen pro lexer: znakové sady, výplňové slovo `PROSTE`,
  pokračování víceslovných klíčových slov a číslovky (`UNITS`, `TEENS`, `TENS`, tvary stovek).
- **`parser.py`** – ručně psaný rekurzivní sestup, jedna metoda na jedno pravidlo gramatiky
  (`block` → `_block`). Staví AST a hlásí syntaktické chyby. Nekontroluje deklarace ani typy.
- **`ast_nodes.py`** – uzly AST jako dataclassy, jeden na každé pravidlo gramatiky, které nese
  význam. Všechny dědí z `Node` s pozicí (`line`, `column`) prvního tokenu, binární a unární
  operace mají pozici operátoru. `DataType` (`KILA`, `TAKJAK`). Uzly výrazů dědí z `Expression`
  a mají keyword-only pole `data_type` (viz Typy výrazů). Jen data, žádná logika.
- **`symbol_table.py`** – `Symbol` (typ je `DataType` z `ast_nodes.py`) a `SymbolTable` se zásobníkem
  rozsahů (`enter_scope`, `exit_scope`, `add`, `find`). Sama AST neprochází.
- **`semantics.py`** – prochází AST a kontroluje deklarace, rozsahy platnosti a typy. Do uzlů
  výrazů doplní `data_type`, jinak AST nemění a negeneruje kód.

### synthesis/

- **`optimizer.py`** – zjednoduší AST na místě (nestaví nový strom) v jednom průchodu: skládání
  konstant (`dva * tri + x` → `6 + x`, ternár se známou podmínkou) a odstranění mrtvých větví
  (`PAKLIZE`/`DOKAVAD` s podmínkou známou při překladu). Nesmí změnit chování programu, proto
  neskládá dělení nulou, výsledek mimo rozsah `KILA` ani nic s voláním funkce. Nehlásí sémantické
  chyby (ty už řešila `semantics.py`). Složený literál dostane pozici a `data_type` původního
  výrazu. Z `PAKLIZE (JO) { … }` nechá v seznamu příkazů holý `Block`, který parser nikdy
  nevytvoří, takže ho generátor musí umět jako příkaz.
- **`instructions.py`** – definice PL/0 instrukcí (`Op`, `OprCode`, `WriteMode`, `Instruction`) a jejich
  textová podoba pro `--vypis-instrukce`. `Instruction.line` nese řádek ve zdroji pro běhové chyby.
  Vstup a výstup jsou po celých číslech: `REA 0 0` načte číslo, `WRI 0 0` vypíše číslo,
  `WRI 0 1` vypíše znak (kódový bod), `WRI 0 2` vypíše řetězec `KECY` uložený na adrese z vrcholu
  zásobníku. Je to odchylka od rozšířené PL/0, která pracuje po znacích.
- **`generator.py`** – AST → seznam instrukcí: přidělování adres a úrovní (vlastní, tabulku symbolů
  nepoužívá), generování skoků a jejich zpětné doplňování. U `ZARVI` podle `data_type` rozhodne,
  jestli vypsat číslo, `JO`/`NESMYSL`, nebo text. Ukládá texty `KECY` do záznamu hlavního bloku
  (viz Paměť a volání). Předpokládá, že AST prošel sémantikou, sám nic
  nekontroluje.

### Ostatní

- **`interpreter.py`** – zásobníkový stroj PL/0 (registry `p`, `b`, `t`), provede instrukce
  a vypisuje výstup programu na stdout. O zdrojovém kódu nic neví.
- **`cli.py`** – argumenty příkazové řádky, spuštění fází, výpis chyb na stderr, přepnutí
  stdout/stderr na UTF-8. Žádná logika překladu.
- **`errors.py`** – `GrznarError` a obě sady chybových hlášek podle `chybove-hlasky.md`. Jediné
  místo s texty chyb.
- **`__main__.py`** – vstupní bod pro `python -m grznar` a pro build exe.
- **`build.py`** (v kořeni) – build `dist/grznar.exe` Nuitkou, jen na Windows.

## Rozhraní

Tyto soubory sdílí víc modulů. Změna v nich se musí označit v PR (AGENTS.md, pravidlo 1).

| Rozhraní | Produkuje | Konzumuje |
|---|---|---|
| `tokens.py` | `lexer.py` (tokeny) | `parser.py`; tabulky slov čte i `lexer.py` |
| `ast_nodes.py` | `parser.py`, `optimizer.py` (upravuje AST na místě) | `semantics.py`, `optimizer.py`, `generator.py` |
| `symbol_table.py` | `semantics.py` | jen `semantics.py` |
| `instructions.py` | `generator.py` | `interpreter.py`, `cli.py` (výpis) |

### Typy výrazů

Generátor potřebuje znát typ výrazu (např. `ZARVI(silnej)` vypíše `JO`/`NESMYSL`, ne `1`/`0`).
Typy proto nese přímo AST:

- Uzly výrazů (`Ternary`, `BinaryOperation`, `UnaryOperation`, `Call`, `Variable`, `Number`,
  `Boolean`, `String`) dědí z `Expression` s polem `data_type: DataType | None = None`.
- Parser nechá `None`, `semantics.py` vyplní typ u každého výrazu (včetně cílů přiřazení
  a proměnné cyklu `SERIE`, což jsou taky `Variable`).
- Generátor tabulku symbolů nepotřebuje: typy čte z AST a adresy a úrovně proměnných si
  přiděluje sám. `analyze()` proto dál vrací `None`.
- `String` je literál typu `KECY`. Přímo v `ZARVI` ho generátor dál vypíše znak po znaku
  (`LIT` + `WRI 0 1`), jinde z něj udělá hodnotu `KECY` (adresu, viz Paměť a volání).

### Paměť a volání

Dohoda mezi `generator.py` a `interpreter.py`, kterou samotné `instructions.py` nevynutí.

- Zásobník má `STACK_SIZE` buněk od indexu 0, registr `t` ukazuje na první volnou buňku.
- Aktivační záznam začíná na bázi `b` třemi buňkami: statický řetězec (záznam bloku, kde je
  funkce deklarovaná), dynamický řetězec (záznam volajícího) a návratová adresa. Lokální
  proměnné jsou od adresy 3.
- Hlavní blok má záznam na adrese 0 a jeho `RET` skočí na adresu 0, čímž program skončí.
- `CVIK` jde deklarovat jen přímo v programu, takže úroveň v `LOD`/`STO`/`CAL` je jen 0
  (vlastní záznam), nebo 1 (z funkce na globální proměnnou nebo volání jiné funkce).
- Volání `f(a1, …, an)`:
  1. u funkce s návratovou hodnotou volající rezervuje buňku na výsledek (`INT 0 1`),
  2. uloží argumenty `a1 … an` na zásobník a provede `CAL`,
  3. ve volané funkci je `an` na adrese `-1`, `a1` na `-n` a buňka na výsledek na `-(n+1)`;
     `VPAL x` uloží hodnotu přes `STO 0 -(n+1)` a provede `RET`,
  4. po návratu volající odstraní argumenty (`INT 0 -n`) a výsledek zůstane na vrcholu.
- `KILA` je 32bitové celé číslo se znaménkem, přetečení hlásí interpret (`INTEGER_OVERFLOW`).
- `KECY`: každý různý text má v záznamu hlavního bloku své buňky, délku a za ní po jedné buňce
  kódy znaků. Hodnota `KECY` (v proměnné, parametru i výsledku funkce) je adresa buňky s délkou.
  Záznam hlavního bloku začíná na indexu 0, takže je to rovnou index v zásobníku, který čte
  `WRI 0 2`. Text se nikdy nemění na místě, přiřazení jen uloží jinou adresu, takže dvě proměnné
  můžou sdílet jeden text a změna jedné z nich druhou neovlivní. Text se zapíše do svých buněk
  při každém vyhodnocení literálu (vždy stejný obsah), protože funkce s literálem může běžet
  dřív, než hlavní blok dojde k jinému použití stejného textu.

## Kam co patří (kuchařka)

Soubory v pořadí, v jakém je upravovat.

**Nové klíčové slovo**
1. `docs/gramatika.ebnf` a `docs/klicova-slova.md`
2. `analysis/tokens.py` – nový člen `TokenType` a slovo v `KEYWORDS` (nebo `MULTI_WORD_KEYWORDS`);
   lexer ho pak rozpozná sám, `lexer.py` se neupravuje
3. `analysis/parser.py` – použití v příslušném pravidle
4. `tests/test_lexer.py` – `test_cases_cover_every_token_type` hlídá, že nový token má test

**Nový příkaz nebo výraz**
1. `docs/gramatika.ebnf`
2. `analysis/tokens.py` – jen pokud jsou potřeba nové tokeny (viz Nové klíčové slovo)
3. `analysis/ast_nodes.py` – nový uzel
4. `analysis/parser.py` – nová metoda pro pravidlo
5. `analysis/semantics.py` – kontrola nového uzlu
6. `synthesis/optimizer.py` – skládání podvýrazů nového uzlu v `_statement`/`_expression`
   (bez toho uzel projde beze změny)
7. `synthesis/generator.py` – generování kódu
8. `tests/test_parser.py`
9. `examples/<nazev>.grz` + `.out` + AST v `tests/fixtures/ast_examples.py`

**Nová chyba**
1. `docs/chybove-hlasky.md` – kód, kdy nastane, obě hlášky
2. `errors.py` – nový kód v `MESSAGES_RUDE` i `MESSAGES_POLITE`
3. modul, který chybu hlásí – `raise GrznarError("KOD", line, column, name=...)`
4. test, který chybu vyvolá

**Nová PL/0 instrukce** (nejdřív ověřit, že ji varianta PL/0 ze zadání má)
1. `synthesis/instructions.py` – nový člen `Op` nebo `OprCode`
2. `interpreter.py` – nová větev v `_execute`
3. `synthesis/generator.py` – kde se instrukce generuje
4. `tests/test_interpreter.py`

**Nová optimalizace**
1. `synthesis/optimizer.py` – nový případ v `_statement` (příkazy) nebo `_expression` (výrazy),
   optimalizátor prochází strom jen jednou
2. `tests/test_optimizer.py` – AST před a po
3. příklad, jehož výstup musí být stejný s `--bez-optimalizace` i bez něj

**Nový přepínač CLI**
1. `cli.py` – `add_argument` s českým přepínačem a nápovědou, anglický `dest`
2. `README.md` a tabulka příkazů v `AGENTS.md`

**Nový příklad** (skill `new-example`)
1. `examples/<nazev>.grz` – na začátku komentář, co ukazuje
2. `examples/<nazev>.out` – očekávaný výstup napsaný ručně, ne zkopírovaný z překladače
3. ručně postavený AST do `AST_EXAMPLES` v `tests/fixtures/ast_examples.py`
4. ověřit `pytest tests/test_examples.py tests/test_parser.py`

## Testy a příklady

- `tests/test_lexer.py`, `test_parser.py`, `test_semantics.py` – jednotkové testy analýzy.
- `tests/test_optimizer.py` – AST před a po optimalizaci: skládání konstant, co se skládat nesmí
  (dělení nulou, přetečení, volání), mrtvé větve.
- `tests/test_interpreter.py` – interpret na ručně psaných seznamech instrukcí.
- `tests/test_generator.py` – vygenerované instrukce spustí interpret: příklady z AST ve fixtures
  a krátké programy přeložené skutečným lexerem, parserem a sémantikou.
- `tests/test_cli.py` – `cli.main()`: formát chyb, návratové kódy, chyby souboru, výpis instrukcí.
- `tests/test_examples.py` – end-to-end test celé pipeline.
- `tests/fixtures/ast_examples.py` – ručně postavený AST každého příkladu (`AST_EXAMPLES`)
  včetně `data_type`, tedy stav po sémantice. `test_parser.py` porovná s ním výstup parseru
  po `analyze()` a hlídá, že každý příklad svůj AST má.
- `tests/test_errors.py` – dosazování parametrů do hlášek.
- `examples/` – ukázkové programy `<nazev>.grz` a jejich očekávaný výstup `<nazev>.out`.

Jak funguje `test_examples`:

1. Najde všechny `examples/*.grz`, každý spustí dvakrát: s optimalizací a s `--bez-optimalizace`
   (ID = název souboru a `opt` / `bez-opt`).
2. Spustí `python -m grznar <soubor>` jako podproces s `PYTHONPATH=src`, takže balíček nemusí
   být nainstalovaný.
3. Návratový kód musí být 0 a stdout přesně stejný jako obsah `.out`.

Příklady s očekávanou chybou (nenulový návratový kód) zatím test nepodporuje.

## Chyby

- **`GrznarError(code, line, column, **params)`** – jediná výjimka pro chyby v překládaném programu.
  `code` je klíč do slovníků hlášek, `line` a `column` ukazují do zdrojového souboru, `params`
  doplní proměnné části hlášky (`name="x"` za `{name}`). Běhové chyby mají jen řádek
  z `Instruction.line`, sloupec je 0.
- **`message(code, polite, params)`** – vrátí text z `MESSAGES_POLITE` (při `polite=True`), jinak
  z `MESSAGES_RUDE`, s doplněnými parametry. Obě sady musí mít stejné klíče, hlídá to `assert`
  přímo v `errors.py`.
- **`--sproste`** – přepne `cli.py` na sprosté hlášky, výchozí jsou slušné.
- Výjimku chytá jen `cli.py`. Vypíše na stderr `chyba <KÓD>, řádek <ř>, sloupec <s>: <hláška>`
  (chybějící pozice se vynechá) a vrátí kód 1 při chybě překladu nebo souboru, 2 při běhové
  chybě. Formát a příklady jsou v `chybove-hlasky.md`.
- Interní chyby překladače (`NotImplementedError`, `assert`, chyby v kódu) se nechytají
  a skončí tracebackem. Nejsou určené uživateli, a proto jsou anglicky.
