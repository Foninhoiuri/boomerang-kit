# Kit Web 2: base forte para tudo

Rascunho para discussão com o Igor, 16/12/2026. Ainda não é o método: nada aqui foi implementado.

## O problema, em uma frase

O Kit Web de hoje é roteiro e catálogo, e nenhum app bom nasceu dele. Fyretech, Gym, Ponto e 9Key ficaram fortes porque
partiram de **código que já rodava** (a casca e o visual do app anterior, o servidor do kit-base), de **marca e referência
dadas pelo Igor** e de **regras dele guardadas na memória do Claude da empresa**. O Financeiro, feito do zero com o Kit Web
atual, recebeu só o catálogo e saiu feio. Regra em texto, lembrada na hora errada, não funciona.

Fonte: conversa com o Claude do notebook da empresa (16/12/2026) e leitura de Fyretech, 9fourgym-sistema, 9fourgym-ponto,
pedido-almoco, 9key e kit-base.

## O conceito

O Kit Web passa a entregar **uma base que roda no primeiro dia** e **um trilho com estado** que sabe em que etapa o
projeto está. O catálogo vira consulta.

```
"use o Kit Web"  →  kitweb estado  →  etapa atual + o que falta  →  só a instrução e a skill DESSA etapa
```

### 1. Tipos de projeto

| Tipo | Molde (app que deu certo) | O que a base já traz |
| --- | --- | --- |
| Sistema de gestão | Fyretech, 9fourgym-sistema | casca (barra lateral, topo, conta), login, permissões, tema claro e escuro, idiomas, `ui/` completo |
| App leve | 9fourgym-ponto, pedido-almoco | uma tela principal, login simples, PWA, painel de gestão pequeno |
| Instalável | 9Key (desktop), Rumo (celular) | o app web de cima mais o empacotador (Tauri ou Capacitor) e a atualização |
| Site | site da Fyretech | navegação, seções com movimento, idiomas, área logada opcional no mesmo endereço |

### 2. Montar a base: template com módulos

Um comando gera o projeto já integrado, como o kit-base faz no servidor:

```
kitweb novo PASTA --tipo sistema --marca marca.json --modulos acesso,usuarios,perfis,auditoria,unidades,chat
```

- **Servidor:** módulos opcionais do kit-base (acesso, usuários, perfis, auditoria, config, unidades, segredos, chat).
  Módulo desligado não cria tabela nem rota.
- **Tela:** três camadas que o projeto passa a ter como suas:
  - `estilo/`: tokens tirados do `marca.json`;
  - `casca/`: moldura do tipo escolhido;
  - `ui/`: as peças que os apps bons repetem. São campo de dinheiro (caixa registradora), data com calendário, hora,
    lista com busca e "Adicionar", gaveta, janela, abas, filtros, avisos, número compacto, estados de vazio, erro e
    carregamento.
- **Publicação:** Dockerfile, compose da VPS, Caddy, `deploy-vps.sh`, backup e `.env.example`, iguais nos quatro apps.
- **Marca como parâmetro:** `marca.json` (logo, fontes, cores com função, canto, densidade). Trocar a marca não mexe no app.

Stack fixa: React + Vite + TS, CSS à mão, React Aria, motion, ícones Untitled UI. Sem Tailwind (ou decidido uma vez só).

### 3. O trilho, com estado

Cada etapa deixa um arquivo, e o `estado` lê os arquivos para dizer onde o projeto está. Entrando no meio de um
projeto, ele mostra o que falta **antes** e propõe consertar.

| Etapa | Sai | Skill ou ajuda nessa hora |
| --- | --- | --- |
| 0 Enquadrar | `kitweb.json`: tipo, dono (9Four, Nexis, pessoal), módulos | nenhuma; pergunta só o que mudar o molde |
| 1 Produto | `PRODUCT.md` curto: quem usa, tarefa, o que nunca pode acontecer | impeccable (init) |
| 2 Base | o app rodando com login, no molde do tipo | `kitweb novo` ou `kitweb adotar` |
| 3 Marca e referência | `marca.json` e `docs/direcao-visual.md` com "o que veio de cada referência" | estudo ao vivo no navegador; site: plano por seção |
| 4 Primeiras telas | login, início e uma lista, **aprovadas pelo Igor** | diretor de arte (impeccable) |
| 5 Construir | uma tela ou fatia por vez, com receita por tipo de tela | Ponytail; receitas com a tela real de um app como modelo |
| 6 Conferir | verificação das regras, capturas em 4 larguras, veredito | ux-heuristics e revisor sem a conversa |
| 7 Publicar e devolver | deploy; peça aprovada volta para a base | — |

**Projeto existente (`kitweb adotar`):** mede se há `estilo/`, `casca/` e `ui/`, se as regras passam e se há
direção visual. Quando falta a base, o primeiro passo é extraí-la das telas que já existem, antes de qualquer tela nova.

### 4. As regras do Igor viram verificação

Saem da memória e viram checagem que falha (o gancho já faz isso com o campo nativo):
- campo nativo de data, hora, número ou cor;
- texto "carregando";
- lista de escolha sem busca;
- número que corta com "…";
- tela de editar diferente da de adicionar;
- cartão enorme em sistema;
- cor de acento fora da ação principal.

O que é gosto e muda de projeto para projeto fica no `kitweb.json` do projeto. Exemplo: "replicar a referência de perto"
na Fyretech e "autoral" na Fly Energy.

### 5. Na hora certa, não tudo de uma vez

O gancho só age em projeto com `kitweb.json` e manda **só a instrução da etapa atual** e a skill dela. Nunca o método
inteiro, e nunca barra leitura. É isso que faz o diretor de arte e as regras de UX entrarem quando servem.

### 6. A base cresce

Peça nova aprovada num projeto sobe para a base por PR, como o kit-base faz. Os próximos projetos já nascem com ela.

### 7. O catálogo

O acervo e as referências viram consulta na etapa 5, quando a `ui/` não tem a peça. O que entra é reescrito com os tokens
do projeto, nunca colado no estilo da biblioteca.

## Decisões do Igor (16/12/2026)

- **Base própria e neutra.** Não usa código da 9Four (kit-base, Fyretech, Gym, Ponto) nem o Nexis-Core, que é catálogo
  e não roda. O que se aprendeu com eles entra como padrão, escrito de novo.
- **Módulos instaláveis que voltam melhorados.** Um módulo é instalado no projeto. Se for melhorado no meio do
  projeto, o Kit Web percebe, deixa a melhoria neutra (sem marca, sem regra de negócio) e a traz de volta. O próximo
  projeto já nasce com ela.
- **Ordem:** primeiro organizar o Kit Web de hoje (regras e catálogo), depois os módulos.

## Como o módulo vai e volta

O módulo é **copiado para dentro do projeto**, não instalado como pacote: assim dá para melhorar ali mesmo, no meio do
trabalho, como o Igor quer. Cada cópia leva carimbo de versão e de impressão digital no `kitweb.json`.

| Comando | O que faz |
| --- | --- |
| `kitweb modulos` | lista os módulos (servidor, tela e publicação), com versão e o que cada um faz |
| `kitweb instalar-modulo NOME` | copia para o projeto e grava `NOME@versão` e a impressão digital |
| `kitweb estado` | além da etapa, mostra os módulos **melhorados aqui** (a impressão mudou) e os **desatualizados** (há versão nova no kit) |
| `kitweb devolver NOME` | compara com a versão do kit, separa o que é neutro do que é do projeto e propõe a versão nova do módulo, com teste |
| `kitweb atualizar NOME` | traz a versão nova para o projeto sem apagar o que o projeto mudou (mostra o conflito, se houver) |

O "perceber sozinho" é o `estado` rodando no começo da sessão: módulo melhorado vira aviso com a proposta de devolver.
A devolução só entra no kit com teste passando e o sim do Igor.

**Cuidados do ciclo (pedido do Igor, 16/12/2026):**
- **Versão e registro:** cada módulo tem versão e um `CHANGELOG.md`. Melhoria num app não pode quebrar outro: mudança que
  quebra quem usa sobe a versão maior e diz o que fazer.
- **Filtro antes de promover:** só volta ao kit o que passa no teste do módulo, é neutro (sem marca, nome de cliente nem
  regra de negócio) e tem o sim do Igor.
- **Decisões do projeto:** `kitweb.json` guarda o gosto e o que o Igor já recusou ali, para a IA não propor de novo.
- **Pós-lançamento:** o trilho não acaba no deploy. A última etapa confere monitoramento, backup e manutenção.
- **Aposentar:** módulo velho ganha `aposentado` no `modulo.json`, com o motivo e o substituto. O `estado` avisa quem
  ainda usa.

## Vitrine de módulos

Separada do Kit Web de componentes, em `modulos/`. Cada módulo neutro roda ali de verdade, com servidor e tela. Dá para
clicar, ver a tela funcionando e ver o que ela tem, quais botões, quais endpoints (método, caminho, o que recebe e devolve),
quais arquivos vão para o projeto e o comando para instalar. É a biblioteca própria do Igor, que ele vai atualizando.

**De onde vêm os primeiros módulos:** dos apps pessoais do Igor (Rumo, Passagem, Desejos, Nexis-Financeiro, Forja), das
15 peças da casa e dos padrões que funcionaram na empresa, recriados de forma neutra.

## Plano

1. **Organizar o que existe:** regras do Igor viram verificação e o catálogo fica de consulta. O gancho passa a agir só em
   projeto com `kitweb.json` e só com a etapa atual.
2. **Mecanismo de módulos:** `kitweb.json`, `modulos`, `instalar-modulo`, `estado` com melhorados e desatualizados,
   `devolver` e `atualizar`.
3. **Primeiros módulos:** acesso (login e sessão), `ui/` base e publicação (Docker, Caddy, deploy).
4. **Primeiro molde:** app leve, montado com esses módulos, provado num projeto novo.

Stack única: React + Vite + TS, CSS à mão, sem Tailwind (confirmar).
