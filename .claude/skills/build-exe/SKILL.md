---
name: build-exe
description: Postup pro sestavení dist/grznar.exe přes Nuitku – lokálně na Windows přes build.py, nebo přes GitHub workflow build-exe.yml a stažení artefaktu. Použij jen na výslovný pokyn k buildu.
---

# Build grznar.exe

Build se dělá jen na výslovný pokyn (AGENTS.md, pravidlo 8). Před buildem musí projít `pytest`.

## A) Lokálně na Windows

```sh
pip install -e ".[dev]"   # obsahuje nuitka
python build.py
```

- `build.py` na jiném OS skončí s hláškou – pak použij variantu B.
- Nuitka si při prvním běhu stáhne C kompilátor (MinGW), trvá to několik minut.
- Výsledek: `dist/grznar.exe`. Ověř: `dist\grznar.exe examples\faktorial.grz`.

## B) Přes GitHub Actions

1. Spusť workflow ručně: `gh workflow run build-exe.yml --ref <větev>`
   (nebo pushni tag `v*`, ale tag jen na pokyn – je to push).
2. Sleduj běh: `gh run watch` (ID z `gh run list --workflow build-exe.yml`).
3. Stáhni artefakt: `gh run download <run-id> -n grznar-exe -D dist/`.
4. Ověř spuštěním na příkladu jako výše.
