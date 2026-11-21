# Grznar++

Překladač jazyka Grznar++ (`.grz`) do PL/0 s vlastním interpretem. Semestrální práce KIV/FJP.

## Rychlý start

```sh
pip install -e ".[dev]"
python -m grznar examples/faktorial.grz
python -m grznar examples/faktorial.grz --sproste --vypis-instrukce
```

Na macOS a Linuxu se místo `python` používá `python3` (`python3 -m grznar …`, `python3 -m pytest`).

## Vývoj

```sh
pytest          # testy včetně všech examples/*.grz
ruff check      # lint
python build.py # dist/grznar.exe
```

Exe se staví jen na Windows (`build.py`), nebo na jakémkoli systému přes GitHub workflow
`build-exe.yml`, ze kterého se stáhne artefakt `grznar-exe`.
