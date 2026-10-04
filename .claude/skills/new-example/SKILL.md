---
name: new-example
description: Podle zadání vytvoří nový ukázkový program examples/<nazev>.grz a odpovídající očekávaný výstup .out a ověří je přes CLI. Použij, když uživatel chce nový příklad nebo test jazykové konstrukce.
---

# Nový příklad

1. Ujasni si, co má příklad ukázat (jedna konstrukce nebo jeden algoritmus). Název souboru
   česky bez diakritiky, malými písmeny: `examples/<nazev>.grz`.
2. Přečti `docs/gramatika.ebnf` a existující příklady. Používej jen konstrukce, které gramatika
   obsahuje. Pokud konstrukce chybí, zastav se a řekni to (pravidlo 5 v AGENTS.md).
3. Napiš program. Na začátek dej komentář, co ukazuje. Výstup musí být deterministický.
4. Napiš `examples/<nazev>.out` **ručně z hlavy / výpočtem**, ne zkopírováním výstupu
   překladače – jinak test nic neověřuje. Pozor na koncový řádek (`\n`).
5. Ověř: `python -m grznar examples/<nazev>.grz` a porovnej s `.out`, pak `pytest tests/test_examples.py`.
6. Když se výstup liší, nejdřív zjisti, jestli je chyba v příkladu, nebo v překladači.
   Překladač neopravuj, pokud o to uživatel nepožádal – popiš rozdíl.
