---
name: branch-review
description: Code review aktuální větve proti origin/main podle pravidel z AGENTS.md. Výstup uloží do .claude/reviews/<větev>.md, sám nic neopravuje. Použij, když uživatel chce review větve nebo PR před mergem.
---

# Review větve proti origin/main

Cíl: najít problémy dřív, než je najde druhý člen týmu nebo cvičící. **Nic neopravuj**, jen zapiš nálezy.

## Postup

1. `git fetch origin` a zjisti název větve: `git branch --show-current`.
2. Získej změny: `git diff origin/main...HEAD` (a `git diff --stat origin/main...HEAD` pro přehled).
   Kvůli kontextu čti celé dotčené soubory, ne jen diff.
3. Přečti `AGENTS.md` a `docs/gramatika.ebnf`.
4. Projdi tyto body:
   - **Pravidla z AGENTS.md** – zákaz parsovacích knihoven a runtime závislostí, styl (anotace,
     dataclasses, `match`, žádné globály), kód anglicky a texty pro uživatele česky.
   - **Soulad s gramatikou** – odpovídají metody parseru pravidlům v `gramatika.ebnf`? Je nová
     konstrukce v gramatice?
   - **Hlášky** – každý `GrznarError("KOD", …)` v diffu má klíč v `MESSAGES_RUDE` i `MESSAGES_POLITE`
     (`grep -n 'GrznarError(' -r src/`). Žádné chybové texty mimo `errors.py`.
   - **Příklady** – nová konstrukce má `examples/*.grz` i `.out`.
   - **Rozhraní** – změnil se `tokens.py`, `ast_nodes.py`, `symbol_table.py` nebo
     `instructions.py`? Pokud ano, vypiš, které další moduly změna ovlivní, a zda je to v PR
     označené.
   - **Obhajitelnost** – je kód srozumitelný? Označ chytré zkratky, metaprogramování, zbytečné
     abstrakce a místa, která by autor těžko vysvětlil.
   - **Testy** – pokrývají změny? Spusť `pytest` a `ruff check` a výsledek uveď.
5. Zapiš výstup do `.claude/reviews/<větev>.md` (lomítka v názvu větve nahraď `-`).

## Formát výstupu

```markdown
# Review: <větev> (<datum>, <krátký hash HEAD>)

Shrnutí: 1–3 věty.

## Blokující
- `src/grznar/analysis/parser.py:42` – popis problému. Návrh: …

## Doporučené
- …

## Drobnosti
- …

## Ověření
- pytest: …
- ruff check: …
```

Prázdnou sekci ponech s „žádné“. Každý nález musí mít odkaz `soubor:řádek`.
Blokující = porušení AGENTS.md, chyba v logice, rozbité testy, neoznačená změna rozhraní.
