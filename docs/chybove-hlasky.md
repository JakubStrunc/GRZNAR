# Grznar++: chybové hlášky

Přehled všech chybových kódů a jejich hlášek. Kódy jsou anglicky (identifikátory v kódu,
pravidlo 4), hlášky česky.

- **Slušná** varianta je výchozí, v kódu slovník `MESSAGES_POLITE`. Je to stejná hláška jako
  sprostá, jen sprostá slova jsou nahrazená `[_]`.
- **Sprostá** varianta se vypisuje s přepínačem `--sproste`, v kódu slovník `MESSAGES_RUDE`.

Proměnné části jsou ve složených závorkách (`{name}`, `{expected}`), doplňuje je `message()`
z atributů `GrznarError`.

## Formát výpisu

```
chyba <KÓD>, řádek <ř>, sloupec <s>: <hláška>
```

```
> python -m grznar trenink.grz
chyba MISSING_TECKA, řádek 4, sloupec 18: Chybí `TECKA`. Příkaz bez tečky je poloviční dřep a poloviční dřepy nejsou dřepy, [_].

> python -m grznar trenink.grz --sproste
chyba MISSING_TECKA, řádek 4, sloupec 18: Chybí `TECKA`. Příkaz bez tečky je poloviční dřep a poloviční dřepy nejsou dřepy, vole.
```

Návratové kódy: `0` v pořádku, `1` chyba překladu (lexer, parser, sémantika) nebo chyba CLI,
`2` běhová chyba. Běhové chyby znají jen řádek, výpis je `chyba <KÓD>, řádek <ř>: <hláška>`.
Chyby CLI nemají pozici, výpis je pak `chyba <KÓD>: <hláška>`.

---

## 1. Lexikální chyby

| Kód | Kdy nastane | Sprostá | Slušná |
|---|---|---|---|
| `UNKNOWN_CHARACTER` | znak, který jazyk nezná | Co je to za znak `{char}`, vole? Jsme v Čechách. Takovou píčovinu sem nepiš. | Co je to za znak `{char}`, [_]? Jsme v Čechách. Takovou [_] sem nepiš. |
| `INVALID_NUMBER` | špatně složená číslovka (`dvacet dvacet`) | `{text}`? Tohle není číslo, to je píčovina. Z padesáti bodů IQ ti dneska zbylo deset, co? | `{text}`? Tohle není číslo, to je [_]. Z padesáti bodů IQ ti dneska zbylo deset, co? |
| `NUMBER_TOO_LARGE` | číslo přesahuje podporovaný rozsah | `{text}`? Tolik nedá ani profík. Neplácej si do prsou. | `{text}`? Tolik nedá ani profík. Neplácej si do prsou. |
| `UNTERMINATED_STRING` | řetězec bez uzavírací uvozovky | Otevřels uvozovky a nedotáhls to. Když už něco děláš, tak to dělej pořádně, vole. | Otevřels uvozovky a nedotáhls to. Když už něco děláš, tak to dělej pořádně, [_]. |
| `UNTERMINATED_COMMENT` | `/*` bez `*/` | Komentář bez `*/`. Furt kecy a kecy a konec žádnej. | Komentář bez `*/`. Furt kecy a kecy a konec žádnej. |

## 2. Syntaktické chyby

| Kód | Kdy nastane | Sprostá | Slušná |
|---|---|---|---|
| `UNEXPECTED_TOKEN` | jiný token, než gramatika očekává | Čekal jsem `{expected}` a ty mi tam cpeš `{found}`. Můžeš mi oponovat, můžeš nesouhlasit, to je tak všechno, co s tím můžeš dělat. | Čekal jsem `{expected}` a ty mi tam cpeš `{found}`. Můžeš mi oponovat, můžeš nesouhlasit, to je tak všechno, co s tím můžeš dělat. |
| `MISSING_TECKA` | příkaz bez `TECKA` | Chybí `TECKA`. Příkaz bez tečky je poloviční dřep a poloviční dřepy nejsou dřepy, vole. | Chybí `TECKA`. Příkaz bez tečky je poloviční dřep a poloviční dřepy nejsou dřepy, [_]. |
| `MISSING_CLOSING_BRACE` | blok bez `}` | Chybí `}`. Blok jsi nedotáh jak svoje série. Z tohodle nic neroste. | Chybí `}`. Blok jsi nedotáh jak svoje série. Z tohodle nic neroste. |
| `MISSING_CLOSING_PAREN` | výraz nebo volání bez `)` | Chybí `)`. Máš dvě ruce, dvě nohy a mozek. Občas ho použij. | Chybí `)`. Máš dvě ruce, dvě nohy a mozek. Občas ho použij. |
| `MISSING_MAIN` | program nemá `JDEM NA TO` | Kde je `JDEM NA TO`? Bez toho není program. Neexistuje, nejde to, v životě to bez toho neuděláš. Tečka. | Kde je `JDEM NA TO`? Bez toho není program. Neexistuje, nejde to, v životě to bez toho neuděláš. Tečka. |
| `MISSING_PROGRAM_END` | chybí `HOTOVO VOLE` | Chybí `HOTOVO VOLE`. Chtít nestačí, vole. Když už něco děláš, tak to dotáhni do konce. | Chybí `HOTOVO [_]`. Chtít nestačí, [_]. Když už něco děláš, tak to dotáhni do konce. |
| `UNEXPECTED_END_OF_FILE` | soubor skončil uprostřed konstrukce | Soubor skončil dřív než tvoje série. Profíkovi stačí tři, ty nedáš ani jednu. | Soubor skončil dřív než tvoje série. Profíkovi stačí tři, ty nedáš ani jednu. |
| `CODE_AFTER_END` | kód za `HOTOVO VOLE` | Po `HOTOVO VOLE` už nic. Jdi domů. Tečka. | Po `HOTOVO [_]` už nic. Jdi domů. Tečka. |
| `INVALID_ASSIGNMENT_TARGET` | přiřazení do něčeho, co není proměnná | Do `{found}` nic nepřiřadíš. Zapomeň na všechno, co ses naučil, a začni znova. | Do `{found}` nic nepřiřadíš. Zapomeň na všechno, co ses naučil, a začni znova. |
| `DUPLICATE_DEFAULT` | `COPAK` má víc větví `VOSTATNI` | Dvakrát `VOSTATNI`? Proto máte nohy jak kuřata. | Dvakrát `VOSTATNI`? Proto máte nohy jak kuřata. |
| `RESERVED_WORD_AS_IDENTIFIER` | klíčové slovo nebo číslovka na místě identifikátoru (hlásí parser) | `{name}` je obsazený. Na tohle nemáš, vymysli si vlastní. | `{name}` je obsazený. Na tohle nemáš, vymysli si vlastní. |
| `NESTING_TOO_DEEP` | program je zanořený tak hluboko (zhruba sto úrovní závorek), že na něj překladač nestačí; bez pozice | Tolik závorek do sebe? Tohle nezvedne ani profík, vole. Rozděl to na menší kusy. | Tolik závorek do sebe? Tohle nezvedne ani profík, [_]. Rozděl to na menší kusy. |

## 3. Sémantické chyby

| Kód | Kdy nastane | Sprostá | Slušná |
|---|---|---|---|
| `UNDECLARED_IDENTIFIER` | nedeklarovaná proměnná nebo funkce | `{name}`? Tohle nikdo nezná. Nejdřív to nadeklaruj. Přemejšlej, používej hlavu. | `{name}`? Tohle nikdo nezná. Nejdřív to nadeklaruj. Přemejšlej, používej hlavu. |
| `DUPLICATE_DECLARATION` | dvojí deklarace ve stejném rozsahu | `{name}` už tu máš, vole. Furt dokola jak debil. | `{name}` už tu máš, [_]. Furt dokola jak [_]. |
| `ASSIGNMENT_TO_CONSTANT` | přiřazení do `PR` | `{name}` je rekord a rekord se nemění. Vtip je v tom, že se mi vždycky daří bejt nejlepší, ty ho nepřepíšeš. | `{name}` je rekord a rekord se nemění. Vtip je v tom, že se mi vždycky daří bejt nejlepší, ty ho nepřepíšeš. |
| `TYPE_MISMATCH` | nesoulad typů | Čekal jsem `{expected}`, dostal jsem `{found}`. Kód je vizitka tvý inteligence a tahle vizitka je na hovno. | Čekal jsem `{expected}`, dostal jsem `{found}`. Kód je vizitka tvý inteligence a tahle vizitka je na [_]. |
| `CONDITION_NOT_BOOLEAN` | podmínka není `TAKJAK` | Podmínka musí bejt TAKJAK. Buď JO, nebo NESMYSL. `{found}` nikoho nezajímá, stejně jako břicho. | Podmínka musí bejt TAKJAK. Buď JO, nebo NESMYSL. `{found}` nikoho nezajímá, stejně jako břicho. |
| `NOT_A_FUNCTION` | volání něčeho, co není funkce | `{name}` není cvik, tohle nezacvičíš. Seš debil, podívej se do kódu znova. | `{name}` není cvik, tohle nezacvičíš. Seš [_], podívej se do kódu znova. |
| `WRONG_ARGUMENT_COUNT` | špatný počet argumentů | `{name}` chce `{expected}` opakování a ty dáš `{found}`. Z takovejch vymrdanejch sérií nohy nerostou. | `{name}` chce `{expected}` opakování a ty dáš `{found}`. Z takovejch [_] sérií nohy nerostou. |
| `MISSING_RETURN` | funkce s typem bez `VPAL` | Cvik `{name}` nic nevpálí. Zkus to takhle půl roku, uvidíš, jestli kecám. | Cvik `{name}` nic nevpálí. Zkus to takhle půl roku, uvidíš, jestli kecám. |
| `RETURN_OUTSIDE_FUNCTION` | `VPAL` mimo funkci | `VPAL` mimo cvik? Co chceš vpálit, když nic nezvedáš, mrdko? | `VPAL` mimo cvik? Co chceš vpálit, když nic nezvedáš, [_]? |
| `RETURN_VALUE_IN_PROCEDURE` | `VPAL hodnota` v proceduře | Tahle procedura nic nevrací. Neplácej si do prsou a nic nevpaluj. | Tahle procedura nic nevrací. Neplácej si do prsou a nic nevpaluj. |
| `BREAK_OUTSIDE_LOOP` | `KASLU NA TO` mimo cyklus | `KASLU NA TO` mimo sérii? Ještě jsi ani nezačal a už na to kašleš. | `KASLU NA TO` mimo sérii? Ještě jsi ani nezačal a už na to kašleš. |
| `CONTINUE_OUTSIDE_LOOP` | `JEDEM` mimo cyklus | `JEDEM` kam, vole? Žádná série neběží. | `JEDEM` kam, [_]? Žádná série neběží. |
| `ZERO_STEP` | `SERIE … PO nula`, krok cyklu je nula | Krok nula? Takhle se série nikdy nedokončí. Přešlapuješ na místě jak kuře, vole. | Krok nula? Takhle se série nikdy nedokončí. Přešlapuješ na místě jak kuře, [_]. |
| `NOT_A_VARIABLE` | jméno funkce použité jako proměnná (`x = f TECKA`, `f = jedna TECKA`) | `{name}` je cvik, ne proměnná. Cvik se cvičí, do něj se nic neukládá. | `{name}` je cvik, ne proměnná. Cvik se cvičí, do něj se nic neukládá. |
| `PARALLEL_COUNT_MISMATCH` | paralelní přiřazení má vlevo jiný počet proměnných než vpravo výrazů | Vlevo máš `{expected}` a vpravo `{found}`. Činka musí bejt vyvážená, jinak spadne. | Vlevo máš `{expected}` a vpravo `{found}`. Činka musí bejt vyvážená, jinak spadne. |
| `DUPLICATE_TARGET` | stejná proměnná je v paralelním přiřazení vlevo víckrát (`{a, a} = {deset, dvacet}`) | `{name}` máš vlevo dvakrát. Dva cviky na jednu partii najednou, to nejde. | `{name}` máš vlevo dvakrát. Dva cviky na jednu partii najednou, to nejde. |
| `CASE_LABEL_NOT_CONSTANT` | návěští `DYZ` je proměnná, ne konstanta `PR KILA` | `DYZ {name}`? Návěští je číslo nebo PR, ne něco, co se mění každou sérii. | `DYZ {name}`? Návěští je číslo nebo PR, ne něco, co se mění každou sérii. |
| `DUPLICATE_CASE` | `COPAK` má dvakrát stejnou větev `DYZ` | `DYZ {value}` tam máš dvakrát. Spousta z vás jezdí pět sérií jak dementi, profíkovi stačí jedna. | `DYZ {value}` tam máš dvakrát. Spousta z vás jezdí pět sérií jak [_], profíkovi stačí jedna. |

## 4. Běhové chyby

| Kód | Kdy nastane | Sprostá | Slušná |
|---|---|---|---|
| `DIVISION_BY_ZERO` | dělení nebo modulo nulou | Dělit nulou? Nebuďte nuly a začněte dřepovat. | Dělit nulou? Nebuďte nuly a začněte dřepovat. |
| `STACK_OVERFLOW` | přetečení zásobníku | Přetížils to. Lepší je žít rok jako tygr než deset let jako krysa, ale tohle je moc i na tygra. | Přetížils to. Lepší je žít rok jako tygr než deset let jako krysa, ale tohle je moc i na tygra. |
| `INVALID_INPUT` | řádek vstupu pro `SEZER` neobsahuje jedno celé číslo (i prázdný vstup) | Tohle není číslo, tohle je výmluva. Chtít nestačí. | Tohle není číslo, tohle je výmluva. Chtít nestačí. |
| `INTEGER_OVERFLOW` | výsledek výpočtu nebo číslo ze `SEZER` je mimo rozsah `KILA` (32 bitů se znaménkem) | Přeložils to. Tolik se na tyč nevejde ani profíkovi. | Přeložils to. Tolik se na tyč nevejde ani profíkovi. |

## 5. Chyby CLI

| Kód | Kdy nastane | Sprostá | Slušná |
|---|---|---|---|
| `FILE_NOT_FOUND` | zdrojový soubor neexistuje | `{path}` neexistuje. Beru si sluchátka, abych tě neposlouchal. | `{path}` neexistuje. Beru si sluchátka, abych tě neposlouchal. |
| `FILE_NOT_READABLE` | soubor nejde přečíst | `{path}` se nedá přečíst. Seš debil, podívej se na to znova. | `{path}` se nedá přečíst. Seš [_], podívej se na to znova. |
| `WRONG_FILE_EXTENSION` | soubor nemá příponu `.grz` | Tohle není `.grz`. Když už hadry, tak aspoň nějakou značku. | Tohle není `.grz`. Když už hadry, tak aspoň nějakou značku. |
| `WRONG_ARGUMENTS` | špatně zadané argumenty (chybí soubor, neznámý přepínač); pod hláškou se vypíše řádek `použití:` | Takhle se to nespouští, vole. Přemejšlej, používej hlavu a podívej se do `--help`. | Takhle se to nespouští, [_]. Přemejšlej, používej hlavu a podívej se do `--help`. |

---

## Poznámky k implementaci

- Každý kód musí mít hlášku v obou slovnících (pravidlo 4). Test může projít všechny kódy
  a ověřit, že klíče `MESSAGES_RUDE` a `MESSAGES_POLITE` jsou totožné.
- Pozice: lexikální a syntaktické chyby mají řádek i sloupec, sémantické pozici uzlu AST,
  běhové jen řádek z `Instruction.line`. `MISSING_TECKA`, `MISSING_CLOSING_PAREN`
  a `MISSING_CLOSING_BRACE` ukazují hned za poslední token, za kterým chybí (konec řádku
  s příkazem bez tečky), ostatní syntaktické chyby na token, u kterého parser selhal.
- Chybové příklady v `examples/errors/` mají v `.err` jen kód a řádek, takže testy fungují
  se sprostou i slušnou variantou.