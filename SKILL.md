---
name: kit-web
description: "Direção do começo ao fim de um projeto web (produto, marca, estrutura, contrato, construção, conferência), componentes próprios e referências. Use ao criar ou melhorar site, app, painel ou tela, ao escolher componente e ao guardar biblioteca ou referência nova."
---

# Boomerang Kit (Kit Web)

Versão do plugin, em inglês: [skills/boomerang-kit/SKILL.md](skills/boomerang-kit/SKILL.md).

Três partes. Cada uma funciona sozinha; juntas, levam um projeto do começo ao fim.

| Parte | Para quê | Comando |
| --- | --- | --- |
| **Direção** | conduz e mede o projeto em sete etapas | `kitweb.py instalar PASTA [--site]`, `kitweb.py estado PASTA` |
| **Componentes** | peças prontas: da casa, 7 bibliotecas instaláveis e o inventário de 34 | `kitweb.py buscar TERMOS`, `componentes --ver ID`, `componentes --copiar PASTA/src` |
| **Referências** | bibliotecas, inspiração e skills, com licença | `kitweb.py referencias TERMOS`, `adicionar ...` |

**Projeto novo ou existente:** `python kitweb.py instalar PASTA`. Ele põe dentro do projeto as skills (versão fixada em `skills.json`),
o método, os componentes e o gancho, e escreve a orientação no `CLAUDE.md` e no `AGENTS.md`. O projeto não depende mais desta pasta.

**O método está em [DIRECAO.md](DIRECAO.md)** e só lá. A parte visual (tela, componente, CSS) segue [PRINCIPIOS.md](PRINCIPIOS.md);
pedido de "melhorar o visual" usa o roteiro de lá. O gancho (`direcao.py`) lembra dele a cada rodada, barra tela nova antes da hora,
barra campo cru do navegador que a casa já tem e, no fim, cobra captura, veredito e o símbolo em uso. Ele mede arquivos, não relatos.

## Regras

- Reutilizar antes de criar. Extrair é usar o código original, nunca uma versão reescrita.
- Parte paga de biblioteca é só referência. No fim do projeto, registre a licença do que entrou.
- Achou biblioteca ou referência nova: `adicionar` na hora. Licença não conferida fica `conferir`.
- Componente novo da casa: `componentes/kit/` (regra pura em `formato.ts`, com teste), bloco em `docs.json`, entrada na galeria
  (`cd componentes && npm run dev`, porta 8660). Campo de formulário sempre aceita `name`.
- Comportamento igual é um componente só, com variante. Número fora de campo usa `Numero`.

## Manutenção

`python kitweb.py teste` depois de mexer. `python kitweb.py manter` de tempos em tempos (acervo, links e versão das skills).
Skill nova no método: entrada em `skills.json` com commit exato e licença lida.
