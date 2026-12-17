# Contributing to Boomerang Kit

[Português abaixo](#contribuindo-com-o-boomerang-kit).

Thanks for helping people build without AI slop. Good contributions: a module improved in a real project, a new module, a fix,
a translation, a reference with its license checked.

## Giving a module back

The kit installed by the plugin is a read-only copy, so give back from a clone:

1. Fork and clone this repository.
2. `python kitweb.py devolver NAME YOUR_PROJECT` writes the proposal to `modulos/NAME/proposta/` and shows the diff.
3. Make it **neutral**: no brand, client or product names, no project copy, no business rules. What belongs to your project
   stays in your project. Configuration goes through options or CSS tokens (`var(--acento, #2f5bea)`), not hardcoded values.
4. `python kitweb.py devolver NAME YOUR_PROJECT --aplicar --nota "what improved" [--tipo menor|maior]` runs the module test, bumps
   the version and writes the CHANGELOG. `maior` means people using the module must change something: say what in the note.
5. Open a pull request. CI runs every check; a maintainer reviews neutrality and taste.

## A new module

`modulos/NAME/` with:

- `modulo.json`: `versao`, `resumo`, `depende`, `teste`, `api`, `instalar`, `telas` (name, what it does, buttons), `endpoints`
  (method, path, what it does, receives, returns), `tokens`. Copy the shape of `modulos/acesso/modulo.json`.
- `arquivos/`: exactly the paths the files take inside a project (`api/...`, `web/src/modulos/NAME/...`).
- `teste.ts` (or a command in `teste`) that fails when the module breaks.
- `vitrine.tsx`: the demo shown in the showcase.
- `CHANGELOG.md`.

Rules: standard library first (Node 24 `node:http`, `node:sqlite`, `node:crypto`; Python stdlib), no new dependency for what a few
lines do, secrets only from the environment, accessible by default (labels, focus, 44 px targets, reduced motion).

## Checks

```bash
python kitweb.py teste                 # kit, hook and module round trip
cd modulos && node --test */teste.ts   # every module's own test (Node 24)
claude plugin validate .               # plugin and marketplace manifests
```

Never commit `.env`, keys, tokens, passwords or real customer data. Licenses: never guess; if you didn't check, write `conferir`.

---

# Contribuindo com o Boomerang Kit

Obrigado por ajudar a criar sem "AI slop". Bem-vindos: módulo melhorado num projeto de verdade, módulo novo, correção, tradução,
referência com licença conferida.

**Devolver um módulo:** o kit do plugin é uma cópia só de leitura; devolva a partir de um clone.

1. Faça um fork e clone o repositório.
2. `python kitweb.py devolver NOME SEU_PROJETO` grava a proposta em `modulos/NOME/proposta/` e mostra a diferença.
3. Deixe **neutro**: sem marca, nome de cliente ou produto, texto do projeto ou regra de negócio. O que é do projeto fica no projeto.
4. `python kitweb.py devolver NOME SEU_PROJETO --aplicar --nota "o que melhorou" [--tipo menor|maior]` roda o teste, sobe a versão e
   escreve o CHANGELOG.
5. Abra o pull request. A verificação automática roda tudo; quem mantém revisa neutralidade e acabamento.

**Módulo novo:** mesma estrutura do `modulos/acesso/` (`modulo.json`, `arquivos/`, `teste.ts`, `vitrine.tsx`, `CHANGELOG.md`).
Biblioteca padrão primeiro, nenhuma dependência nova para o que se faz em poucas linhas, segredo só do ambiente, acessível por padrão.

**Conferir:** `python kitweb.py teste`, `cd modulos && node --test */teste.ts` e `claude plugin validate .`. Nunca commite `.env`,
chaves, tokens, senhas ou dados reais de cliente.
