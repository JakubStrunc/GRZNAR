# Grznar++: specifikace jazyka

Kompletní přehled konstrukcí jazyka Grznar++. Slouží jako podklad pro
`docs/gramatika.ebnf`, `src/grznar/analysis/tokens.py` a `ast_nodes.py`.

Klíčová slova a číslovky se píšou **bez diakritiky**. Všechna klíčová slova se píšou
**velkými písmeny**, číslovky malými. Každé klíčové slovo pochází buď
z Grznárova slovníku z videí, z posilovny, nebo z plzeňského nářečí (sloupec **Původ**
v přehledu na konci).

---

## 1. Struktura programu

| Konstrukce | Zápis |
|---|---|
| Hlavní program | `JDEM NA TO KURVA { … } HOTOVO VOLE` |
| Globální deklarace | před `JDEM NA TO KURVA` (konstanty, proměnné, funkce) |
| Blok | `{ … }`, vlastní rozsah platnosti proměnných |

## 2. Číselné literály

Čísla se píšou slovy, bez diakritiky.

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
| 5 000 a více | `pet tisic`, `dvacet tisic` … |

### Skládání

| Hodnota | Zápis |
|---|---|
| 23 | `dvacet tri` |
| 105 | `sto pet` |
| 342 | `tri sta ctyricet dva` |
| 1 999 | `tisic devet set devadesat devet` |
| 25 000 | `dvacet pet tisic` |
| -7 | `MINUS sedm` |
| 3,14 | `tri CELA ctrnact` |

## 3. Datové typy

| Typ | Klíčové slovo | Literály |
|---|---|---|
| Celé číslo | `KILA` | `nula`, `ctyricet dva`, `MINUS sedm` |
| Boolean | `TAKJAK` | `JO`, `NESMYSL` |
| Desetinné číslo | `GRAMAZ` | `tri CELA ctrnact` |
| Řetězec | `KECY` | `"ahoj"` |
| Pole | `KILA kotouce[deset] TECKA` | `{jedna, dva, tri}` |
| Struktura | `TRENINKOVY PLAN` | (nemá literál) |

```
KILA objem = nula TECKA
TAKJAK splneno = NESMYSL TECKA
GRAMAZ davka = tri CELA pet TECKA
KILA kotouce[pet] TECKA
KECY jmeno = "Franta" TECKA

TRENINKOVY PLAN Zavodnik {
    KILA vaha TECKA
    KILA vyska TECKA
}
```

## 4. Deklarace

| Konstrukce | Zápis |
|---|---|
| Konstanta | `PR MAX = pet TECKA` |
| Proměnná | `KILA x TECKA` / `KILA x = pet TECKA` |
| Více proměnných | `KILA a, b, c TECKA` |
| Pole | `KILA kotouce[deset] TECKA` |

## 5. Přiřazení

| Konstrukce | Zápis |
|---|---|
| Přiřazení | `x = pet TECKA` |
| Násobné přiřazení | `a = b = c = nula TECKA` |
| Paralelní přiřazení | `{a, b} = {b, a} TECKA` |
| Složené přiřazení | `x += pet TECKA` `x -= jedna TECKA` `x *= dva TECKA` `x /= dva TECKA` |
| Inkrement / dekrement | `x++ TECKA` `x-- TECKA` |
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
| 9 | volání `f(…)`, indexace `a[i]`, přístup `Z.vaha`, závorky | |

## 7. Podmínky

| Konstrukce | Zápis |
|---|---|
| If | `PAKLIZE (x > pet) { … }` |
| If / else | `PAKLIZE (…) { … } JINAC { … }` |
| Else if | `PAKLIZE (…) { … } JINAC PAKLIZE (…) { … }` |
| Switch | `COPAK (d) { DYZ jedna: … DYZ dva: … VOSTATNI: … }` |

```
COPAK (d) {
    DYZ jedna: ZARVI(jedna) TECKA
    DYZ dva: ZARVI(dva) TECKA
    VOSTATNI: ZARVI(nula) TECKA
}
```

## 8. Cykly

| Konstrukce | Zápis |
|---|---|
| For | `SERIE i = jedna DO deset { … }` |
| For s krokem | `SERIE i = deset DO jedna PO MINUS jedna { … }` |
| While | `DOKAVAD (x < deset) { … }` |
| Do-while | `MAKEJ { … } DOKAVAD (x < deset) TECKA` |
| Repeat-until | `MAKEJ { … } AZ (x >= deset) TECKA` |
| Foreach | `KAZDEJ k Z kotouce { … }` |
| Break | `KASLU NA TO TECKA` |
| Continue | `JEDEM TECKA` |

## 9. Podprogramy

| Konstrukce | Zápis |
|---|---|
| Funkce s návratovou hodnotou | `CVIK KILA bench(KILA vaha) { VPAL vaha * dva TECKA }` |
| Procedura bez návratové hodnoty | `CVIK rozcvicka() { … VPAL TECKA }` |
| Parametry hodnotou | `CVIK f(KILA x)` |
| Parametry odkazem | `CVIK f(KILA &x)` |
| Rekurze | `VPAL n * faktorial(n - jedna) TECKA` |
| Vnořené funkce | funkce uvnitř funkce, přístup k proměnným nadřazené |
| Volání | `bench(pet) TECKA` / `x = bench(pet) TECKA` |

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
| Výpis | `ZARVI(x) TECKA` / `ZARVI("text") TECKA` |
| Načtení | `SEZER(x) TECKA` |

## 11. Vestavěné funkce

| Funkce | Popis |
|---|---|
| `KOLIK(pole)` | počet prvků pole |

## 12. Výplňová slova

Slovo, které lexer přeskakuje stejně jako mezery. Dá se kdekoli mezi tokeny a nic nedělá.

| Slovo | Příklad |
|---|---|
| `PROSTE` | `PROSTE ZARVI(objem) TECKA` |

## 13. Komentáře

| Konstrukce | Zápis |
|---|---|
| Řádkový | `// do konce řádku` |
| Blokový | `/* přes více řádků */` |

---

## Přehled všech klíčových slov

| Klíčové slovo | Význam | Původ |
|---|---|---|
| `JDEM NA TO KURVA` | začátek hlavního programu | Grznár: „tak jdem na to“ |
| `HOTOVO VOLE` | konec programu | Grznár: „vole“ v každé větě |
| `TECKA` | konec příkazu (místo středníku) | Grznár: „…a tečka“ |
| `PR` | konstanta | posilovna: osobní rekord (PR) |
| `KILA` | celé číslo | Grznár: „dám 50 kg míň“ |
| `TAKJAK` | boolean | doplnit |
| `GRAMAZ` | desetinné číslo | posilovna |
| `KECY` | řetězec | Grznár: „máte jenom kecy“ |
| `TRENINKOVY PLAN` | struktura | posilovna |
| `JO` / `NESMYSL` | true / false | Grznár: „jo“, „to je prostě nesmysl“ |
| `PAKLIZE` | if, ternární operátor | Grznár: „pakliže to nechápete“ |
| `JINAC` | else | plzeňské nářečí |
| `COPAK` / `DYZ` / `VOSTATNI` | switch / case / default | plzeňské nářečí |
| `SERIE` / `DO` / `PO` | for | Grznár: „dvě tři série“, „po deseti“ |
| `DOKAVAD` | while, podmínka do-while | plzeňské nářečí |
| `MAKEJ` / `AZ` | do-while, repeat-until | doplnit |
| `KAZDEJ` / `Z` | foreach | Grznár: „každej sval“ |
| `KASLU NA TO` | break | Grznár: „kašlu na to“ |
| `JEDEM` | continue | Grznár: „jedeme dál“ |
| `CVIK` | funkce | Grznár: „dneska novejch cviků“ |
| `VPAL` | return | Grznár: „tak vám to prostě vpálím“ |
| `ZARVI` | výpis | Grznár: „co tady řvou v posilovně“ |
| `SEZER` | načtení vstupu | Grznár: „žerte“ |
| `KOLIK` | počet prvků pole | Grznár: „kolik měříš“ |
| `A` / `NEBO` / `NE` | AND / OR / NOT | čeština |
| `MINUS`, `CELA` | záporné a desetinné číslo | číslovky |
| `PROSTE` | výplňové slovo (ignoruje se) | Grznár |

---

## Kompletní ukázkový program

```
// Výpočet tréninkového objemu
PR pocet_serii = pet TECKA
KILA objem = nula TECKA
KILA kotouce[pet] TECKA

CVIK KILA bench(KILA vaha) {
    VPAL vaha * dva TECKA
}

CVIK KILA faktorial(KILA n) {
    PAKLIZE (n <= jedna) {
        VPAL jedna TECKA
    }
    VPAL n * faktorial(n - jedna) TECKA
}

JDEM NA TO KURVA {
    SERIE i = nula DO pocet_serii - jedna {
        kotouce[i] = (i + jedna) * deset TECKA
    }

    KAZDEJ k Z kotouce {
        objem += bench(k) TECKA
        PAKLIZE (objem > dve ste) {
            KASLU NA TO TECKA
        }
    }

    TAKJAK splneno = objem > sto A NE NESMYSL TECKA
    PAKLIZE (splneno) {
        PROSTE ZARVI(objem) TECKA
    } JINAC {
        ZARVI(nula) TECKA
    }

    COPAK (KOLIK(kotouce)) {
        DYZ pet: ZARVI(jedna) TECKA
        VOSTATNI: ZARVI(nula) TECKA
    }

    ZARVI(faktorial(pet)) TECKA
} HOTOVO VOLE
```

---

## Poznámky pro lexer a parser

- **Bez diakritiky:** klíčová slova a číslovky jsou definovaná bez diakritiky. Pokud chceme
  povolit i zápis s diakritikou (`čtyři`, `KAŠLU`), lexer ji před porovnáním odstraní.
  Identifikátory proměnných se nenormalizují.
- **Velká písmena:** všechna klíčová slova jsou velkými písmeny, číslovky a identifikátory
  malými. Lexer rozlišuje velikost písmen: `a` je proměnná, `A` je AND, `cvik` je obyčejný
  identifikátor, `CVIK` je funkce. Díky tomu jsou klíčová slova v kódu hned vidět.
- **Číslovky:** lexer spojí po sobě jdoucí číselná slova do jednoho tokenu `NUMBER`
  s vypočtenou hodnotou (`tri sta ctyricet dva` → `NUMBER(342)`). Neplatné složení
  (`dvacet dvacet`, `sto sto`) je lexikální chyba.
- **Záporná a desetinná čísla:** `MINUS` před číslovkou je unární mínus a řeší ho parser.
  `CELA` mezi dvěma číslovkami vytvoří desetinné číslo (`tri CELA ctrnact` → `3.14`).
- **Rezervovaná slova:** všechna klíčová slova, číslovky i výplňová slova jsou rezervovaná,
  proměnná se nemůže jmenovat `pet` ani `sto`. Klíčová slova jsou rezervovaná jen velkými
  písmeny, takže `z`, `na` nebo `to` malými jsou normální identifikátory.
- **`TECKA` místo středníku:** lexer převede `TECKA` na token `STATEMENT_END`, parser pracuje
  stejně jako se středníkem. S číslovkami se to netluče, `TECKA` není číselné slovo.
- **Výplňová slova:** lexer `PROSTE` zahodí stejně jako mezery, parser ho nikdy nevidí.
- **Víceslovná klíčová slova:** `JDEM NA TO KURVA`, `HOTOVO VOLE`, `KASLU NA TO`
  a `TRENINKOVY PLAN` jsou pro lexer samostatné tokeny, parser čeká jejich posloupnost.
  `NA` a `TO` se tak objevují ve dvou konstrukcích, parser je rozliší podle prvního slova.
  `JDEM` (začátek programu) a `JEDEM` (continue) jsou dvě různá slova.
- **`NE` vs. `NESMYSL`:** `NE` je operátor NOT, `NESMYSL` je literál false. Lexer musí
  porovnávat celá slova, ne předpony.
- **While vs. do-while vs. repeat-until:** `DOKAVAD` na začátku příkazu je while,
  `MAKEJ { … } DOKAVAD (…)` je do-while, `MAKEJ { … } AZ (…)` je repeat-until.
- **Ternár vs. příkaz `PAKLIZE`:** v pozici výrazu je `PAKLIZE` ternární operátor,
  v pozici příkazu podmínka.
- **Přiřazení vs. volání:** příkaz začínající identifikátorem může být přiřazení (`x = …`),
  složené přiřazení (`x += …`), inkrement (`x++`) nebo volání (`f(…)`). Parser rozhoduje
  podle následujícího tokenu.
- **Paralelní přiřazení:** příkaz začínající `{` může být blok nebo paralelní přiřazení.
  Jednodušší alternativa je zápis `a, b = b, a TECKA`.
- **Dvouznakové operátory:** `==` `!=` `<=` `>=` `+=` `-=` `*=` `/=` `++` `--` `//` `/*` `*/`
  musí lexer rozpoznat dřív než jednoznakové.

## Otevřené otázky

- [ ] Ověřit v zadání, které konstrukce jsou povinné a které za body navíc, a vybrat rozsah.
- [ ] Povolit i zápis klíčových slov s diakritikou?
- [ ] Mají být povolené i číslice (`42`) vedle číslovek, nebo jen slova?
- [ ] Nejvyšší podporované číslo (tisíce, miliony?).
- [ ] Rozhodnout zápis paralelního přiřazení (`{a, b} = {b, a}` vs. `a, b = b, a`).