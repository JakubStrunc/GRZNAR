# Grznar++: specifikace jazyka

Kompletní přehled konstrukcí jazyka Grznar++. Formální zápis je v `docs/gramatika.ebnf`,
tady je význam a slovník. Slouží jako podklad pro `src/grznar/analysis/tokens.py`
a `ast_nodes.py`.

Klíčová slova a číslovky se píšou **bez diakritiky**. Klíčová slova se píšou
**velkými písmeny**, číslovky malými. Každé klíčové slovo pochází z Grznárova slovníku
z videí, z posilovny, z plzeňského nářečí nebo z hovorové češtiny (sloupec **Původ**
v přehledu na konci).

---

## 1. Struktura programu

| Konstrukce | Zápis |
|---|---|
| Program | `JDEM NA TO … HOTOVO VOLE` |
| Položky programu | konstanty, proměnné, funkce a příkazy v libovolném pořadí, deklarace před použitím |
| Globální proměnné | všechno deklarované přímo v programu (mimo `CVIK`) |
| Blok | `{ … }` u funkce, podmínky a cyklu, vlastní rozsah platnosti proměnných |

Funkce (`CVIK`) se definují jen na úrovni programu, vnořené funkce nejsou.

## 2. Číselné literály

Čísla se píšou jen slovy, číslice (`42`) nejsou povolené. Rozsah je 0 až 999 999.

### Základní slova

| Hodnota | Zápis |
|---|---|
| 0 | `nula` |
| 1 | `jedna` / `jeden` / `jedno` |
| 2 | `dva` / `dve` |
| 3 | `tri` |
| 4 | `ctyri` |
| 5 | `pet` |
| 6 | `sest` |
| 7 | `sedm` |
| 8 | `osm` |
| 9 | `devet` |
| 10 | `deset` |
| 11 | `jedenact` |
| 12 | `dvanact` |
| 13 | `trinact` |
| 14 | `ctrnact` |
| 15 | `patnact` |
| 16 | `sestnact` |
| 17 | `sedmnact` |
| 18 | `osmnact` |
| 19 | `devatenact` |

### Desítky, stovky, tisíce

| Hodnota | Zápis |
|---|---|
| 20, 30, 40 | `dvacet`, `tricet`, `ctyricet` |
| 50, 60, 70 | `padesat`, `sedesat`, `sedmdesat` |
| 80, 90 | `osmdesat`, `devadesat` |
| 100 | `sto` |
| 200 | `dve ste` |
| 300, 400 | `tri sta`, `ctyri sta` |
| 500 až 900 | `pet set` … `devet set` |
| 1 000 | `tisic` |
| 2 000 až 4 000 | `dva tisice` … `ctyri tisice` |
| 5 000 a více | `pet tisic`, `dvacet tisic`, `sto dvacet tri tisic` … |

### Skládání

| Hodnota | Zápis |
|---|---|
| 23 | `dvacet tri` |
| 105 | `sto pet` |
| 342 | `tri sta ctyricet dva` |
| 1 999 | `tisic devet set devadesat devet` |
| 25 000 | `dvacet pet tisic` |
| -7 | `-sedm` (unární mínus, řeší parser) |

Desetinná čísla jazyk nemá.

## 3. Datové typy

| Typ | Klíčové slovo | Literály | Výpis `ZARVI` |
|---|---|---|---|
| Celé číslo | `KILA` | `nula`, `ctyricet dva`, `-sedm` | `42` |
| Pravdivostní hodnota | `TAKJAK` | `JO`, `NESMYSL` | `JO` / `NESMYSL` |
| Řetězec | `KECY` | `"Ahoj, makáči!"`, `""` | `Ahoj, makáči!` |

- `KILA` je 32bitové celé číslo se znaménkem, rozsah −2 147 483 648 až 2 147 483 647.
  Výsledek výpočtu nebo načtené číslo mimo rozsah je běhová chyba `INTEGER_OVERFLOW`.
- Mezi `KILA`, `TAKJAK` a `KECY` se nic nepřevádí, smíchání je `TYPE_MISMATCH`.
- Podmínky (`PAKLIZE`, `DOKAVAD`, `AZ`, ternár) musí být `TAKJAK`.
- **`KECY`** je řetězec. Literál `"ahoj"` smí obsahovat diakritiku, escape jen `\"` a `\\`.
  Řetězec jde uložit do proměnné, přiřadit, předat jako parametr, vrátit z `CVIK` a vypsat
  přes `ZARVI`. Přiřazení `b = a` kopíruje hodnotu, pozdější změna `a` hodnotu `b` nezmění.
  Operátory (`+`, `==`, `<` …) na `KECY` nejsou, `SEZER` ani `COPAK` s ním nepracují
  a konstanta `PR KECY` neexistuje.

```
KILA objem = nula TECKA
TAKJAK splneno = NESMYSL TECKA
KECY hlaska = "Ahoj, makáči!" TECKA
ZARVI("objem je", objem) TECKA
ZARVI(hlaska) TECKA
```

## 4. Deklarace

| Konstrukce | Zápis |
|---|---|
| Konstanta | `PR KILA MAX = pet TECKA` (hodnota je jen literál) |
| Proměnná | `KILA x TECKA` / `KILA x = pet TECKA` |
| Více proměnných | `KILA a, b = dva, c TECKA` |

Proměnná bez počáteční hodnoty začíná na `nula` (`KILA`), `NESMYSL` (`TAKJAK`), nebo prázdném
řetězci `""` (`KECY`), a to při
každém provedení deklarace, takže i v těle cyklu nebo při každém volání `CVIK`.

## 5. Přiřazení

| Konstrukce | Zápis |
|---|---|
| Přiřazení | `x = pet TECKA` |
| Násobné přiřazení | `a = b = c = nula TECKA` |
| Paralelní přiřazení | `{a, b} = {b, a} TECKA` |
| Ternární operátor | `x = PAKLIZE (a > b) a JINAC b TECKA` |

## 6. Operátory a priorita

Od nejnižší priority po nejvyšší:

| Priorita | Operátory | Asociativita |
|---|---|---|
| 1 | ternární `PAKLIZE (…) … JINAC …` | zprava |
| 2 | `NEBO` (OR) | zleva |
| 3 | `A` (AND) | zleva |
| 4 | `NE` (NOT) | unární |
| 5 | `==` `!=` `<` `<=` `>` `>=` | bez řetězení |
| 6 | `+` `-` | zleva |
| 7 | `*` `/` `%` | zleva |
| 8 | unární `-` | unární |
| 9 | volání `f(…)`, závorky | |

- `/` u `KILA` dělí celočíselně a zaokrouhluje k nule (jako C).
- `A` a `NEBO` nemají zkrácené vyhodnocení, vyhodnotí se vždy obě strany.

## 7. Podmínky

| Konstrukce | Zápis |
|---|---|
| If | `PAKLIZE (x > pet) { … }` |
| If / else | `PAKLIZE (…) { … } JINAC { … }` |
| Else if | `PAKLIZE (…) { … } JINAC PAKLIZE (…) { … }` |
| Switch | `COPAK (d) { DYZ jedna: … DYZ dva: … VOSTATNI: … }` |

- Blok `{ }` za `PAKLIZE` a `JINAC` je povinný.
- `COPAK` nepropadává: větev končí dalším `DYZ`, `VOSTATNI` nebo `}`. Návěští `DYZ` je
  celočíselný literál nebo konstanta `PR`.

```
COPAK (d) {
    DYZ jedna: ZARVI("jedna") TECKA
    DYZ dva: ZARVI("dva") TECKA
    VOSTATNI: ZARVI("neco jinyho") TECKA
}
```

## 8. Cykly

| Konstrukce | Zápis |
|---|---|
| While | `DOKAVAD (x < deset) { … }` |
| For | `SERIE i = jedna DO deset { … }` |
| For s krokem | `SERIE i = deset DO jedna PO -jedna { … }` |
| Do-while | `MAKEJ { … } DOKAVAD (x < deset) TECKA` |
| Repeat-until | `MAKEJ { … } AZ (x >= deset) TECKA` |
| Break | `KASLU NA TO TECKA` |
| Continue | `JEDEM TECKA` |

U `SERIE` musí být proměnná deklarovaná dřív jako `KILA`, obě meze se počítají včetně
a krok `PO` je nenulová celočíselná konstanta (výchozí je `jedna`). Obě meze se spočítají
jen jednou před prvním průchodem (jako v Pascalu), změna proměnných v mezi uvnitř těla
počet průchodů nezmění. Proměnná dostane počáteční hodnotu až po spočítání obou mezí, takže
`SERIE i = jedna DO i` použije jako koncovou mez původní `i`. `JEDEM` přeskočí na přičtení
kroku. Po skončení cyklu bez
`KASLU NA TO` má proměnná první hodnotu za koncovou mezí (`SERIE i = jedna DO tri` skončí
s `i` = 4).

## 9. Podprogramy

| Konstrukce | Zápis |
|---|---|
| Funkce s návratovou hodnotou | `CVIK KILA bench(KILA vaha) { VPAL vaha * dva TECKA }` |
| Procedura bez návratové hodnoty | `CVIK rozcvicka() { … VPAL TECKA }` |
| Parametry | jen hodnotou: `CVIK f(KILA x, TAKJAK y, KECY z)` |
| Rekurze | `VPAL n * faktorial(n - jedna) TECKA` |
| Volání | `rozcvicka() TECKA` / `x = bench(pet) TECKA` |

```
CVIK KILA faktorial(KILA n) {
    PAKLIZE (n <= jedna) {
        VPAL jedna TECKA
    }
    VPAL n * faktorial(n - jedna) TECKA
}
```

## 10. Vstup a výstup

| Konstrukce | Zápis |
|---|---|
| Výpis | `ZARVI(x) TECKA` / `ZARVI("x je", x) TECKA` – hodnoty oddělené mezerou, na konci nový řádek; `KECY` se vypíše jako text |
| Načtení | `SEZER(x) TECKA` – celé číslo do proměnné `KILA`; čte jeden řádek vstupu, který obsahuje jen číslo zapsané číslicemi, třeba `-42` (mezery okolo nevadí) |

## 11. Výplňová slova

Slovo, které lexer přeskakuje stejně jako mezery. Dá se kdekoli mezi tokeny a nic nedělá.

| Slovo | Příklad |
|---|---|
| `PROSTE` | `PROSTE ZARVI(objem) TECKA` |

## 12. Komentáře

| Konstrukce | Zápis |
|---|---|
| Řádkový | `// do konce řádku` |
| Blokový | `/* přes více řádků */` (nevnořuje se) |

---

## Přehled všech klíčových slov

| Klíčové slovo | Význam | Původ |
|---|---|---|
| `JDEM NA TO` | začátek programu | Grznár: „tak jdem na to“ |
| `HOTOVO VOLE` | konec programu | Grznár: „vole“ v každé větě |
| `TECKA` | konec příkazu (místo středníku) | Grznár: „…a tečka“ |
| `PR` | konstanta | posilovna: osobní rekord (PR) |
| `KILA` | celé číslo | Grznár: „dám 50 kg míň“ |
| `TAKJAK` | pravdivostní hodnota | hovorová čeština: „takjak“ = tak jako tak, buď, anebo |
| `KECY` | řetězec | hovorová čeština: „kecy“ = řeči, slova |
| `JO` / `NESMYSL` | true / false | Grznár: „jo“, „to je prostě nesmysl“ |
| `PAKLIZE` | if, ternární operátor | Grznár: „pakliže to nechápete“ |
| `JINAC` | else | plzeňské nářečí |
| `COPAK` / `DYZ` / `VOSTATNI` | switch / case / default | plzeňské nářečí |
| `DOKAVAD` | while, podmínka do-while | plzeňské nářečí |
| `SERIE` / `DO` / `PO` | for | Grznár: „dvě tři série“, „po deseti“ |
| `MAKEJ` / `AZ` | do-while, repeat-until | posilovna: „makej!“; čeština: „opakuj, až…“ |
| `KASLU NA TO` | break | Grznár: „kašlu na to“ |
| `JEDEM` | continue | Grznár: „jedeme dál“ |
| `CVIK` | funkce | Grznár: „dneska novejch cviků“ |
| `VPAL` | return | Grznár: „tak vám to prostě vpálím“ |
| `ZARVI` | výpis | Grznár: „co tady řvou v posilovně“ |
| `SEZER` | načtení vstupu | Grznár: „žerte“ |
| `A` / `NEBO` / `NE` | AND / OR / NOT | čeština |
| `PROSTE` | výplňové slovo (ignoruje se) | Grznár |

Operátory a oddělovače: `=` `==` `!=` `<` `<=` `>` `>=` `+` `-` `*` `/` `%` `(` `)` `{` `}`
`,` `:` `"` `//` `/*` `*/`.

---

## Kompletní ukázkový program

```
// Výpočet tréninkového objemu
JDEM NA TO

PR KILA POCET_SERII = pet TECKA
KILA objem = nula TECKA
KILA i TECKA

CVIK KILA bench(KILA vaha) {
    VPAL vaha * dva TECKA
}

SERIE i = jedna DO POCET_SERII {
    objem = objem + bench(i * deset) TECKA
    PAKLIZE (objem > dve ste) {
        KASLU NA TO TECKA
    }
}

TAKJAK splneno = objem > sto A NE NESMYSL TECKA
PAKLIZE (splneno) {
    PROSTE ZARVI("objem", objem) TECKA
} JINAC {
    ZARVI(nula) TECKA
}

HOTOVO VOLE
```

---

## Poznámky pro lexer a parser

- **Diakritika:** mimo řetězce a komentáře je povolené jen ASCII. Znak s diakritikou
  v kódu (`počet`, `KAŠLU`) je `UNKNOWN_CHARACTER`. V řetězcích a komentářích je dovolené
  cokoli z UTF-8, znak se v PL/0 uloží jako číslo (kódový bod). Nic se nenormalizuje,
  takže každé slovo má jen jeden zápis. Soubor se čte jako `utf-8-sig` kvůli BOM z Notepadu.
- **Velká písmena:** lexer rozlišuje velikost písmen: `a` je proměnná, `A` je AND, `cvik` je
  obyčejný identifikátor, `CVIK` je funkce. Identifikátor může mít velká písmena
  i číslice (`MAX`, `x2`), jen nesmí být klíčovým slovem.
- **Číslovky:** lexer spojí po sobě jdoucí číselná slova do jednoho tokenu
  `NUMBER` s vypočtenou hodnotou v `Token.value` (`tri sta ctyricet dva` → `NUMBER(342)`). Neplatné složení
  (`dvacet dvacet`, `sto sto`, `dva tisic`) je `INVALID_NUMBER`, víc než 999 999 je
  `NUMBER_TOO_LARGE`.
- **Rezervovaná slova:** všechna klíčová slova (každé slovo zvlášť, tedy i `NA`, `TO`,
  `HOTOVO`, `VOLE`) a všechny číslovky včetně `ste`, `sta`, `set`, `tisice`.
  Proměnná se nemůže jmenovat `pet` ani `sto`. Klíčová slova jsou rezervovaná jen velkými
  písmeny, takže `na` nebo `to` malými jsou normální identifikátory.
- **`TECKA` místo středníku:** lexer převede `TECKA` na token `STATEMENT_END`.
- **Výplňová slova:** lexer `PROSTE` zahodí stejně jako mezery, parser ho nikdy nevidí.
- **Víceslovná klíčová slova:** `JDEM NA TO`, `HOTOVO VOLE` a `KASLU NA TO` spojí
  lexer do jednoho tokenu (`PROGRAM_START`, `PROGRAM_END`, `BREAK`). Slova smí oddělovat
  jen bílé znaky. Neúplná sekvence (`JDEM NA x`) nebo samotné `NA`, `TO`, `VOLE`
  je `UNEXPECTED_TOKEN`. `JDEM` (začátek programu) a `JEDEM` (continue) jsou dvě různá slova.
- **Celá slova:** `NE` vs. `NESMYSL`, `DO` vs. `DOKAVAD`. Lexer porovnává celá slova,
  ne předpony.
- **While vs. do-while vs. repeat-until:** `DOKAVAD` na začátku příkazu je while,
  `MAKEJ { … } DOKAVAD (…)` je do-while, `MAKEJ { … } AZ (…)` je repeat-until.
- **Ternár vs. příkaz `PAKLIZE`:** v pozici výrazu je `PAKLIZE` ternární operátor,
  v pozici příkazu podmínka.
- **Příkaz začínající identifikátorem:** `x =` je přiřazení, `f(` volání. U násobného
  přiřazení parser pozná další cíl podle `=` za identifikátorem.
- **Příkaz začínající `{`:** je vždy paralelní přiřazení, holý blok jako příkaz neexistuje.
- **Dvouznakové operátory:** `==` `!=` `<=` `>=` `//` `/*` `*/` musí lexer rozpoznat dřív
  než jednoznakové.
