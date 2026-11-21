"""Compiler error class and user-facing error messages.

Role: error reporting shared by all phases, see docs/architektura.md (Chyby).
Input: error codes raised as GrznarError by any phase, codes and texts follow
    docs/chybove-hlasky.md.
Output: Czech message text for cli.py through message().
Responsible for:
    - GrznarError(code, line, column, **params)
    - MESSAGES_RUDE and MESSAGES_POLITE with the same keys (checked by an assert)
    - choosing the message set (rude only with --sproste) and filling in the {name}-style
      parameters
Not responsible for:
    - catching and printing errors (cli.py)
    - internal compiler errors, which are not GrznarError and stay in English
"""


class GrznarError(Exception):
    """Error in the compiled program. `code` is a key into the message dicts.

    `params` fill the placeholders of the message, e.g.
    `GrznarError("UNDECLARED_IDENTIFIER", 3, 5, name="x")` for `{name}`.
    """

    def __init__(self, code: str, line: int, column: int, **params: object) -> None:
        super().__init__(code)
        self.code = code
        self.line = line
        self.column = column
        self.params = params


MESSAGES_RUDE: dict[str, str] = {
    "UNKNOWN_CHARACTER": (
        "Co je to za znak `{char}`, vole? Jsme v Čechách. Takovou píčovinu sem nepiš."
    ),
    "INVALID_NUMBER": (
        "`{text}`? Tohle není číslo, to je píčovina. Z padesáti bodů IQ ti dneska zbylo deset, "
        "co?"
    ),
    "NUMBER_TOO_LARGE": "`{text}`? Tolik nedá ani profík. Neplácej si do prsou.",
    "UNTERMINATED_STRING": (
        "Otevřels uvozovky a nedotáhls to. Když už něco děláš, tak to dělej pořádně, vole."
    ),
    "UNTERMINATED_COMMENT": "Komentář bez `*/`. Furt kecy a kecy a konec žádnej.",
    "UNEXPECTED_TOKEN": (
        "Čekal jsem `{expected}` a ty mi tam cpeš `{found}`. Můžeš mi oponovat, můžeš "
        "nesouhlasit, to je tak všechno, co s tím můžeš dělat."
    ),
    "MISSING_TECKA": (
        "Chybí `TECKA`. Příkaz bez tečky je poloviční dřep a poloviční dřepy nejsou dřepy, vole."
    ),
    "MISSING_CLOSING_BRACE": "Chybí `}`. Blok jsi nedotáh jak svoje série. Z tohodle nic neroste.",
    "MISSING_CLOSING_PAREN": "Chybí `)`. Máš dvě ruce, dvě nohy a mozek. Občas ho použij.",
    "MISSING_MAIN": (
        "Kde je `JDEM NA TO`? Bez toho není program. Neexistuje, nejde to, v životě to bez "
        "toho neuděláš. Tečka."
    ),
    "MISSING_PROGRAM_END": (
        "Chybí `HOTOVO VOLE`. Chtít nestačí, vole. Když už něco děláš, tak to dotáhni do konce."
    ),
    "UNEXPECTED_END_OF_FILE": (
        "Soubor skončil dřív než tvoje série. Profíkovi stačí tři, ty nedáš ani jednu."
    ),
    "CODE_AFTER_END": "Po `HOTOVO VOLE` už nic. Jdi domů. Tečka.",
    "INVALID_ASSIGNMENT_TARGET": (
        "Do `{found}` nic nepřiřadíš. Zapomeň na všechno, co ses naučil, a začni znova."
    ),
    "DUPLICATE_DEFAULT": "Dvakrát `VOSTATNI`? Proto máte nohy jak kuřata.",
    "RESERVED_WORD_AS_IDENTIFIER": "`{name}` je obsazený. Na tohle nemáš, vymysli si vlastní.",
    "NESTING_TOO_DEEP": (
        "Tolik závorek do sebe? Tohle nezvedne ani profík, vole. Rozděl to na menší kusy."
    ),
    "UNDECLARED_IDENTIFIER": (
        "`{name}`? Tohle nikdo nezná. Nejdřív to nadeklaruj. Přemejšlej, používej hlavu."
    ),
    "DUPLICATE_DECLARATION": "`{name}` už tu máš, vole. Furt dokola jak debil.",
    "ASSIGNMENT_TO_CONSTANT": (
        "`{name}` je rekord a rekord se nemění. Vtip je v tom, že se mi vždycky daří bejt "
        "nejlepší, ty ho nepřepíšeš."
    ),
    "TYPE_MISMATCH": (
        "Čekal jsem `{expected}`, dostal jsem `{found}`. Kód je vizitka tvý inteligence a tahle "
        "vizitka je na hovno."
    ),
    "CONDITION_NOT_BOOLEAN": (
        "Podmínka musí bejt TAKJAK. Buď JO, nebo NESMYSL. `{found}` nikoho nezajímá, stejně jako "
        "břicho."
    ),
    "NOT_A_FUNCTION": "`{name}` není cvik, tohle nezacvičíš. Seš debil, podívej se do kódu znova.",
    "WRONG_ARGUMENT_COUNT": (
        "`{name}` chce `{expected}` opakování a ty dáš `{found}`. Z takovejch vymrdanejch sérií "
        "nohy nerostou."
    ),
    "MISSING_RETURN": "Cvik `{name}` nic nevpálí. Zkus to takhle půl roku, uvidíš, jestli kecám.",
    "RETURN_OUTSIDE_FUNCTION": "`VPAL` mimo cvik? Co chceš vpálit, když nic nezvedáš, mrdko?",
    "RETURN_VALUE_IN_PROCEDURE": (
        "Tahle procedura nic nevrací. Neplácej si do prsou a nic nevpaluj."
    ),
    "BREAK_OUTSIDE_LOOP": "`KASLU NA TO` mimo sérii? Ještě jsi ani nezačal a už na to kašleš.",
    "CONTINUE_OUTSIDE_LOOP": "`JEDEM` kam, vole? Žádná série neběží.",
    "ZERO_STEP": "Krok nula? Takhle se série nikdy nedokončí. Přešlapuješ na místě jak kuře, vole.",
    "DUPLICATE_CASE": (
        "`DYZ {value}` tam máš dvakrát. Spousta z vás jezdí pět sérií jak dementi, profíkovi "
        "stačí jedna."
    ),
    "NOT_A_VARIABLE": "`{name}` je cvik, ne proměnná. Cvik se cvičí, do něj se nic neukládá.",
    "PARALLEL_COUNT_MISMATCH": (
        "Vlevo máš `{expected}` a vpravo `{found}`. Činka musí bejt vyvážená, jinak spadne."
    ),
    "DUPLICATE_TARGET": (
        "`{name}` máš vlevo dvakrát. Dva cviky na jednu partii najednou, to nejde."
    ),
    "CASE_LABEL_NOT_CONSTANT": (
        "`DYZ {name}`? Návěští je číslo nebo PR, ne něco, co se mění každou sérii."
    ),
    "DIVISION_BY_ZERO": "Dělit nulou? Nebuďte nuly a začněte dřepovat.",
    "STACK_OVERFLOW": (
        "Přetížils to. Lepší je žít rok jako tygr než deset let jako krysa, ale tohle je moc "
        "i na tygra."
    ),
    "INVALID_INPUT": "Tohle není číslo, tohle je výmluva. Chtít nestačí.",
    "INTEGER_OVERFLOW": "Přeložils to. Tolik se na tyč nevejde ani profíkovi.",
    "FILE_NOT_FOUND": "`{path}` neexistuje. Beru si sluchátka, abych tě neposlouchal.",
    "FILE_NOT_READABLE": "`{path}` se nedá přečíst. Seš debil, podívej se na to znova.",
    "WRONG_FILE_EXTENSION": "Tohle není `.grz`. Když už hadry, tak aspoň nějakou značku.",
    "WRONG_ARGUMENTS": (
        "Takhle se to nespouští, vole. Přemejšlej, používej hlavu a podívej se do `--help`."
    ),
}

MESSAGES_POLITE: dict[str, str] = {
    "UNKNOWN_CHARACTER": "Co je to za znak `{char}`, [_]? Jsme v Čechách. Takovou [_] sem nepiš.",
    "INVALID_NUMBER": (
        "`{text}`? Tohle není číslo, to je [_]. Z padesáti bodů IQ ti dneska zbylo deset, co?"
    ),
    "NUMBER_TOO_LARGE": "`{text}`? Tolik nedá ani profík. Neplácej si do prsou.",
    "UNTERMINATED_STRING": (
        "Otevřels uvozovky a nedotáhls to. Když už něco děláš, tak to dělej pořádně, [_]."
    ),
    "UNTERMINATED_COMMENT": "Komentář bez `*/`. Furt kecy a kecy a konec žádnej.",
    "UNEXPECTED_TOKEN": (
        "Čekal jsem `{expected}` a ty mi tam cpeš `{found}`. Můžeš mi oponovat, můžeš "
        "nesouhlasit, to je tak všechno, co s tím můžeš dělat."
    ),
    "MISSING_TECKA": (
        "Chybí `TECKA`. Příkaz bez tečky je poloviční dřep a poloviční dřepy nejsou dřepy, [_]."
    ),
    "MISSING_CLOSING_BRACE": "Chybí `}`. Blok jsi nedotáh jak svoje série. Z tohodle nic neroste.",
    "MISSING_CLOSING_PAREN": "Chybí `)`. Máš dvě ruce, dvě nohy a mozek. Občas ho použij.",
    "MISSING_MAIN": (
        "Kde je `JDEM NA TO`? Bez toho není program. Neexistuje, nejde to, v životě to bez "
        "toho neuděláš. Tečka."
    ),
    "MISSING_PROGRAM_END": (
        "Chybí `HOTOVO [_]`. Chtít nestačí, [_]. Když už něco děláš, tak to dotáhni do konce."
    ),
    "UNEXPECTED_END_OF_FILE": (
        "Soubor skončil dřív než tvoje série. Profíkovi stačí tři, ty nedáš ani jednu."
    ),
    "CODE_AFTER_END": "Po `HOTOVO [_]` už nic. Jdi domů. Tečka.",
    "INVALID_ASSIGNMENT_TARGET": (
        "Do `{found}` nic nepřiřadíš. Zapomeň na všechno, co ses naučil, a začni znova."
    ),
    "DUPLICATE_DEFAULT": "Dvakrát `VOSTATNI`? Proto máte nohy jak kuřata.",
    "RESERVED_WORD_AS_IDENTIFIER": "`{name}` je obsazený. Na tohle nemáš, vymysli si vlastní.",
    "NESTING_TOO_DEEP": (
        "Tolik závorek do sebe? Tohle nezvedne ani profík, [_]. Rozděl to na menší kusy."
    ),
    "UNDECLARED_IDENTIFIER": (
        "`{name}`? Tohle nikdo nezná. Nejdřív to nadeklaruj. Přemejšlej, používej hlavu."
    ),
    "DUPLICATE_DECLARATION": "`{name}` už tu máš, [_]. Furt dokola jak [_].",
    "ASSIGNMENT_TO_CONSTANT": (
        "`{name}` je rekord a rekord se nemění. Vtip je v tom, že se mi vždycky daří bejt "
        "nejlepší, ty ho nepřepíšeš."
    ),
    "TYPE_MISMATCH": (
        "Čekal jsem `{expected}`, dostal jsem `{found}`. Kód je vizitka tvý inteligence a tahle "
        "vizitka je na [_]."
    ),
    "CONDITION_NOT_BOOLEAN": (
        "Podmínka musí bejt TAKJAK. Buď JO, nebo NESMYSL. `{found}` nikoho nezajímá, stejně jako "
        "břicho."
    ),
    "NOT_A_FUNCTION": "`{name}` není cvik, tohle nezacvičíš. Seš [_], podívej se do kódu znova.",
    "WRONG_ARGUMENT_COUNT": (
        "`{name}` chce `{expected}` opakování a ty dáš `{found}`. Z takovejch [_] sérií nohy "
        "nerostou."
    ),
    "MISSING_RETURN": "Cvik `{name}` nic nevpálí. Zkus to takhle půl roku, uvidíš, jestli kecám.",
    "RETURN_OUTSIDE_FUNCTION": "`VPAL` mimo cvik? Co chceš vpálit, když nic nezvedáš, [_]?",
    "RETURN_VALUE_IN_PROCEDURE": (
        "Tahle procedura nic nevrací. Neplácej si do prsou a nic nevpaluj."
    ),
    "BREAK_OUTSIDE_LOOP": "`KASLU NA TO` mimo sérii? Ještě jsi ani nezačal a už na to kašleš.",
    "CONTINUE_OUTSIDE_LOOP": "`JEDEM` kam, [_]? Žádná série neběží.",
    "ZERO_STEP": "Krok nula? Takhle se série nikdy nedokončí. Přešlapuješ na místě jak kuře, [_].",
    "DUPLICATE_CASE": (
        "`DYZ {value}` tam máš dvakrát. Spousta z vás jezdí pět sérií jak [_], profíkovi stačí "
        "jedna."
    ),
    "NOT_A_VARIABLE": "`{name}` je cvik, ne proměnná. Cvik se cvičí, do něj se nic neukládá.",
    "PARALLEL_COUNT_MISMATCH": (
        "Vlevo máš `{expected}` a vpravo `{found}`. Činka musí bejt vyvážená, jinak spadne."
    ),
    "DUPLICATE_TARGET": (
        "`{name}` máš vlevo dvakrát. Dva cviky na jednu partii najednou, to nejde."
    ),
    "CASE_LABEL_NOT_CONSTANT": (
        "`DYZ {name}`? Návěští je číslo nebo PR, ne něco, co se mění každou sérii."
    ),
    "DIVISION_BY_ZERO": "Dělit nulou? Nebuďte nuly a začněte dřepovat.",
    "STACK_OVERFLOW": (
        "Přetížils to. Lepší je žít rok jako tygr než deset let jako krysa, ale tohle je moc "
        "i na tygra."
    ),
    "INVALID_INPUT": "Tohle není číslo, tohle je výmluva. Chtít nestačí.",
    "INTEGER_OVERFLOW": "Přeložils to. Tolik se na tyč nevejde ani profíkovi.",
    "FILE_NOT_FOUND": "`{path}` neexistuje. Beru si sluchátka, abych tě neposlouchal.",
    "FILE_NOT_READABLE": "`{path}` se nedá přečíst. Seš [_], podívej se na to znova.",
    "WRONG_FILE_EXTENSION": "Tohle není `.grz`. Když už hadry, tak aspoň nějakou značku.",
    "WRONG_ARGUMENTS": (
        "Takhle se to nespouští, [_]. Přemejšlej, používej hlavu a podívej se do `--help`."
    ),
}

assert MESSAGES_RUDE.keys() == MESSAGES_POLITE.keys(), "both message sets must have the same keys"


def message(code: str, polite: bool, params: dict[str, object] | None = None) -> str:
    """Return the message for an error code from the chosen set with parameters filled in.

    Uses str.replace instead of str.format, because some messages contain a literal `}`.
    """
    text = (MESSAGES_POLITE if polite else MESSAGES_RUDE)[code]
    for name, value in (params or {}).items():
        text = text.replace("{" + name + "}", str(value))
    return text
