# Grznar++ – akceptační testy podle manuálu

Sada obsahuje 58 scénářů. 32 má doběhnout úspěšně, 22 má skončit chybou překladu a 4 běhovou chybou.

V repozitáři s nainstalovaným překladačem spusť `python tests/test_scenario.py`. Výchozí režim provede každý scénář s optimalizací i bez ní, celkem 116 běhů.
Přepínačem `--jen 33 34 45` lze vybrat scénáře a příkazem `python tests/test_scenario.py --zdroj 34` zobrazit zdroj konkrétního programu.
Sestavenou aplikaci ve Windows lze ověřit příkazem `python tests/test_scenario.py --exe .\dist\grznar.exe`.

Tabulky uvádějí očekávání podle manuálu. Zápis `\n` označuje konec řádku, `''` označuje prázdný výstup.

| Kód procesu | Význam |
|---|---|
| 0 | Program proběhl úspěšně. |
| 1 | Chyba překladu. |
| 2 | Běhová chyba. |

## Lexika a struktura

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 01 | Prázdný program | — | kód 0, stdout `''` |
| 02 | Víceslovná klíčová slova přes bílé znaky a UTF-8 BOM | soubor s BOM | kód 0, stdout `'start\n'` |
| 03 | Komentáře s diakritikou, PROSTE a příkaz přes dva řádky | — | kód 0, stdout `'5\n'` |
| 04 | Velikost písmen rozlišuje a od operátoru A | — | kód 0, stdout `'JO 2\n'` |
| 05 | Číslice jako literál | — | kód 1, stderr `UNKNOWN_CHARACTER`, stdout `''` |
| 06 | Diakritika v identifikátoru | — | kód 1, stderr `UNKNOWN_CHARACTER`, stdout `''` |
| 07 | Neukončený komentář | — | kód 1, stderr `UNTERMINATED_COMMENT`, stdout `''` |
| 08 | Chybějící TECKA | — | kód 1, stderr `MISSING_TECKA`, stdout `''` |
| 09 | Příkaz za koncem programu | — | kód 1, stderr `CODE_AFTER_END`, stdout `''` |

## Čísla a výrazy

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 10 | Nula, složené číslo a maximální literál | — | kód 0, stdout `'0 2342 999999\n'` |
| 11 | Chybný tvar stovek | — | kód 1, stderr `INVALID_NUMBER`, stdout `''` |
| 12 | Dva sousední literály bez čárky | — | kód 1, stderr `INVALID_NUMBER`, stdout `''` |
| 13 | Literál nad dokumentovaným limitem | — | kód 1, stderr `NUMBER_TOO_LARGE`, stdout `''` |
| 14 | Větší číslo vzniklé výpočtem a unární mínus | — | kód 0, stdout `'1000000 -7 -5\n'` |
| 15 | Priorita, závorky a asociativita odčítání | — | kód 0, stdout `'14 20 5\n'` |
| 16 | Dělení a modulo se záporným operandem | — | kód 0, stdout `'-3 -1 1\n'` |
| 17 | Priorita logických operátorů a porovnání | — | kód 0, stdout `'JO NESMYSL JO\n'` |
| 18 | Logické A vyhodnotí i pravý operand | stdin `'0\n'` | kód 2, stderr `DIVISION_BY_ZERO`, stdout `''` |
| 19 | Ternární operátor vyhodnotí jen vybranou větev | stdin `'0\n'` | kód 0, stdout `'5\n'` |

## Proměnné a typy

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 20 | Výchozí hodnoty všech tří typů | — | kód 0, stdout `'0 NESMYSL\n\n'` |
| 21 | Konstanta se záporným číslem a násobné přiřazení | — | kód 0, stdout `'-2 -2 -2\n'` |
| 22 | Paralelní přiřazení prohodí původní hodnoty | — | kód 0, stdout `'2 1\n'` |
| 23 | Lokální proměnná zastíní globální | — | kód 0, stdout `'2\n1\n'` |
| 24 | Přiřazení do konstanty | — | kód 1, stderr `ASSIGNMENT_TO_CONSTANT`, stdout `''` |
| 25 | Přiřazení pravdivostní hodnoty do KILA | — | kód 1, stderr `TYPE_MISMATCH`, stdout `''` |
| 26 | Použití před deklarací | — | kód 1, stderr `UNDECLARED_IDENTIFIER`, stdout `''` |
| 27 | Neshoda počtů při paralelním přiřazení | — | kód 1, stderr `PARALLEL_COUNT_MISMATCH`, stdout `''` |

## Podmínky a větvení

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 28 | PAKLIZE, JINAC PAKLIZE a JINAC | — | kód 0, stdout `'druhá\n'` |
| 29 | Podmínka typu KILA je chyba | — | kód 1, stderr `CONDITION_NOT_BOOLEAN`, stdout `''` |
| 30 | COPAK s konstantou a bez propadávání | — | kód 0, stdout `'shoda\nvýchozí\n'` |
| 31 | Duplicitní větev DYZ | — | kód 1, stderr `DUPLICATE_CASE`, stdout `''` |

## Cykly

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 32 | DOKAVAD může vynechat tělo | — | kód 0, stdout `'1\n'` |
| 33 | SERIE s výchozím krokem, zahrnutým koncem a výslednou hodnotou | — | kód 0, stdout `'1\n2\n3\n4\n'` |
| 34 | SERIE se záporným krokem | — | kód 0, stdout `'10\n7\n4\n1\n'` |
| 35 | SERIE vyhodnotí konec před přiřazením počátku a jen jednou | — | kód 0, stdout `'1\n2\n3\n'` |
| 36 | JEDEM v SERIE přejde na přičtení kroku | — | kód 0, stdout `'1\n3\n4\n'` |
| 37 | KASLU NA TO ve vnořeném cyklu ukončí jen vnitřní cyklus | — | kód 0, stdout `'1 1\n2 1\n'` |
| 38 | MAKEJ DOKAVAD proběhne i při nepravdivé podmínce | — | kód 0, stdout `'1\n'` |
| 39 | MAKEJ AZ končí splněním podmínky | — | kód 0, stdout `'2\n1\n'` |
| 40 | Nulový krok v SERIE | — | kód 1, stderr `ZERO_STEP`, stdout `''` |

## Funkce a procedury

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 41 | Rekurzivní faktoriál | — | kód 0, stdout `'120\n'` |
| 42 | Parametr předaný hodnotou a přístup ke globální proměnné | — | kód 0, stdout `'5 6\n'` |
| 43 | Chybějící návratová hodnota na jedné cestě | — | kód 1, stderr `MISSING_RETURN`, stdout `''` |
| 44 | Nesprávný počet argumentů | — | kód 1, stderr `WRONG_ARGUMENT_COUNT`, stdout `''` |

## Řetězce KECY

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 45 | Diakritika, kopie hodnoty a změna délky | — | kód 0, stdout `'Já Ahoj, makáči!\nDelší než původní text\n'` |
| 46 | Escape sekvence v literálu i výpisu proměnné | — | kód 0, stdout `'uvozovka: " a lomítko: \\\npřímý literál\n'` |
| 47 | Parametr KECY a řetězec vrácený z lokální proměnné | — | kód 0, stdout `'Nazdar!\n'` |
| 48 | Porovnání řetězců je typová chyba | — | kód 1, stderr `TYPE_MISMATCH`, stdout `''` |
| 49 | Sčítání řetězců je typová chyba | — | kód 1, stderr `TYPE_MISMATCH`, stdout `''` |
| 50 | Neukončený řetězec | — | kód 1, stderr `UNTERMINATED_STRING`, stdout `''` |

## Vstup, běhové chyby a CLI

| ID | Scénář | Vstup a přepínače | Očekávaný výsledek |
|---|---|---|---|
| 51 | SEZER čte záporné celé číslo s okolními mezerami | stdin `'  -21  \n'` | kód 0, stdout `'-42\n'` |
| 52 | SEZER odmítne desetinný vstup | stdin `'1.25\n'` | kód 2, stderr `INVALID_INPUT`, stdout `''` |
| 53 | SEZER ohlásí konec vstupu | konec vstupu | kód 2, stderr `INVALID_INPUT`, stdout `''` |
| 54 | SEZER přijme obě hranice KILA | stdin `'-2147483648\n2147483647\n'` | kód 0, stdout `'-2147483648 2147483647\n'` |
| 55 | Přetečení při výpočtu zachová dřívější výstup | stdin `'2147483647\n'` | kód 2, stderr `INTEGER_OVERFLOW`, stdout `'před\n'` |
| 56 | Výpis PL/0 před výstupem programu | `--vypis-instrukce` | kód 0, výpis PL/0 před stdout programu, stdout `'5\n'` |
| 57 | Výchozí varianta chybové hlášky zakrývá vulgaritu | — | kód 1, stderr `MISSING_TECKA`, v hlášce `[_]`, stdout `''` |
| 58 | Přepínač --sproste zachová kód chyby a změní text | `--sproste` | kód 1, stderr `MISSING_TECKA`, v hlášce `vole`, stdout `''` |
