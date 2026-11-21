---
name: sync-main
description: Aktualizuje aktuální vlastní dev větev (např. jastr/dev) – fetch a merge origin/main. Při jakémkoli konfliktu se zastaví a zeptá. Použij, když uživatel chce větev srovnat s mainem.
---

# Merge origin/main do vlastní dev větve

Tento skill sám o sobě je pokyn ke změně větve (AGENTS.md, pravidlo 9), ale **nepushuje**.
Každý má vlastní dlouhodobou dev větev (`jastr/dev` Jakub, `breznaa/dev` Adam), srovnává se
**mergem** `origin/main`, ne rebasem.

1. `git status` – pokud jsou necommitnuté změny, zastav se a zeptej se (commit / stash / zrušit).
2. Ověř aktuální větev (`git branch --show-current`). Musí to být vlastní dev větev toho, za koho
   pracuješ; na `main` ani na cizí větvi nic nedělej. Pokud nevíš, za koho pracuješ
   (Jakub, nebo Adam), zeptej se.
3. `git fetch origin`
4. `git merge origin/main`
5. Při jakémkoli konfliktu se zastav:
   - `git diff --name-only --diff-filter=U` – seznam konfliktních souborů.
   - Ukaž obě strany konfliktu a zeptej se, jak postupovat. Bez odpovědi nic nerozhoduj;
     případně nabídni `git merge --abort`.
6. Po dokončení spusť `pytest` a `ruff check`.
7. Shrň: kolik commitů z mainu přibylo, jestli byly konflikty a jak se vyřešily.
   Push (obyčejný, bez force) udělá uživatel.
