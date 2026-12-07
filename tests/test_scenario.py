"""Acceptance scenarios from the manual (docs/testovaci-scenare.md)."""

import argparse
import io
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent

import pytest


@dataclass(frozen=True)
class Case:
    number: int
    category: str
    title: str
    source: str
    stdout: str = ""
    stdin: str = ""
    status: int = 0
    error: str = ""
    flags: tuple[str, ...] = ()
    wrap: bool = True
    bom: bool = False
    listing: bool = False
    diagnostic: str = ""

    def program(self) -> str:
        body = dedent(self.source).strip()
        if self.wrap:
            return f"JDEM NA TO\n{body}\nHOTOVO VOLE\n"
        return f"{body}\n"

    def expected(self) -> str:
        parts = [f"návratový kód {self.status}"]
        if self.error:
            parts.append(f"stderr obsahuje {self.error}")
        if self.diagnostic:
            parts.append(f"v hlášce je {self.diagnostic!r}")
        if self.listing:
            parts.append("výpis instrukcí PL/0 před výstupem")
        parts.append(f"stdout {self.stdout!r}")
        return ", ".join(parts)


CASES = (
    Case(1, "Lexika a struktura", "Prázdný program", ""),
    Case(2, "Lexika a struktura", "Víceslovná klíčová slova přes bílé znaky a UTF-8 BOM",
         'JDEM\nNA\tTO\nZARVI("start") TECKA\nHOTOVO\nVOLE', "start\n", wrap=False, bom=True),
    Case(3, "Lexika a struktura", "Komentáře s diakritikou, PROSTE a příkaz přes dva řádky", '''
         // příklad
         /* poznámka
            na více řádcích */
         PROSTE ZARVI(
             pet) TECKA
         ''', "5\n"),
    Case(4, "Lexika a struktura", "Velikost písmen rozlišuje a od operátoru A", '''
         TAKJAK a = JO TECKA
         KILA cvik = dva TECKA
         ZARVI(a A JO, cvik) TECKA
         ''', "JO 2\n"),
    Case(5, "Lexika a struktura", "Číslice jako literál", "ZARVI(42) TECKA",
         status=1, error="UNKNOWN_CHARACTER"),
    Case(6, "Lexika a struktura", "Diakritika v identifikátoru", "KILA počet TECKA",
         status=1, error="UNKNOWN_CHARACTER"),
    Case(7, "Lexika a struktura", "Neukončený komentář", "/* text",
         status=1, error="UNTERMINATED_COMMENT"),
    Case(8, "Lexika a struktura", "Chybějící TECKA", "KILA vaha = sto",
         status=1, error="MISSING_TECKA"),
    Case(9, "Lexika a struktura", "Příkaz za koncem programu",
         'JDEM NA TO\nHOTOVO VOLE\nZARVI("navíc") TECKA',
         status=1, error="CODE_AFTER_END", wrap=False),

    Case(10, "Čísla a výrazy", "Nula, složené číslo a maximální literál",
         "ZARVI(nula, dva tisice tri sta ctyricet dva, "
         "devet set devadesat devet tisic devet set devadesat devet) TECKA",
         "0 2342 999999\n"),
    Case(11, "Čísla a výrazy", "Chybný tvar stovek", "ZARVI(tri sto) TECKA",
         status=1, error="INVALID_NUMBER"),
    Case(12, "Čísla a výrazy", "Dva sousední literály bez čárky", "ZARVI(pet sest) TECKA",
         status=1, error="INVALID_NUMBER"),
    Case(13, "Čísla a výrazy", "Literál nad dokumentovaným limitem", "ZARVI(tisic tisic) TECKA",
         status=1, error="NUMBER_TOO_LARGE"),
    Case(14, "Čísla a výrazy", "Větší číslo vzniklé výpočtem a unární mínus",
         "ZARVI(tisic * tisic, -sedm, -(dva + tri)) TECKA", "1000000 -7 -5\n"),
    Case(15, "Čísla a výrazy", "Priorita, závorky a asociativita odčítání",
         "ZARVI(dva + tri * ctyri, (dva + tri) * ctyri, deset - tri - dva) TECKA", "14 20 5\n"),
    Case(16, "Čísla a výrazy", "Dělení a modulo se záporným operandem",
         "ZARVI(-sedm / dva, -sedm % dva, sedm % -dva) TECKA", "-3 -1 1\n"),
    Case(17, "Čísla a výrazy", "Priorita logických operátorů a porovnání",
         "ZARVI(JO NEBO NESMYSL A NESMYSL, NE pet == pet, JO != NESMYSL) TECKA", "JO NESMYSL JO\n"),
    Case(18, "Čísla a výrazy", "Logické A vyhodnotí i pravý operand", '''
         KILA x TECKA
         SEZER(x) TECKA
         ZARVI(x != nula A sto / x > dva) TECKA
         ''', stdin="0\n", status=2, error="DIVISION_BY_ZERO"),
    Case(19, "Čísla a výrazy", "Ternární operátor vyhodnotí jen vybranou větev", '''
         KILA x TECKA
         SEZER(x) TECKA
         KILA vysledek = PAKLIZE (x == nula) pet JINAC sto / x TECKA
         ZARVI(vysledek) TECKA
         ''', "5\n", stdin="0\n"),

    Case(20, "Proměnné a typy", "Výchozí hodnoty všech tří typů", '''
         KILA x TECKA
         TAKJAK stav TECKA
         KECY text TECKA
         ZARVI(x, stav) TECKA
         ZARVI(text) TECKA
         ''', "0 NESMYSL\n\n"),
    Case(21, "Proměnné a typy", "Konstanta se záporným číslem a násobné přiřazení", '''
         PR KILA POCET = -dva TECKA
         KILA x, y, z TECKA
         x = y = z = POCET TECKA
         ZARVI(x, y, z) TECKA
         ''', "-2 -2 -2\n"),
    Case(22, "Proměnné a typy", "Paralelní přiřazení prohodí původní hodnoty", '''
         KILA x = jedna, y = dva TECKA
         {x, y} = {y, x} TECKA
         ZARVI(x, y) TECKA
         ''', "2 1\n"),
    Case(23, "Proměnné a typy", "Lokální proměnná zastíní globální", '''
         KILA x = jedna TECKA
         PAKLIZE (JO) {
             KILA x = dva TECKA
             ZARVI(x) TECKA
         }
         ZARVI(x) TECKA
         ''', "2\n1\n"),
    Case(24, "Proměnné a typy", "Přiřazení do konstanty",
         "PR KILA POCET = pet TECKA\nPOCET = sest TECKA",
         status=1, error="ASSIGNMENT_TO_CONSTANT"),
    Case(25, "Proměnné a typy", "Přiřazení pravdivostní hodnoty do KILA", "KILA x = JO TECKA",
         status=1, error="TYPE_MISMATCH"),
    Case(26, "Proměnné a typy", "Použití před deklarací", "ZARVI(x) TECKA\nKILA x TECKA",
         status=1, error="UNDECLARED_IDENTIFIER"),
    Case(27, "Proměnné a typy", "Neshoda počtů při paralelním přiřazení",
         "KILA x, y TECKA\n{x, y} = {jedna} TECKA",
         status=1, error="PARALLEL_COUNT_MISMATCH"),

    Case(28, "Podmínky a větvení", "PAKLIZE, JINAC PAKLIZE a JINAC", '''
         KILA x = dva TECKA
         PAKLIZE (x == jedna) {
             ZARVI("první") TECKA
         } JINAC PAKLIZE (x == dva) {
             ZARVI("druhá") TECKA
         } JINAC {
             ZARVI("jiná") TECKA
         }
         ''', "druhá\n"),
    Case(29, "Podmínky a větvení", "Podmínka typu KILA je chyba",
         "KILA x = jedna TECKA\nPAKLIZE (x) { ZARVI(x) TECKA }",
         status=1, error="CONDITION_NOT_BOOLEAN"),
    Case(30, "Podmínky a větvení", "COPAK s konstantou a bez propadávání", '''
         PR KILA TRIDA = -dva TECKA
         COPAK (-dva) {
             DYZ TRIDA: ZARVI("shoda") TECKA
             DYZ nula: ZARVI("nula") TECKA
             VOSTATNI: ZARVI("jiné") TECKA
         }
         COPAK (pet) {
             DYZ jedna: ZARVI("jeden") TECKA
             VOSTATNI: ZARVI("výchozí") TECKA
         }
         ''', "shoda\nvýchozí\n"),
    Case(31, "Podmínky a větvení", "Duplicitní větev DYZ",
         "COPAK (jedna) { DYZ jedna: ZARVI(jedna) TECKA DYZ jedna: ZARVI(dva) TECKA }",
         status=1, error="DUPLICATE_CASE"),

    Case(32, "Cykly", "DOKAVAD může vynechat tělo", '''
         KILA x = jedna TECKA
         DOKAVAD (x < jedna) { ZARVI("navíc") TECKA }
         ZARVI(x) TECKA
         ''', "1\n"),
    Case(33, "Cykly", "SERIE s výchozím krokem, zahrnutým koncem a výslednou hodnotou", '''
         KILA i TECKA
         SERIE i = jedna DO tri { ZARVI(i) TECKA }
         ZARVI(i) TECKA
         ''', "1\n2\n3\n4\n"),
    Case(34, "Cykly", "SERIE se záporným krokem",
         "KILA i TECKA\nSERIE i = deset DO jedna PO -tri { ZARVI(i) TECKA }", "10\n7\n4\n1\n"),
    Case(35, "Cykly", "SERIE vyhodnotí konec před přiřazením počátku a jen jednou", '''
         KILA i = tri TECKA
         SERIE i = jedna DO i { ZARVI(i) TECKA }
         ''', "1\n2\n3\n"),
    Case(36, "Cykly", "JEDEM v SERIE přejde na přičtení kroku", '''
         KILA i TECKA
         SERIE i = jedna DO ctyri {
             PAKLIZE (i == dva) { JEDEM TECKA }
             ZARVI(i) TECKA
         }
         ''', "1\n3\n4\n"),
    Case(37, "Cykly", "KASLU NA TO ve vnořeném cyklu ukončí jen vnitřní cyklus", '''
         KILA i, j TECKA
         SERIE i = jedna DO dva {
             SERIE j = jedna DO tri {
                 PAKLIZE (j == dva) { KASLU NA TO TECKA }
                 ZARVI(i, j) TECKA
             }
         }
         ''', "1 1\n2 1\n"),
    Case(38, "Cykly", "MAKEJ DOKAVAD proběhne i při nepravdivé podmínce",
         "MAKEJ { ZARVI(jedna) TECKA } DOKAVAD (NESMYSL) TECKA", "1\n"),
    Case(39, "Cykly", "MAKEJ AZ končí splněním podmínky", '''
         KILA x = dva TECKA
         MAKEJ {
             ZARVI(x) TECKA
             x = x - jedna TECKA
         } AZ (x == nula) TECKA
         ''', "2\n1\n"),
    Case(40, "Cykly", "Nulový krok v SERIE",
         "KILA i TECKA\nSERIE i = jedna DO ctyri PO nula { ZARVI(i) TECKA }",
         status=1, error="ZERO_STEP"),

    Case(41, "Funkce a procedury", "Rekurzivní faktoriál", '''
         CVIK KILA fakt(KILA x) {
             PAKLIZE (x <= jedna) { VPAL jedna TECKA }
             VPAL x * fakt(x - jedna) TECKA
         }
         ZARVI(fakt(pet)) TECKA
         ''', "120\n"),
    Case(42, "Funkce a procedury", "Parametr předaný hodnotou a přístup ke globální proměnné", '''
         KILA puvodni = pet, globalni TECKA
         CVIK zapis(KILA x) {
             x = x + jedna TECKA
             globalni = x TECKA
         }
         zapis(puvodni) TECKA
         ZARVI(puvodni, globalni) TECKA
         ''', "5 6\n"),
    Case(43, "Funkce a procedury", "Chybějící návratová hodnota na jedné cestě", '''
         CVIK KILA funkce(KILA x) {
             PAKLIZE (x > nula) { VPAL jedna TECKA }
         }
         ''', status=1, error="MISSING_RETURN"),
    Case(44, "Funkce a procedury", "Nesprávný počet argumentů", '''
         CVIK KILA funkce(KILA x) { VPAL x TECKA }
         ZARVI(funkce()) TECKA
         ''', status=1, error="WRONG_ARGUMENT_COUNT"),

    Case(45, "Řetězce KECY", "Diakritika, kopie hodnoty a změna délky", '''
         KECY prvni = "Ahoj, makáči!", druha = prvni TECKA
         prvni = "Já" TECKA
         ZARVI(prvni, druha) TECKA
         prvni = "Delší než původní text" TECKA
         ZARVI(prvni) TECKA
         ''', "Já Ahoj, makáči!\nDelší než původní text\n"),
    Case(46, "Řetězce KECY", "Escape sekvence v literálu i výpisu proměnné", r'''
         KECY text = "uvozovka: \" a lomítko: \\" TECKA
         ZARVI(text) TECKA
         ZARVI("přímý literál") TECKA
         ''', 'uvozovka: " a lomítko: \\\npřímý literál\n'),
    Case(47, "Řetězce KECY", "Parametr KECY a řetězec vrácený z lokální proměnné", '''
         CVIK KECY pozdrav(KECY zprava) {
             KECY lokalni = zprava TECKA
             VPAL lokalni TECKA
         }
         KECY vysledek = pozdrav("Nazdar!") TECKA
         ZARVI(vysledek) TECKA
         ''', "Nazdar!\n"),
    Case(48, "Řetězce KECY", "Porovnání řetězců je typová chyba", 'ZARVI("a" == "a") TECKA',
         status=1, error="TYPE_MISMATCH"),
    Case(49, "Řetězce KECY", "Sčítání řetězců je typová chyba", 'ZARVI("a" + "b") TECKA',
         status=1, error="TYPE_MISMATCH"),
    Case(50, "Řetězce KECY", "Neukončený řetězec", 'KECY zprava = "ahoj',
         status=1, error="UNTERMINATED_STRING"),

    Case(51, "Vstup, běhové chyby a CLI", "SEZER čte záporné celé číslo s okolními mezerami",
         "KILA x TECKA\nSEZER(x) TECKA\nZARVI(x * dva) TECKA", "-42\n", stdin="  -21  \n"),
    Case(52, "Vstup, běhové chyby a CLI", "SEZER odmítne desetinný vstup",
         "KILA x TECKA\nSEZER(x) TECKA", stdin="1.25\n", status=2, error="INVALID_INPUT"),
    Case(53, "Vstup, běhové chyby a CLI", "SEZER ohlásí konec vstupu",
         "KILA x TECKA\nSEZER(x) TECKA", status=2, error="INVALID_INPUT"),
    Case(54, "Vstup, běhové chyby a CLI", "SEZER přijme obě hranice KILA",
         "KILA x, y TECKA\nSEZER(x) TECKA\nSEZER(y) TECKA\nZARVI(x, y) TECKA",
         "-2147483648 2147483647\n", stdin="-2147483648\n2147483647\n"),
    Case(55, "Vstup, běhové chyby a CLI", "Přetečení při výpočtu zachová dřívější výstup", '''
         KILA x TECKA
         SEZER(x) TECKA
         ZARVI("před") TECKA
         ZARVI(x + jedna) TECKA
         ''', "před\n", stdin="2147483647\n", status=2, error="INTEGER_OVERFLOW"),
    Case(56, "Vstup, běhové chyby a CLI", "Výpis PL/0 před výstupem programu",
         "KILA x = dva + tri TECKA\nZARVI(x) TECKA", "5\n",
         flags=("--vypis-instrukce",), listing=True),
    Case(57, "Vstup, běhové chyby a CLI", "Výchozí varianta chybové hlášky zakrývá vulgaritu",
         "KILA vaha = sto", status=1, error="MISSING_TECKA", diagnostic="[_]"),
    Case(58, "Vstup, běhové chyby a CLI", "Přepínač --sproste zachová kód chyby a změní text",
         "KILA vaha = sto", status=1, error="MISSING_TECKA",
         flags=("--sproste",), diagnostic="vole"),
)


def write_program(case: Case, directory: Path) -> Path:
    path = directory / f"scenar_{case.number:02d}.grz"
    path.write_bytes(case.program().encode("utf-8-sig" if case.bom else "utf-8"))
    return path


def failure_reason(case: Case, status: int, stdout: str, stderr: str) -> str:
    """Czech reason why the run does not match the case, "" when it does."""
    if status != case.status:
        return "jiný návratový kód"
    if case.error:
        if not re.search(rf"(?m)^\s*chyba\s+{re.escape(case.error)}\b", stderr):
            return "chybí očekávaný kód chyby na stderr"
        if case.diagnostic and case.diagnostic not in stderr:
            return "chybí očekávaný text v hlášce"
    elif stderr:
        return "neočekávaný výstup na stderr"
    if case.listing:
        if not stdout.endswith(case.stdout):
            return "chybí výstup programu za výpisem instrukcí"
        instructions = stdout[: -len(case.stdout)]
        for opcode in ("INT", "WRI", "RET"):
            if not re.search(rf"(?m)^\s*\d+\s+{opcode}\s+-?\d+\s+-?\d+\b", instructions):
                return f"ve výpisu chybí instrukce {opcode}"
    elif stdout != case.stdout:
        return "jiný výstup na stdout"
    return ""


@pytest.mark.parametrize("mode", [[], ["--bez-optimalizace"]], ids=["opt", "bez-opt"])
@pytest.mark.parametrize("case", CASES, ids=lambda case: f"{case.number:02d}")
def test_scenario(
    case: Case,
    mode: list[str],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # imported here, so that main() with --exe runs without the package installed
    from grznar import cli

    # cli.main() in this process is much faster than a new Python process per run
    monkeypatch.setattr(sys, "stdin", io.StringIO(case.stdin))
    status = cli.main([str(write_program(case, tmp_path)), *case.flags, *mode])
    output = capsys.readouterr()
    reason = failure_reason(case, status, output.out, output.err)
    assert reason == "", (reason, case.expected(), output)


def main() -> int:
    """Run the cases by hand: `python tests/test_scenario.py [--exe dist/grznar.exe]`.

    Unlike test_scenario, every run is a separate process, so it also checks the built exe.
    """
    # Windows console defaults to cp1252, which cannot print the Czech scenario titles
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Akceptační scénáře Grznar++ podle manuálu.")
    parser.add_argument("--exe", type=Path, help="cesta k sestavenému grznar.exe")
    parser.add_argument("--rezim", choices=("oba", "normalni", "bez-optimalizace"), default="oba")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--seznam", action="store_true", help="vypíše přehled testů")
    actions.add_argument("--zdroj", type=int, help="vypíše zdroj zvoleného programu .grz")
    parser.add_argument(
        "--jen", nargs="+", type=int, metavar="ID", help="spustí jen uvedené scénáře"
    )
    args = parser.parse_args()
    cases_by_number = {case.number: case for case in CASES}
    unknown = set(args.jen or []) - cases_by_number.keys()
    if args.zdroj is not None and args.zdroj not in cases_by_number:
        unknown.add(args.zdroj)
    if unknown:
        parser.error(f"Neznámá ID scénářů: {sorted(unknown)}")
    cases = [case for case in CASES if args.jen is None or case.number in args.jen]
    if args.seznam:
        for case in cases:
            print(f"{case.number:02d} {case.category} / {case.title} / {case.expected()}")
        return 0
    if args.zdroj is not None:
        case = cases_by_number[args.zdroj]
        if case.bom:
            sys.stdout.write("﻿")
        sys.stdout.write(case.program())
        return 0

    command = [str(args.exe.resolve())] if args.exe else [sys.executable, "-m", "grznar"]
    modes = ("normalni", "bez-optimalizace") if args.rezim == "oba" else (args.rezim,)
    environment = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        probe = subprocess.run(
            [*command, "--help"], capture_output=True, env=environment, timeout=10
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"Překladač nelze spustit: {exc}", file=sys.stderr)
        return 2
    if probe.returncode:
        print(
            "Překladač se nespustil. Spusť skript z prostředí s nainstalovaným grznar.",
            file=sys.stderr,
        )
        print(probe.stderr.decode("utf-8", errors="replace"), file=sys.stderr, end="")
        return 2

    failed = 0
    with tempfile.TemporaryDirectory(prefix="grznar-test-") as directory:
        for case in cases:
            path = write_program(case, Path(directory))
            for mode in modes:
                flags = ["--bez-optimalizace"] if mode == "bez-optimalizace" else []
                label = f"{case.number:02d} [{mode}] {case.title}"
                try:
                    result = subprocess.run(
                        [*command, str(path), *case.flags, *flags],
                        input=case.stdin,
                        capture_output=True,
                        encoding="utf-8",
                        errors="replace",
                        env=environment,
                        timeout=10,
                    )
                except (OSError, subprocess.TimeoutExpired) as exc:
                    print(f"FAIL {label}: {exc}")
                    failed += 1
                    continue
                reason = failure_reason(case, result.returncode, result.stdout, result.stderr)
                if reason:
                    failed += 1
                    print(f"FAIL {label}: {reason}")
                    print(f"  Očekáváno: {case.expected()}")
                    print(
                        f"  Skutečnost: kód {result.returncode}, "
                        f"stdout={result.stdout!r}, stderr={result.stderr!r}"
                    )
                else:
                    print(f"OK   {label}")
    total = len(cases) * len(modes)
    print(f"\n{total - failed}/{total} běhů prošlo, {failed} selhalo.")
    return int(failed != 0)


if __name__ == "__main__":
    raise SystemExit(main())
