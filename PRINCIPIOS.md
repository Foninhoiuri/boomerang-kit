# Princípios de interface: como um designer sênior decide uma tela

Fonte única do Boomerang Kit para a parte **visual**. Vale para toda tela, componente e CSS; **não** vale para servidor, módulo sem
tela, script ou publicação. O método ([DIRECAO.md](DIRECAO.md)) diz **quando** cada princípio entra; aqui está **o que** é, de onde vem
e como conferir. Ao mudar algo visual, explique ao usuário pelo nome do princípio ("rebaixei o código para cinza: hierarquia visual,
o secundário cede em vez de o primário gritar").

A ideia central: **hierarquia é uma decisão sobre o conteúdo antes de ser estilo.** Interface ruim quase nunca é falta de enfeite; é
informação jogada na tela sem ninguém ter decidido o que importa. A ordem abaixo é a ordem de trabalho: não pule para o 6 sem o 2.

## Onde cada um entra no método

| Princípio | Etapa | O que fica medido |
| --- | --- | --- |
| 1 Tarefa | 1 Produto, 3 Estrutura | `PRODUCT.md`, `ESCOLHA:` |
| 2 Hierarquia de conteúdo | 4 Contrato | bloco `HIERARQUIA:` (o gancho barra tela nova sem ele) |
| 3 a 11 | 5 Construir | o código e as capturas |
| 12 Conferir | 6 Conferir | linha `HIERARQUIA:` no veredito do revisor |

## 1. Tarefa antes da tela
**O que é:** toda tela existe para uma decisão ou ação do usuário (Jobs to be Done). Sem saber qual, não há como dizer o que é importante.
**Como aplicar:** escreva em uma frase "nesta tela, a pessoa quer ___". Tudo o que entra é medido contra essa frase.
**Confira:** alguém de fora, olhando 5 segundos, diz para que serve a tela.

## 2. Hierarquia de conteúdo
**O que é:** classificar cada informação por importância **para a tarefa**, não por quanto custou fazer. Vem da arquitetura de
informação (Rosenfeld e Morville) e da divulgação progressiva (progressive disclosure, Nielsen Norman Group).
**Como aplicar:** antes do código, preencha no contrato:

```
HIERARQUIA:
- N1: o que o olho vê primeiro (1 ou 2 itens)
- N2: o que apoia a decisão
- N3: o que se consulta de vez em quando
- Ação: a ação principal, uma só
- Fora: o que saiu ou ficou escondido, e onde mora agora
```

Exemplo, card de produto: N1 foto e preço · N2 nome e avaliação · N3 prazo de entrega · Ação: Comprar · Fora: descrição longa (página
do produto) e SKU (detalhes).
**Confira:** N1 tem no máximo dois itens e há uma ação principal só. Se tudo é N1, nada é.

## 3. Hierarquia visual
**O que é:** traduzir os níveis em sinais que o olho percebe antes de ler: tamanho, peso, contraste, cor, posição e espaço. A base
científica são os **atributos pré-atentivos** (Colin Ware, *Information Visualization: Perception for Design*; Anne Treisman). A prática
mais clara está em *Refactoring UI* (Wathan e Schoger).
**Como aplicar:**
- No máximo três níveis de tamanho e peso na mesma tela.
- **Rebaixe o secundário** (cinza, menor, mais leve) em vez de realçar o primário com mais cor e mais negrito.
- Rótulo cede ao valor: em "Total: R$ 120", o valor é N1 e o rótulo é N3.
- Um sinal forte por nível; somar tamanho, cor e negrito no mesmo item vira grito.
**Confira:** teste do olho semicerrado (ou desfoque a captura): só N1 e a ação principal continuam visíveis.

## 4. Agrupamento (Gestalt)
**O que é:** o olho junta o que está perto, o que é parecido e o que divide a mesma região; separa figura de fundo. Psicologia da Gestalt
(Wertheimer, Koffka), aplicada ao design por Donis Dondis (*Sintaxe da linguagem visual*).
**Como aplicar:** o espaço dentro do grupo é menor que o espaço entre grupos. Espaço separa melhor que linha ou borda; use caixa só
quando o espaço não basta. Itens iguais têm aparência igual; o diferente parece diferente.
**Confira:** sem bordas, os grupos continuam claros.

## 5. Leitura e esforço
**O que é:** ninguém lê a tela, todos varrem. Os estudos de rastreamento ocular do Nielsen Norman Group mostram varredura em **F** (texto
e listas) e em **Z** (telas com pouco texto). A **lei de Hick** diz que mais opções atrasam a decisão; a **lei de Miller**, que a memória
de curto prazo guarda poucos itens. Carga cognitiva é orçamento.
**Como aplicar:** N1 no início da varredura (topo, à esquerda em línguas que leem assim); começo de linha com a palavra que informa; listas
longas em blocos; menos opções visíveis, o resto no "Mais".
**Confira:** a primeira palavra de cada linha e de cada botão já diz do que se trata.

## 6. Sistema, não valor solto
**O que é:** escalas fixas dão ritmo e fazem tudo parecer da mesma família. Grade e alinhamento (Josef Müller-Brockmann, *Grid Systems*).
**Como aplicar:**
- Espaço em escala de 4 ou 8 (4, 8, 12, 16, 24, 32, 48, 64). Valor fora da escala é erro.
- Tipografia em escala modular, poucas medidas; corpo confortável (16px na web) e linha de 45 a 75 caracteres.
- Alinhe tudo a poucas linhas verticais; olho percebe desalinhamento de 2px.
- Cor: comece em cinza, com hierarquia já funcionando; depois **um acento só**, usado onde significa ação ou estado. Cores de estado
  (sucesso, aviso, erro) são semânticas, não decoração.
**Confira:** a tela em escala de cinza ainda tem hierarquia; o acento aparece só onde há ação ou estado.

## 7. Componentes: como se arquiteta
**O que é:** a tela é montada de peças, e peça bem feita é a que se reutiliza sem copiar e colar. *Atomic Design* (Brad Frost): átomo
(botão, campo), molécula (busca = campo + botão), organismo (cabeçalho), modelo e página.
**Como aplicar:**
- **Tokens em camadas:** primitivo (`cinza-600`, `espaco-4`) → semântico (`texto-secundario`, `espaco-grupo`) → do componente
  (`botao-fundo`). O componente usa só os semânticos; trocar a marca mexe só nos primitivos.
- **Uma responsabilidade por peça** e uma API clara: variantes (`primaria`, `secundaria`, `perigo`), tamanhos e estados. Comportamento
  igual é um componente com variante, nunca dois parecidos.
- **Composição antes de opção:** prefira encaixar filhos a somar vinte propriedades.
- Reutilize antes de criar (`kitweb.py buscar`): a peça da casa vence o widget nativo.
**Confira:** nenhum valor cru (cor, espaço) dentro do componente; duas telas usam a mesma peça do mesmo jeito.

## 8. Todos os estados
**O que é:** a tela bonita é só um dos cinco estados. *UI Stack* (Scott Hurff): ideal, vazio, carregando, parcial e erro.
**Como aplicar:** desenhe cada um. Vazio ensina o primeiro passo; carregando usa esqueleto ou spinner, nunca o texto "Carregando";
erro diz o que houve e como sair; parcial (um item, texto enorme, número grande) não quebra o layout.
**Confira:** a revisão passa pelos cinco, não só pelo ideal com dado semeado.

## 9. Interação
**O que é:** o usuário precisa ver o que dá para fazer e saber que fez. *O design do dia a dia* (Don Norman): affordance, sinalizadores
e feedback. **Lei de Fitts:** alvo maior e mais perto é mais rápido. **Lei de Jakob:** as pessoas esperam que a sua tela funcione como as
outras que já usam.
**Como aplicar:** ação principal grande e no caminho do polegar ou do olhar; alvo de toque com 44px ou mais; toda ação responde em até
100 ms (estado de pressionado, carregando, sucesso); convenção antes de invenção (lixeira apaga, X fecha, logo volta ao início).
**Confira:** clique em tudo e veja resposta para cada clique.

## 10. Densidade conforme o uso
**O que é:** a frequência de uso decide o espaço. Ferramenta usada todo dia é densa, porque o usuário já sabe onde tudo fica; site que
convence é arejado, com uma ideia por dobra.
**Como aplicar:** sistema de gestão: tabela e lista compactas, cartão pequeno. Site: seções com respiro e uma cena marcante. No PC, a
tela é **repensada** (menu lateral, colunas, painel ao lado), nunca a do celular esticada.
**Confira:** a 1280px há uso real do espaço, e não uma coluna de celular no meio.

## 11. Acessibilidade e movimento como base
**O que é:** não é etapa final, é piso. WCAG 2.2: contraste 4,5:1 no texto (3:1 em texto grande e ícones), foco visível, tudo pelo
teclado, cor nunca sozinha para dar sentido. Movimento tem função (mostrar de onde veio, o que mudou) e respeita `prefers-reduced-motion`.
**Confira:** navegue só pelo teclado; ligue o movimento reduzido; meça o contraste do N3, que é o primeiro a falhar.

## 12. Conferir
**O que é:** hierarquia se prova olhando, não argumentando.
- **Olho semicerrado:** desfoque a captura; só N1 e a ação principal ficam.
- **Cinco segundos:** mostre e esconda; a pessoa diz para que serve e o que faria.
- **Tarefa pela tela:** faça a tarefa principal do começo ao fim, sem dado semeado.
- **Heurísticas de Nielsen:** as 10, pela skill `ux-heuristics`.
**No veredito** (`.impeccable/review/veredito.md`), o revisor escreve a linha `HIERARQUIA:` com o resultado do olho semicerrado: o que
apareceu e se bate com o N1 do contrato.

## "Melhore o visual" de uma tela que já existe

1. Escreva a tarefa da tela (1) e o bloco `HIERARQUIA:` no contrato dela (2). Sem contrato, crie `.impeccable/surfaces/NOME.md` citando
   o arquivo da tela, só com esse bloco.
2. Capture como está, celular e PC, e faça o olho semicerrado: o que aparece hoje e o que deveria aparecer.
3. Corrija nesta ordem: o que sai ou se esconde (2), níveis (3), grupos (4), leitura (5), escalas e cor (6), peças (7), estados (8),
   interação (9), densidade e PC (10), acessibilidade (11).
4. Conte ao usuário cada mudança com o princípio que a justifica, em uma linha.
5. Capture de novo e peça o veredito com a linha `HIERARQUIA:` (12).

## Para ler mais

*Refactoring UI* (Wathan e Schoger) · *O design do dia a dia* (Don Norman) · *Não me faça pensar* (Steve Krug) · *Atomic Design* (Brad
Frost) · *Sintaxe da linguagem visual* (Donis Dondis) · *Grid Systems* (Müller-Brockmann) · *Information Visualization* (Colin Ware) ·
artigos do Nielsen Norman Group (nngroup.com) sobre padrão em F, divulgação progressiva e as 10 heurísticas · WCAG 2.2 (w3.org).
