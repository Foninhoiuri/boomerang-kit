# Boomerang Kit (antigo Kit Web)

**Software, app instalável e site com base forte desde o primeiro dia, sem "AI slop".** [Read in English](README.md).

Direção do começo ao fim, com etapas que a IA não pula (o gancho mede arquivos, não relatos), **módulos que rodam** (servidor e
tela) copiados para o projeto e o **bumerangue**: o módulo melhorado num projeto volta neutro para o kit, e o próximo projeto
já nasce melhor. Feito para IAs de código (Claude Code; outras leem o [AGENTS.md](AGENTS.md)).

| Parte | O que faz | Comando |
| --- | --- | --- |
| **Direção** | conduz e mede o projeto em sete etapas, da ideia ao `DESIGN.md` | `instalar`, `estado` |
| **Componentes** | 15 peças React da casa, 1.399 instaláveis de 7 bibliotecas e o [inventário de 34](INVENTARIO.md), com busca em português | `buscar`, `componentes` |
| **Referências** | bibliotecas, inspiração e skills, com licença e cuidado de venda | `referencias`, `adicionar` |
| **Módulos** | código que roda (o primeiro é o `acesso`: primeiro acesso, entrar, sair, senha provisória e troca), com versão, vitrine e volta ao kit | `modulos`, `instalar-modulo`, `devolver`, `atualizar` |

## Precisa de

- Python 3.9+ (no Windows com o lançador `py`; nos outros, `python3`)
- Git no Windows (o Bash dos ganchos vem com ele)
- Node 22.12+ com npm, para React e Vite
- Chrome, Edge ou Chromium, para as capturas
- Internet na primeira instalação

O `instalar` confere cada item e termina com erro dizendo o que falta.

## Começar um projeto

Como plugin do Claude Code:

```
/plugin marketplace add Foninhoiuri/boomerang-kit
/plugin install boomerang-kit@boomerang-kit
```

Depois, em qualquer pasta, diga "use o Boomerang Kit". Sem o plugin:

```bash
git clone https://github.com/Foninhoiuri/boomerang-kit.git
python boomerang-kit/kitweb.py instalar PASTA_DO_PROJETO          # app, painel, ferramenta
python boomerang-kit/kitweb.py instalar PASTA_DO_PROJETO --site   # site de empresa: inclui a skill Taste
```

A pasta precisa existir. Depois:

1. Abra uma **sessão nova** do Claude Code na pasta do projeto (os ganchos só carregam no início) e aceite os ganchos, se ele perguntar.
2. Peça o que quer com as suas palavras. Não precisa citar marca, direção de arte nem método.
3. A IA explica o que entendeu e pergunta sobre produto, símbolo e estrutura antes de escrever a tela.
4. `python boomerang-kit/kitweb.py estado PASTA_DO_PROJETO` mostra a etapa e o que falta.

## O que o instalar faz

1. Baixa as skills na versão fixada em `skills.json`: Impeccable, Ponytail, ux-heuristics e, com `--site`, Taste. Baixa também os
   agentes e o motor do Impeccable, conferido por SHA-256.
2. Copia método, componentes, acervo e catálogo para `.claude/kitweb`. O projeto não depende mais desta pasta.
3. Liga os ganchos em `.claude/settings.json` e escreve a orientação em `CLAUDE.md` e `AGENTS.md`, sem tocar no resto deles.
4. Dependências: pasta nova ganha base React + Vite + TypeScript, com os componentes em `src/kit`, e `npm install`. Projeto React
   existente recebe a instalação do que falta, pelo gerenciador que já usa. Projeto sem React não é alterado.
5. Acrescenta ao `.gitignore` o que não vai para o repositório.

Rodar de novo atualiza. Depois de clonar o projeto em outro computador, rode `instalar` outra vez: as skills não são versionadas.

## Passo a passo e pontos de medição

O gancho mede **arquivos do projeto**, nunca o relato da IA. Método completo: [DIRECAO.md](DIRECAO.md).

| Etapa | O que é medido | Quando cobra |
| --- | --- | --- |
| 1 Produto | `PRODUCT.md`: quem usa, quando, para quê | antes da tela |
| 2 Marca | `marca/`: significado, SVG, paleta e o que o símbolo faz em cada estado | antes da tela |
| 3 Estrutura | qual foi escolhida e por quem | antes da tela |
| 4 Contrato | `.impeccable/surfaces/`: dado que o símbolo mostra, `HIERARQUIA:` (N1, N2, ação principal) e peças que existem | antes da tela |
| 5 Construir | campo cru do navegador que a casa já tem é barrado | ao gravar |
| 6 Conferir | capturas de celular e computador, símbolo em uso e veredito `APROVADO` com o teste do olho semicerrado | ao terminar |
| 7 Registrar | `DESIGN.md` | aparece no `estado` |

A parte visual segue [PRINCIPIOS.md](PRINCIPIOS.md): como um designer sênior decide uma tela (tarefa, hierarquia de conteúdo e
visual, Gestalt, leitura, escalas, arquitetura de componentes, estados, interação, densidade, acessibilidade), com a fonte de cada
um. Servidor e módulo sem tela não passam por eles. Pedir "melhore o visual" segue o roteiro de lá, e no fim o gancho cobra a
hierarquia de cada tela mexida.

Ajuste em tela que já existe passa só por 5 e 6. Limites: a trava não julga a qualidade do texto, um script externo escapa dela e
no fim ela cobra uma vez.

## Componentes e referências

```bash
python kitweb.py buscar grafico de area
python kitweb.py componentes --ver hora
python kitweb.py componentes --copiar PASTA/src
python kitweb.py referencias shaders
python kitweb.py referencias --ver magicui   # a ficha e o que a biblioteca tem dentro
python kitweb.py adicionar --id x --nome X --url https://x.dev --categoria componentes --licenca MIT
cd componentes && npm install && npm run dev    # galeria e playground, porta 8660
```

## Módulos

```bash
python kitweb.py modulos --ver acesso           # telas, botões e endpoints
python kitweb.py instalar-modulo acesso PASTA   # copia para o projeto, com versão e impressão digital em kitweb.json
python kitweb.py devolver acesso PASTA          # melhoria do projeto vira proposta; --aplicar só neutra, testada e com o sim
python kitweb.py atualizar acesso PASTA         # traz a versão nova (recusa se o projeto mudou o módulo)
cd modulos && npm install && npm run vitrine    # vitrine, porta 8661
```

Para contribuir com todos: [CONTRIBUTING.md](CONTRIBUTING.md).

## Manutenção

`python kitweb.py teste` depois de mexer. `python kitweb.py manter` renova o acervo, confere links e avisa skill com versão nova
(não troca sozinho). Skill nova: entrada em `skills.json` com commit exato e licença lida.

## Licenças

O kit é [MIT](LICENSE). Componentes portados de terceiros: [componentes/kit/LICENCAS.md](componentes/kit/LICENCAS.md). No catálogo, `conferir` quer dizer que
ninguém verificou, e parte paga é só referência. A palavra final é a do site oficial.
