# Direção: do começo ao fim de um projeto

Sete etapas. Cada uma deixa um **arquivo no projeto**, e a trava mede o arquivo, não o relato da IA. Veio da conversa que
gerou o Ritmo (28/11/2026): o caráter do app não nasceu na hora de codar, nasceu de três decisões tomadas antes (o que o
símbolo **significa**, qual **estrutura** a tela tem e o que o símbolo **faz** em cada tela) e de um revisor que cobrou.

**Conte o caminho.** Antes de começar, diga em até três linhas o que entendeu, em que etapa o projeto está e o que vem. Ao
fechar cada etapa, uma linha: o que decidiu e por quê. Pare para perguntar só onde está escrito **pergunte**.

**Parte visual pelos princípios.** Toda tela, componente e CSS segue [PRINCIPIOS.md](PRINCIPIOS.md) (tarefa, hierarquia de conteúdo,
hierarquia visual, Gestalt, leitura, escalas, componentes, estados, interação, densidade, acessibilidade, conferência). Servidor,
módulo sem tela e publicação não passam por eles. Cada mudança visual se explica ao usuário pelo nome do princípio.

## 1. Produto → `PRODUCT.md`
Quem usa, em que momento, qual tarefa, o que é sucesso, o que nunca pode acontecer. Leia o código e as notas antes; o que
sobrar, **pergunte**, uma por vez, com a sua resposta sugerida. Liste o ciclo inteiro do que o usuário cria (criar, ver, editar,
apagar, desfazer): o que ficar fora fica escrito. Skill: `impeccable` (init).

## 2. Marca → `marca/IDENTIDADE.md` e `marca/*.svg`
A identidade vem **antes** da tela, mesmo que ninguém peça.
1. **Significado:** uma frase ligando o símbolo ao que o produto faz (Ritmo: "a rotina é uma batida constante; a onda termina
   no ponto da próxima batida"). Sem essa frase o símbolo é enfeite e não há o que animar. Traga três opções e **pergunte**.
   Já existe logo aprovada? Refine, não troque, e escreva o significado dela.
2. **Geometria em código** (script que gera o SVG, ou SVG à mão), com o traço separado em partes animáveis.
3. **Paleta com nome e função:** três a seis cores; um acento só, usado onde significa algo.
4. **O símbolo trabalhando:** tabela `## Símbolo na interface` com o que ele faz em cada estado.

| Estado | O que o símbolo faz | Dado que ele mostra |
| --- | --- | --- |
| abrir | se desenha uma vez | nenhum |
| progresso | preenche até a fração | feito / meta |
| esperando | corre em laço no lugar do spinner | em andamento |
| cumprido | a parte final acende no acento | meta batida |
| vazio | fica apagado, com convite | nada ainda |

5. `Componente: caminho` do componente único que desenha o símbolo (no Ritmo, `web/src/onda.tsx`). Ele respeita movimento reduzido.

## 3. Estrutura → escolha do usuário
Cinco a sete estruturas da tela tiradas da **tarefa**, não do tema. Mostre três bem diferentes, cada uma com tese, primeira dobra e
risco, e **pergunte** qual. Sorteio e página de decisão: `impeccable concept-seed` e `serve-question` (não envie o ping de telemetria).

## 4. Contrato da tela → `.impeccable/surfaces/NOME.md`
Um por tela, com o arquivo da tela citado nele. Blocos: `THESIS`, `OWN-WORLD`, `STORY`, `FIRST VIEWPORT` (celular), `DESKTOP` (a tela a 1280px: o que muda, ex. menu lateral, colunas, painel ao lado; nunca o layout do celular esticado) e `FORM`, mais três do Kit:
- `ESCOLHA:` a estrutura e quem escolheu. Sem usuário para perguntar, escreva `IA, sem resposta` e avise.
- `MARCA:` qual estado do símbolo aparece aqui e **que dado ele mostra**. Se não aparece, por quê. É daqui que sai a animação.
- `HIERARQUIA:` o que importa nesta tela, decidido **antes** do estilo (princípio 2): `N1` (o que o olho vê primeiro, um ou dois
  itens), `N2` (apoia a decisão), `N3` (consulta eventual), `Ação` (a principal, uma só) e `Fora` (o que saiu ou ficou escondido, e
  onde mora). Sem `N1`, `N2` e `Ação` o gancho barra a tela nova.
- `PECAS:` uma por linha, procuradas com `buscar`: `kit:ID`, `acervo:LIB/NOME`, `lib:ID`, `arquivo:CAMINHO` ou `novo:NOME=por que nada serviu`.
  Ordem: projeto, casa, acervo, biblioteca, novo. Formulário também é tela: data, hora, valor, número e cor usam a peça da casa.
  **A casa tem 15 peças; o acervo, centenas.** Só peça da casa não passa: rode `buscar` com vários termos da tela (lista, carrinho,
  orçamento, folha inferior, card, tabela, gráfico, animação...) e cite ao menos uma `acervo:` ou `lib:`; se nada serviu, o bloco
  `SEM-ACERVO:` diz os termos buscados e por quê.
  Extrair algo que já existe é usar o código **original**, nunca uma versão reescrita.

**Página que vende ou convence (proposta, site, landing): `PLANO:` antes do código.** Ordem de Igor, dezembro de 2026. Estude
primeiro o que faz aquele tipo de página converter, com fonte; depois escreva o plano **por seção**: a pergunta do leitor que ela
responde, o texto, o visual, a peça, o movimento e a função de cada um, no celular e no PC. Sem função, sai. Uma cena marcante, o resto
quieto. No contrato: `PLANO: caminho, aguardando NOME`; o gancho barra toda tela e CSS do projeto até virar `aprovado por NOME em
DD/MM/AAAA`, e só o sim do usuário na conversa autoriza essa troca. Se a ferramenta serve a vários clientes, planeje o modelo geral e
use clientes só como prova. Exemplo: `Jarvis/Conhecimento/Nexis/Projetos/Modelo de proposta da Nexis.md`.

## 5. Construir → código
Leia `impeccable/reference/craft-floor.md` e siga o Ponytail. O visual sai do `HIERARQUIA:` do contrato, aplicando
[PRINCIPIOS.md](PRINCIPIOS.md) de 3 a 11, nessa ordem: níveis, grupos, leitura, escalas e cor, peças, os cinco estados, interação,
densidade e PC, acessibilidade. Site de empresa: some a skill `design-taste-frontend`. App, painel ou
ferramenta: **não** use a Taste, as regras dela são de site.

## 6. Conferir → `.impeccable/review/`
Abra e faça a tarefa principal do começo ao fim **pela tela** (preencher o formulário, salvar, recarregar), não por dado
semeado. Clique em tudo, e salve uma captura com `mobile` (até 600px de largura) e outra com `desktop` (1000px ou mais) no nome, depois da última edição; o gancho lê a largura do PNG.
Pergunta obrigatória ao revisor, além do símbolo: **a 1280px o layout foi repensado para PC ou é o do celular esticado?** Tela nova: revisor
que não viu a conversa (`impeccable-finish-reviewer`), veredito em `.impeccable/review/veredito.md`, com
`APROVADO` ou `REPROVADO` na primeira linha; reprovado, corrija e peça de novo. Pergunta obrigatória ao revisor:
**o símbolo está mostrando um dado ou virou um logotipo decorativo?** E o teste do olho semicerrado (princípio 12): o revisor desfoca
as capturas e escreve no veredito a linha `HIERARQUIA:` com o que continuou visível e se bate com o `N1` e a `Ação` do contrato.

## 7. Registrar → `DESIGN.md`
Escrito a partir do que ficou pronto (`impeccable-documenter`), para a próxima tela nascer igual.

## Ajuste em tela que já existe
Não refaz as etapas 1 a 4. Vale a peça da casa no lugar do campo cru, o contrato da tela se houver, e a etapa 6.

**Pedido de melhorar o visual** (visual, layout, hierarquia, aparência, "está feio"): siga o roteiro "Melhore o visual" de
[PRINCIPIOS.md](PRINCIPIOS.md). O `HIERARQUIA:` no contrato da tela vem primeiro (sem contrato, crie um só com esse bloco); no fim, o
gancho cobra esse bloco de cada tela mexida, as capturas e o veredito com a linha `HIERARQUIA:`.
