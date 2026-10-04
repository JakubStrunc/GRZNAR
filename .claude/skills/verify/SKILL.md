---
name: verify
description: Ověří projekt – spustí pytest, ruff check a všechny příklady z examples/ přes CLI a na konci shrne, co prošlo. Použij po změně kódu nebo před PR.
---

# Ověření projektu

Spouštěj z kořene repozitáře. Nic neopravuj, jen hlas výsledky.

1. `pytest` – zaznamenej počty passed / failed / skipped.
2. `ruff check` – zaznamenej počet chyb.
3. Pro každý `examples/*.grz`:
   ```sh
   python -m grznar examples/<nazev>.grz > .claude/tmp/<nazev>.actual
   ```
   a porovnej s `examples/<nazev>.out` (`diff`). Pokud balíček není nainstalovaný, nastav
   `PYTHONPATH=src`. Výstup obsahující `NotImplementedError` znamená „zatím neimplementováno“,
   ne selhání.
4. Na konci vypiš shrnutí:

```
pytest:     12 passed, 0 failed, 3 skipped
ruff:       OK
příklady:   faktorial OK, cykly OK, vetveni FAIL (rozdíl na řádku 3)
```

U každého selhání uveď stručně příčinu (první řádky chyby nebo diffu).
