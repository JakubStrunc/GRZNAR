## Co se mění

<!-- stručně, co PR dělá a proč -->

## Dotčené moduly

<!-- např. lexer.py, parser.py -->

## Mění se rozhraní (tokens/ast_nodes/symbol_table/instructions)?

- [ ] ne
- [ ] ano – co přesně a které další moduly změna ovlivní:

## Přidané příklady

<!-- examples/*.grz + .out -->

## Checklist

- [ ] větev je `<jmeno>/dev` nebo `<jmeno>/devN` a má v sobě aktuální `origin/main`
- [ ] `pytest` prošel
- [ ] `ruff check` prošel
- [ ] `docs/gramatika.ebnf` je aktualizovaná (pokud se mění jazyk)
- [ ] nové kódy chyb mají hlášku v `MESSAGES_RUDE` i `MESSAGES_POLITE`
