"""Direção do Boomerang Kit: mede em que etapa o projeto está (pelos arquivos dele), conduz a IA e barra tela fora de hora.

Como gancho do Claude Code lê o evento pela entrada padrão. O método está em DIRECAO.md; aqui só se mede e se cobra.
  python direcao.py teste
Erro aqui nunca trava a sessão. Funciona copiado para dentro do projeto (.claude/kitweb), sem depender da pasta do Kit.
"""
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TELA = r"\.(?:tsx|jsx|vue|svelte|astro|html)"
UI = r"\.(?:tsx|jsx|vue|svelte|astro|html|css|scss)"
# liga só quando pedem o kit pelo nome ou dentro de projeto que tem o kit: palavra solta como "app" ou "design" não liga
PEDIDO_KIT = re.compile(r"\b(kit ?web|web ?kit|boomerang ?kit|bumerangue)\b")
# pedido sobre o visual de uma tela: liga os princípios e, no fim, cobra a hierarquia de cada tela mexida
PEDIDO_VISUAL = re.compile(r"\b(visual|layout|hierarquia|aparencia|estetica|feio|feia|bonit[oa]|design|look|polir|ux|ui)\b")
BLOCOS = ("THESIS", "OWN-WORLD", "STORY", "FIRST VIEWPORT", "DESKTOP", "FORM")
CAMPOS = {"date": "CampoData", "datetime-local": "CampoData + CampoHora", "month": "CampoData", "week": "CampoData", "time": "CampoHora",
          "number": "Contador, CampoMoeda ou Barra", "range": "Barra", "color": "SeletorCor"}
# peças prontas e ferramentas não são tela: não pedem contrato
LIVRE = {"ui", "kit", "galeria", "extraidos", ".impeccable", ".claude", "node_modules", "dist", "build", "tests", "__tests__", "marca"}
PONYTAIL = """Ponytail (etapa 5): leia o código que a mudança toca antes de escrever. Pare no primeiro que resolve por inteiro: 1 precisa existir?
2 já há no projeto? (a peça da casa vence o widget nativo) 3 biblioteca padrão ou plataforma 4 dependência já instalada 5 uma linha clara
6 o mínimo que funciona. Nada de abstração, opção ou "para depois". Corrija a causa no código compartilhado. Nunca corte validação,
erro que perde dado, segurança, acessibilidade nem o que foi pedido. Regras completas: skill ponytail."""
PRINCIPIOS = """Visual pelos princípios (%s), nesta ordem: 1 a tarefa da tela; 2 `HIERARQUIA:` no contrato (N1, N2, N3, uma Ação, o que fica Fora)
antes do estilo; 3 no máximo 3 níveis de tamanho e peso, rebaixe o secundário em vez de realçar o primário; 4 agrupe por proximidade, espaço
separa mais que borda; 5 varredura em F/Z, menos opções à vista; 6 escalas (espaço 4/8, tipo), cinza primeiro e um acento só; 7 componentes
com tokens semânticos e variantes; 8 os cinco estados; 9 alvo de 44px, resposta a todo clique; 10 densidade pelo uso, PC repensado;
11 contraste, foco e movimento reduzido. Explique cada mudança ao usuário pelo nome do princípio. Conferir: olho semicerrado nas capturas."""


def sem_acento(t):
    return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()


def ler(p):
    try:
        return Path(p).read_text(encoding="utf-8-sig")
    except (OSError, ValueError):
        return ""


def dados(nome):
    for p in (AQUI / nome, AQUI / "componentes" / nome):
        if p.is_file():
            return json.loads(ler(p))
    return {}


# ── medir o projeto ────────────────────────────────────
def bloco(texto, nome):
    """Texto de um bloco `NOME: ...` até o próximo bloco em maiúsculas (aceita **NOME:** e NOME em título)."""
    m = re.search(r"(?ms)^[#*\s>-]*%s\b[*\s]*[:—-]?\s*(.*?)(?=^[#*\s>-]*[A-Z][A-Z -]{3,}\b[*\s]*[:—-]|^## |\Z)" % re.escape(nome), texto)
    return m.group(1).strip(" *\n") if m else ""


def pecas_erradas(texto, pasta):
    """Peças declaradas que não existem de verdade (ou `novo` sem motivo)."""
    ids = {"kit": set(dados("docs.json")), "lib": {i["id"] for i in dados("catalogo.json").get("itens", [])},
           "acervo": {i["id"] for i in dados("acervo.json").get("itens", [])}}
    linhas = [x.strip(" `*-\t") for x in re.split(r"[\n;|]|,(?=\s*(?:kit|acervo|lib|arquivo|novo):)", texto)]
    linhas, erradas = [x for x in linhas if x], []
    for x in linhas:
        tipo, _, resto = x.partition(":")
        alvo = (re.split(r"[\s=(]", resto.strip()) or [""])[0].strip("`")
        if tipo in ids and alvo in ids[tipo] or tipo == "arquivo" and alvo and (pasta / alvo).exists():
            continue
        if tipo == "novo" and len(resto.partition("=")[2].strip()) >= 20:
            continue
        erradas.append(x[:80])
    return erradas if linhas else ["(nenhuma peça declarada)"]


def hierarquia_falta(contrato):
    """O que falta no bloco `HIERARQUIA:` do contrato (princípio 2): N1, N2 e a Ação principal, cada um com conteúdo."""
    h = sem_acento(bloco(contrato, "HIERARQUIA"))
    return [n for n, r in (("N1", r"\bn1\b"), ("N2", r"\bn2\b"), ("Ação", r"\bacao\b")) if not re.search(r + r"[ \t]*[:=-]?[ \t]*\w[^\n]{2,}", h)]


def componente_marca(pasta):
    m = re.search(r"Componente:\s*\**\s*`?([^\s`*]+)", ler(pasta / "marca/IDENTIDADE.md"))
    return m.group(1) if m else ""


def contrato_de(pasta, arquivo):
    """Contrato que cita o arquivo da tela, pelo caminho ou pelo nome."""
    nome = Path(arquivo).name
    return next((t for t in map(ler, sorted((pasta / ".impeccable/surfaces").glob("*.md"))) if re.search(r"(?<![\w-])" + re.escape(nome), t)), "")


def medir(pasta, arquivo=None):
    """[(etapa, o que falta)] do projeto; com `arquivo`, mede o contrato daquela tela."""
    pasta = Path(pasta)
    produto, ident = ler(pasta / "PRODUCT.md"), ler(pasta / "marca/IDENTIDADE.md")
    f2 = []
    if len(ident) < 400:
        f2.append("marca/IDENTIDADE.md com o significado do símbolo")
    else:
        if len(set(re.findall(r"#[0-9a-fA-F]{6}\b", ident))) < 3:
            f2.append("paleta com 3 cores ou mais")
        tabela = re.search(r"(?ms)^## S[íi]mbolo na interface\s*(.*?)(?=^## |\Z)", ident)
        if not tabela or len(re.findall(r"(?m)^\|", tabela.group(1))) < 4:
            f2.append("tabela `## Símbolo na interface` (estado, o que faz, que dado mostra)")
        if not componente_marca(pasta):
            f2.append("`Componente: caminho` do símbolo")
    if not any((pasta / "marca").rglob("*.svg")):
        f2.append("o símbolo em marca/*.svg")
    contratos = [contrato_de(pasta, arquivo)] if arquivo else [ler(p) for p in (pasta / ".impeccable/surfaces").glob("*.md")]
    c = next((x for x in contratos if x), "")
    f3 = [] if len(bloco(c, "ESCOLHA")) >= 8 else ["estrutura escolhida (`ESCOLHA:` no contrato)"]
    if not c:
        f4 = ["contrato em .impeccable/surfaces/ que cite %s" % (Path(arquivo).name if arquivo else "a tela")]
    else:
        f4 = ["bloco " + b for b in BLOCOS if len(bloco(c, b)) < 30]
        if len(bloco(c, "MARCA")) < 20:
            f4.append("`MARCA:` que dado o símbolo mostra nesta tela (ou por que não aparece)")
        if hierarquia_falta(c):
            f4.append("`HIERARQUIA:` decidida antes do estilo (PRINCIPIOS.md, princípio 2): N1, N2, N3, Ação e Fora; falta %s" % ", ".join(hierarquia_falta(c)))
        pecas = bloco(c, "PECAS") or bloco(c, "PEÇAS")
        f4 += ["peça inexistente: " + e for e in pecas_erradas(pecas, pasta)]
        # a casa tem 15 peças, o acervo centenas: só a casa não vale. Ou há peça do acervo/lib, ou o motivo de nada servir
        if not re.search(r"(?m)^[\s`*-]*(acervo|lib):", pecas) and len(bloco(c, "SEM-ACERVO")) < 40:
            f4.append("`PECAS:` só tem peças da casa: procure com `buscar` e cite ao menos uma `acervo:` ou `lib:`, ou escreva `SEM-ACERVO:` (40+ letras) com os termos buscados e por que nada serviu")
    return [("1 Produto", [] if len(produto) >= 400 else ["PRODUCT.md (quem usa, quando, tarefa, sucesso)"]), ("2 Marca", f2), ("3 Estrutura", f3), ("4 Contrato", f4)]


def plano_pendente(pasta):
    """Contrato com `PLANO:` que o dono ainda não aprovou: nenhuma tela nem CSS muda até o sim dele."""
    planos = (bloco(ler(p), "PLANO") for p in sorted((Path(pasta) / ".impeccable/surfaces").glob("*.md")))
    return next((p for p in planos if p and not re.search(r"(?i)\baprovado por \w+ em \d{2}/\d{2}/\d{4}", p)), "")


def campos_crus(texto):
    """Campos do navegador que a casa já tem prontos."""
    achados = {t.lower() for t in re.findall(r"""\btype=\{?["'](date|datetime-local|month|week|time|number|range|color)["']""", texto or "", re.I)}
    return ["`type=\"%s\"`: use %s" % (t, CAMPOS[t]) for t in sorted(achados)]


# regras do Igor que valem em todo projeto; o que é gosto de um projeto só fica no kitweb.json dele
REGRAS = (
    (r"<select\b", "`<select>` nativo: lista de escolha tem busca e \"Adicionar\" (BuscaAdicionar); poucas opções fixas: Segmentado"),
    (r"""(?:>|["'`])\s*(?:Carregando|Loading)\s*(?:\.\.\.|…)?\s*(?:<|["'`])""", "texto \"Carregando\": use o Spinner ou um esqueleto no lugar do conteúdo"),
)


def regras(texto):
    """O que o texto a gravar fere das regras da casa (campo cru do navegador incluso)."""
    return campos_crus(texto) + [msg for r, msg in REGRAS if re.search(r, texto or "", re.I)]


def do_kit(raiz):
    """Projeto que adotou o Kit: tem kitweb.json ou o kit instalado em .claude/kitweb."""
    return bool(raiz) and ((Path(raiz) / "kitweb.json").is_file() or (Path(raiz) / ".claude/kitweb").is_dir())


ETAPAS = {
    "1 Produto": "Escreva PRODUCT.md: quem usa, em que momento, a tarefa, o que é sucesso e o que nunca pode acontecer. Leia o código e as notas antes; "
                 "o que faltar, pergunte um item por vez, com a sua sugestão. Skill: impeccable (init).",
    "2 Marca": "marca/IDENTIDADE.md e marca/*.svg: o significado do símbolo (traga 3 opções e pergunte), a geometria em código, a paleta com nome e função, "
               "a tabela `## Símbolo na interface` e `Componente: caminho`.",
    "3 Estrutura": "Tire 5 a 7 estruturas da tarefa, não do tema; mostre 3 bem diferentes (tese, primeira dobra, risco) e pergunte qual. Grave `ESCOLHA:` no contrato.",
    "4 Contrato": "Um .impeccable/surfaces/NOME.md por tela, citando o arquivo dela: THESIS, OWN-WORLD, STORY, FIRST VIEWPORT, DESKTOP, FORM, ESCOLHA, MARCA, "
                  "HIERARQUIA (N1, N2, N3, Ação, Fora: o que importa, decidido antes do estilo) e PECAS (procuradas com `buscar`).",
    "5 Construir": "Construa a tela do contrato, uma por vez. Leia impeccable/reference/craft-floor.md antes. Peça da casa no lugar de campo do navegador. "
                   "Depois: etapa 6, capturas mobile (até 600px) e desktop (1000px+) em .impeccable/review/ e o veredito de um revisor sem a conversa "
                   "(impeccable-finish-reviewer, ux-heuristics), com a linha `HIERARQUIA:` do olho semicerrado. Por último, DESIGN.md (impeccable-documenter).",
}


# ── módulos: copiados para o projeto, com versão e impressão digital no kitweb.json ──
def ler_json(p):
    try:
        return json.loads(ler(p) or "{}")
    except ValueError:
        return {}


def pasta_modulos(pasta=None):
    """Onde estão os módulos: no próprio Kit ou, dentro de um projeto, no Kit que o kitweb.json aponta."""
    if (AQUI / "modulos").is_dir():
        return AQUI / "modulos"
    kit = ler_json(Path(pasta or ".") / "kitweb.json").get("kit")
    return Path(kit) / "modulos" if kit and (Path(kit) / "modulos").is_dir() else None


def modulos_do_kit(pasta=None):
    m = pasta_modulos(pasta)
    return {p.parent.name: ler_json(p) for p in sorted(m.glob("*/modulo.json"))} if m else {}


def impressao(pasta, rels):
    """Impressão digital dos arquivos do módulo no projeto (quebra de linha não conta)."""
    h = hashlib.sha256()
    for r in sorted(rels):
        f = Path(pasta) / r
        h.update(r.encode() + b"\0" + (f.read_bytes().replace(b"\r\n", b"\n") if f.is_file() else b"\0ausente") + b"\0")
    return h.hexdigest()[:16]


def versao(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "0"))[:3]


def situacao_modulos(pasta):
    """[(nome, versão no projeto, versão no kit, melhorado aqui, aposentado)] dos módulos do projeto."""
    kit, saida = modulos_do_kit(pasta), []
    for nome, reg in ler_json(Path(pasta) / "kitweb.json").get("modulos", {}).items():
        m = kit.get(nome, {})
        saida.append((nome, reg.get("versao", "?"), m.get("versao", "?"), impressao(pasta, reg.get("arquivos", [])) != reg.get("impressao"),
                      m.get("aposentado", "")))
    return saida


def avisos_modulos(pasta):
    avisos = []
    for nome, aqui, nokit, mudou, apos in situacao_modulos(pasta):
        if mudou:
            avisos.append("módulo %s foi melhorado neste projeto: proponha `kitweb.py devolver %s` (neutro, com teste e o sim do usuário)" % (nome, nome))
        if nokit != "?" and versao(nokit) > versao(aqui):
            avisos.append("módulo %s tem versão nova no kit (%s, aqui %s): `kitweb.py atualizar %s`" % (nome, nokit, aqui, nome))
        if apos:
            avisos.append("módulo %s foi aposentado: %s" % (nome, apos))
    return avisos


def etapa_atual(pasta):
    """(etapa, o que falta) onde o projeto está: a primeira com falta; com 1 a 4 feitas, construir e conferir."""
    return next(((n, f) for n, f in medir(pasta) if f), ("5 Construir", []))


# ── estado da sessão: só o que os arquivos não contam (o que foi editado) ──
def arquivo_estado(sessao):
    return Path(tempfile.gettempdir()) / "kitweb-estado" / (re.sub(r"[^\w-]", "", sessao or "x") + ".json")


def estado(sessao):
    try:
        return json.loads(ler(arquivo_estado(sessao)) or "{}")
    except ValueError:
        return {}


def gravar(sessao, e):
    p = arquivo_estado(sessao)
    p.parent.mkdir(exist_ok=True)
    tmp = p.with_suffix(".%d.tmp" % os.getpid())  # ganchos paralelos: nunca um JSON pela metade
    tmp.write_text(json.dumps(e), encoding="utf-8")
    os.replace(tmp, p)


# ── o que vai para o contexto ──────────────────────────
def contexto(pasta, visual=False):
    """Só a etapa em que o projeto está, com a instrução e a skill dela; fora de projeto do kit, como começar."""
    k = '`python "%s"`' % (AQUI / "kitweb.py").as_posix()
    principios = PRINCIPIOS % (AQUI / "PRINCIPIOS.md").as_posix()
    if not do_kit(pasta):
        plugin = " --plugin" if "plugins" in AQUI.parts else ""  # com o plugin, o gancho vem dele: não ligar outro no projeto
        return ("# BOOMERANG KIT\nNenhum projeto com o kit aqui. Projeto novo ou existente: %s instalar PASTA%s (site: --site), depois %s estado PASTA "
                "diz a etapa e o que falta. Módulos prontos: %s modulos." % (k, plugin, k, k)) + ("\n" + principios if visual else "")
    n, falta = etapa_atual(pasta)
    t = ["# BOOMERANG KIT, projeto %s: etapa %s" % (Path(pasta).name, n), ETAPAS[n]]
    if falta:
        t.append("Falta: " + "; ".join(falta) + ".")
    t += ["Avise o usuário: " + a for a in avisos_modulos(pasta)]
    t.append("Conte o caminho ao usuário em uma linha ao fechar a etapa. Método completo: %s. Peças: %s componentes; consulta: %s buscar TERMOS."
             % ((AQUI / "DIRECAO.md").as_posix(), k, k))
    if visual or n in ("4 Contrato", "5 Construir"):
        t.append(principios)
    return "\n".join(t) + ("\n" + PONYTAIL if n == "5 Construir" else "")


# ── eventos ────────────────────────────────────────────
def raiz_web(caminho):
    p = Path(caminho).resolve()
    if Path(tempfile.gettempdir()).resolve() in p.parents:
        return None
    achadas = [d for d in p.parents if any((d / m).exists() for m in ("package.json", ".git", "PRODUCT.md", "kitweb.json"))]
    # front em web/ ou frontend/: a raiz é a do projeto, onde moram PRODUCT.md e marca/
    if len(achadas) > 1 and achadas[0].name in ("web", "frontend", "client", "site", "app"):
        return achadas[1]
    if achadas and achadas[0].name in ("web", "frontend", "client", "site") and achadas[0].parent.name != "Repositórios":
        return achadas[0].parent
    return achadas[0] if achadas else None


def livre(arquivo, raiz):
    rel = Path(os.path.relpath(Path(arquivo).resolve(), raiz)).parts
    return bool(LIVRE & set(rel[:-1])) or bool(re.search(r"\.(test|spec|stories)\.", rel[-1]))


def escrita(ev):
    """(arquivo, é tela nova, texto) que a ferramenta vai gravar, ou None."""
    ent, cwd, ferr = ev.get("tool_input") or {}, Path(ev.get("cwd") or "."), ev.get("tool_name")
    if ferr in ("Write", "Edit", "MultiEdit"):
        f = ent.get("file_path", "")
        texto = ent.get("content") or ent.get("new_string") or "\n".join(e.get("new_string", "") for e in ent.get("edits", []))
        return (cwd / f, ferr == "Write", texto) if re.search(UI + "$", f, re.I) else None
    cmd = ent.get("command", "")
    # shortcut: o nome da tela tem que ser o alvo da gravação; caminho em variável ou script externo passa, a etapa 6 ainda cobra captura
    for r, nova in ((r">{1,2}\s*[\"']?([^\s\"'|;&<>]+%s)\b", True), (r"\b(?:sed|perl)\s+-\w*i[^\n;|&]*?([^\s\"']+%s)\b", False),
                    (r"\b(?:Set-Content|Out-File|tee)\b[^\n;|]*?([^\s\"']+%s)\b", True), (r"\bopen\(\s*[rfbu]?[\"']([^\"'\n]+%s)[\"']\s*,\s*(?:mode=)?[\"'][wax]", True),
                    (r"\b(?:writeFile|writeFileSync)\(\s*[\"'`]([^\"'`\n]+%s)[\"'`]", True), (r"[\"']([^\"'\n]+%s)[\"']\s*\)+\.write_(?:text|bytes)", True)):
        m = re.search(r % UI, cmd, re.I)
        if m:
            f = cwd / re.sub(r"^/([a-zA-Z])/", r"\1:/", m.group(1))
            return (f, nova and not f.exists(), cmd)
    return None


def negar(motivo):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Boomerang Kit: " + motivo}}


def explicou(transcricao):
    """A IA já disse algo ao usuário depois da última mensagem dele? Sem transcrição legível, presume que sim."""
    disse, leu = False, False
    for linha in (ler(transcricao) or "").splitlines() if transcricao else []:
        try:
            d = json.loads(linha)
        except ValueError:
            continue
        c = (d.get("message") or {}).get("content")
        partes = c if isinstance(c, list) else [{"type": "text", "text": c or ""}]
        if d.get("type") == "user" and not d.get("isMeta") and not any(x.get("type") == "tool_result" for x in partes):
            disse, leu = False, True
        elif d.get("type") == "assistant" and any(x.get("type") == "text" and len(x.get("text", "")) >= 80 for x in partes):
            disse = True
    return disse or not leu


def antes(ev):
    e = escrita(ev)
    raiz = e and raiz_web(e[0])
    if not do_kit(raiz) or livre(e[0], raiz):
        return None
    arq, nova, texto = e
    plano = plano_pendente(raiz)
    if plano:
        return negar("o plano desta página ainda não foi aprovado pelo usuário: %s\nMostre o plano e espere o sim. Só então escreva no contrato "
                     "`PLANO: caminho, aprovado por NOME em DD/MM/AAAA`." % plano[:200])
    feridas = regras(texto)
    if feridas:
        return negar("regra da casa.\n- " + "\n- ".join(feridas) + "\nVeja `kitweb.py componentes --ver ID` (aceitam `name`, servem em formulário).")
    # o próprio componente do símbolo pertence à etapa 2, antes de qualquer contrato
    if not nova or not re.search(TELA + "$", arq.name, re.I) or Path(componente_marca(raiz) or "-").name == arq.name:
        return None
    falta = [(n, f) for n, f in medir(raiz, arq) if f]
    if not falta:
        return None
    return negar("%s é tela nova e o projeto ainda não chegou na etapa 5.\n%s\n\nFeche uma etapa por vez, na ordem (método em %s). Cada uma é um arquivo no projeto %s."
                 % (arq.name, "\n".join("- %s: %s" % (n, "; ".join(f)) for n, f in falta), (AQUI / "DIRECAO.md").as_posix(), raiz.name))


def largura(f):
    """Largura em pixels de um PNG, lida do cabeçalho; 0 se não for PNG legível."""
    try:
        b = Path(f).read_bytes()[:24]
        return int.from_bytes(b[16:20], "big") if b[:8] == b"\x89PNG\r\n\x1a\n" else 0
    except OSError:
        return 0


def fim(e):
    """O que falta conferir do que foi editado nesta sessão."""
    falta = []
    for raiz, p in e.get("editou", {}).items():
        raiz, rev = Path(raiz), Path(raiz) / ".impeccable/review"
        fotos = [f for f in rev.rglob("*") if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and f.stat().st_mtime >= p["quando"] - 2 and f.stat().st_size > 3000] if rev.is_dir() else []
        for nome in ("mobile", "desktop"):
            # a largura vem do cabeçalho do PNG (0 = formato que não dá para medir, vale pelo nome)
            certas = [f for f in fotos if nome in f.name.lower() and (not largura(f) or (largura(f) >= 1000 if nome == "desktop" else largura(f) <= 600))]
            if not certas:
                falta.append("%s: captura %s em .impeccable/review/, posterior à última edição, %s" % (
                    raiz.name, nome, "com 1000px ou mais de largura: layout de PC, não o do celular esticado" if nome == "desktop" else "com até 600px de largura"))
        novas = [Path(n) for n in p["novas"] if Path(n).is_file()]
        comp = componente_marca(raiz)
        # pedido de visual: toda tela mexida (não só a nova) passa pela hierarquia e pelo veredito
        visuais = [Path(n) for n in p.get("telas", []) if Path(n).is_file() and Path(n).name != Path(comp or "-").name] if e.get("visual") else []
        for n in visuais:
            if hierarquia_falta(contrato_de(raiz, n)):
                falta.append("%s: pedido de visual sem hierarquia. Escreva `HIERARQUIA:` (N1, N2, N3, Ação, Fora) no contrato em .impeccable/surfaces/ que cite %s "
                             "(sem contrato, crie um só com esse bloco) e aplique PRINCIPIOS.md a partir dele" % (n.name, n.name))
        ver = rev / "veredito.md"
        if (novas or visuais) and not (ver.is_file() and ver.stat().st_mtime >= p["inicio"] and re.match(r"\W*APROVADO", ler(ver) or "")):
            falta.append("%s: veredito do revisor sobre a tela %s em .impeccable/review/veredito.md, com APROVADO na primeira linha (reprovado: corrija e peça de novo)"
                         % (raiz.name, "nova" if novas else "mexida"))
        elif (novas or visuais) and not re.search(r"(?mi)^\W*hierarquia\s*:", ler(ver)):
            falta.append("%s: o veredito precisa da linha `HIERARQUIA:` com o teste do olho semicerrado: o que continuou visível e se bate com o N1 e a Ação do contrato" % raiz.name)
        for n in novas if comp else []:
            marca = bloco(contrato_de(raiz, n), "MARCA")
            if marca and not re.match(r"(?i)n[ãa]o aparece", marca) and n.name != Path(comp).name and not re.search(r"\b%s\b" % re.escape(Path(comp).stem), ler(n), re.I):
                falta.append("%s: o contrato promete o símbolo (%s), mas a tela não usa %s" % (n.name, marca[:60], comp))
    return falta


def gancho_proprio(cwd):
    """A pasta (ou uma acima) já liga o direcao.py do kit nas configurações do Claude Code."""
    p = Path(cwd or ".").resolve()
    return any("direcao.py" in ler(d / ".claude" / n) for d in (p, *p.parents) for n in ("settings.json", "settings.local.json"))


def tratar(ev):
    # instalação antiga ou pasta que liga o kit por conta própria: o gancho do plugin fica quieto para não rodar em dobro
    if "plugins" in AQUI.parts and gancho_proprio(ev.get("cwd")):
        return None
    nome, sessao = ev.get("hook_event_name"), ev.get("session_id", "")
    e = estado(sessao)
    if nome in ("UserPromptSubmit", "SessionStart", "SubagentStart"):
        raiz = raiz_web(Path(ev.get("cwd") or ".") / "x")
        pedido = sem_acento(ev.get("prompt", "")) if nome == "UserPromptSubmit" else ""
        if pedido and not e.get("web") and (PEDIDO_KIT.search(pedido) or do_kit(raiz)):
            e["web"] = True
            gravar(sessao, e)
        if not e.get("web"):
            return None
        if pedido and not e.get("visual") and PEDIDO_VISUAL.search(pedido):
            e["visual"] = True
            gravar(sessao, e)
        projeto = raiz if do_kit(raiz) else next((p for p in reversed(list(e.get("editou", {}))) if do_kit(p)), None)
        return {"hookSpecificOutput": {"hookEventName": nome, "additionalContext": contexto(projeto, e.get("visual"))}}
    if nome == "PreToolUse":
        ent = ev.get("tool_input") or {}
        alvo = ent.get("file_path") or ""  # comando de terminal não conta: ler pasta com 2>/dev/null não é gravar
        # uma cobrança por sessão: a transcrição pode atrasar e a trava não pode virar laço
        if e.get("web") and not e.get("cobrou") and re.search(r"PRODUCT\.md|IDENTIDADE\.md|\.impeccable[/\\]surfaces", alvo):
            e["cobrou"] = True
            gravar(sessao, e)
            if not explicou(ev.get("transcript_path")):
                return negar("conte o caminho antes de gravar. Em até 3 linhas, escritas ao usuário: o que entendeu, a lógica que vai seguir e "
                             "o que será medido em cada etapa. Depois repita a gravação.")
        r = antes(ev)
        w = None if r else escrita(ev)
        raiz = w and raiz_web(w[0])
        if do_kit(raiz) and not livre(w[0], raiz):
            p = e.setdefault("editou", {}).setdefault(str(raiz), {"inicio": time.time(), "novas": []})
            p["quando"] = time.time()
            if re.search(TELA + "$", w[0].name, re.I):
                for lista in ("novas", "telas") if w[1] else ("telas",):
                    if str(w[0]) not in p.setdefault(lista, []):
                        p[lista].append(str(w[0]))
            e["web"] = True
            gravar(sessao, e)
        return r
    if nome == "Stop" and not ev.get("stop_hook_active"):
        falta = fim(e)
        if falta:
            return {"decision": "block", "reason": "Boomerang Kit, etapa 6 (conferir):\n- " + "\n- ".join(falta) + "\nFaça agora. Se algo não dá para fazer aqui, diga ao usuário exatamente o quê e por quê."}
    return None


def teste():
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory(dir=AQUI.parent, prefix="kitweb-teste-") as pr:
        pr, sid = Path(pr), "teste-%d" % os.getpid()
        assert not gancho_proprio(pr)
        (pr / ".claude").mkdir()
        (pr / ".claude/settings.json").write_text('{"hooks": {"Stop": [{"hooks": [{"command": "py .claude/kitweb/direcao.py"}]}]}}')
        assert gancho_proprio(pr / "src"), "configuração numa pasta acima também conta"
        (pr / ".claude/settings.json").unlink()
        (pr / "package.json").write_text("{}")
        (pr / "src").mkdir()
        fora = Path(tmp) / "outro"
        (fora / "src").mkdir(parents=True)
        (fora / "package.json").write_text("{}")
        tela = pr / "src/Hoje.tsx"
        ev = lambda n, **k: tratar({"hook_event_name": n, "session_id": sid, "cwd": str(pr), **k})
        pre = lambda f=tela, t="oi", ferr="Write": ev("PreToolUse", tool_name=ferr, tool_input={"file_path": str(f), "content": t, "new_string": t})
        sh = lambda c: ev("PreToolUse", tool_name="Bash", tool_input={"command": c})
        pede = lambda p, s: tratar({"hook_event_name": "UserPromptSubmit", "session_id": sid + s, "cwd": tmp, "prompt": p})
        assert pede("qual o saldo do banco?", "a") is None and pede("cria um app com design bonito", "a") is None, "palavra solta não liga"
        assert "instalar PASTA" in pede("use o Kit Web nisso", "b")["hookSpecificOutput"]["additionalContext"]
        assert pede("ok, continua", "b"), "depois de ligado vale em toda rodada"
        motivo = lambda r: r["hookSpecificOutput"]["permissionDecisionReason"]
        assert pre(fora / "src/Hoje.tsx", '<input type="date"/>') is None, "projeto sem o kit não é barrado"
        (pr / "kitweb.json").write_text("{}")
        ctx = tratar({"hook_event_name": "UserPromptSubmit", "session_id": sid + "c", "cwd": str(pr), "prompt": "segue"})
        assert "etapa 1 Produto" in ctx["hookSpecificOutput"]["additionalContext"] and "2 Marca" not in ctx["hookSpecificOutput"]["additionalContext"]
        leitura = ev("PreToolUse", tool_name="Bash", tool_input={"command": "ls .impeccable/surfaces 2>/dev/null"})
        assert leitura is None, "ler pasta não cobra 'conte o caminho'"
        assert "BuscaAdicionar" in motivo(pre(pr / "src/ui/x.tsx", "<select>") or pre(t="<select name='a'>"))
        assert "Spinner" in motivo(pre(t="<p>Carregando...</p>")) and "Spinner" not in motivo(pre(t="<p>Carregando a lista</p>"))
        for n in ("1 Produto", "2 Marca", "3 Estrutura", "4 Contrato"):
            assert n in motivo(pre()), n
        assert pre(pr / "src/ui/button.tsx") is None and pre(pr / "server.py") is None and pre(Path(tmp) / "x.tsx") is None
        assert sh("cat > src/Hoje.tsx <<'EOF'") and sh("open('src/Hoje.tsx','w').write(x)") and not sh("grep x src/Hoje.tsx 2>/dev/null")
        assert not sh("open('a.md','w').write('fala da Hoje.tsx')") and not sh("open('src/Hoje.tsx', encoding='utf-8').read()")
        (pr / "PRODUCT.md").write_text("produto " * 60)
        (pr / "marca").mkdir()
        (pr / "marca/simbolo.svg").write_text("<svg/>")
        ident = "# Identidade\n" + "a rotina é uma batida " * 20 + "\n#1b4d3e #e9f2ec #e3a948\nComponente: `src/onda.tsx`\n"
        (pr / "marca/IDENTIDADE.md").write_text(ident, encoding="utf-8")
        assert "Símbolo na interface" in motivo(pre())
        (pr / "marca/IDENTIDADE.md").write_text(ident + "## Símbolo na interface\n| a | b |\n|---|---|\n| x | y |\n| z | w |\n", encoding="utf-8")
        assert "2 Marca" not in motivo(pre())
        assert pre(pr / "src/onda.tsx") is None, "o componente do símbolo nasce na etapa 2"
        sup = pr / ".impeccable/surfaces"
        sup.mkdir(parents=True)
        corpo = "# src/Hoje.tsx\n" + "\n".join("%s: %s" % (b, "texto de verdade que ocupa este bloco inteiro") for b in BLOCOS)
        hier = "HIERARQUIA:\n- N1: a próxima rega\n- N2 — dias desde a última\n- N3: histórico\n- Ação: Reguei\n- Fora: notas (no detalhe)\n"
        (sup / "hoje.md").write_text(corpo + "\nHIERARQUIA:\n- N1: tudo\nPECAS:\n- acervo:bklit/area-chart\n", encoding="utf-8")
        assert "falta N2, Ação" in motivo(pre()), "hierarquia sem N2 e sem ação barra a tela nova"
        corpo += "\n" + hier
        grava = lambda extra: (sup / "hoje.md").write_text(corpo + "\n" + extra, encoding="utf-8")
        grava("ESCOLHA: A próxima batida, Igor\nMARCA: onda preenche com dias feitos sobre a meta\nPECAS: kit:contador | kit:nao-existe\n")
        assert not hierarquia_falta(ler(sup / "hoje.md")) and "HIERARQUIA" not in motivo(pre()), "travessão e acento valem"
        assert "kit:nao-existe" in motivo(pre())
        grava("ESCOLHA: A próxima batida, Igor\nMARCA: onda preenche com dias feitos sobre a meta\nPECAS:\n- kit:contador=dias entre regas\n")
        assert "SEM-ACERVO" in motivo(pre()), "só peça da casa não passa"
        grava("ESCOLHA: A próxima batida, Igor\nMARCA: onda preenche com dias feitos sobre a meta\nPECAS:\n- kit:contador=dias entre regas\nSEM-ACERVO: busquei lista, carrinho e orçamento; nada do acervo serve a esta tela simples\n")
        assert pre() is None, "SEM-ACERVO com motivo libera"
        certo = (sup / "hoje.md").read_text(encoding="utf-8")
        for p, barra in (("docs/plano.md, aguardando Igor", True), ("docs/plano.md, aprovado por Igor em 12/12/2026", False)):
            (sup / "hoje.md").write_text(certo + "\nPLANO: " + p + "\n", encoding="utf-8")
            assert bool(pre()) == barra and bool(pre(pr / "src/a.css", ferr="Edit")) == barra, p
        (sup / "hoje.md").write_text(certo, encoding="utf-8")
        png = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        png.write(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (390).to_bytes(4, "big") + b"0" * 20); png.close()
        assert largura(png.name) == 390 and largura(__file__) == 0
        os.unlink(png.name)
        grava("ESCOLHA: A próxima batida, Igor\nMARCA: onda preenche com dias feitos sobre a meta\nPECAS:\n- kit:contador=dias entre regas\n- kit:seletor-cor (cor)\n- acervo:bklit/area-chart\n")
        assert "CampoHora" in motivo(pre(t='<input type="time"/>')) and pre(t='<input type="text"/>') is None
        assert pre(pr / "src/Outra.tsx"), "tela sem contrato próprio não pega carona no de outra"
        tela.write_text("const x = 1")
        pre(tela, ferr="Edit")
        r = ev("Stop")["reason"]
        assert all(x in r for x in ("mobile", "desktop", "veredito", "não usa src/onda.tsx")), r
        assert ev("Stop", stop_hook_active=True) is None
        tela.write_text("import { Onda } from './onda'")
        rev = pr / ".impeccable/review"
        rev.mkdir()
        for n in ("hoje-mobile.png", "hoje-desktop.png"):
            (rev / n).write_bytes(b"0" * 4000)
        (rev / "veredito.md").write_text("REPROVADO")
        assert "APROVADO" in ev("Stop")["reason"], "reprovado não fecha a etapa"
        (rev / "veredito.md").write_text("APROVADO")
        assert "olho semicerrado" in ev("Stop")["reason"], "veredito sem a linha HIERARQUIA não fecha"
        (rev / "veredito.md").write_text("APROVADO\nHIERARQUIA: desfocado, ficam a próxima rega e o botão Reguei; bate com N1 e Ação\n")
        assert ev("Stop") is None, ev("Stop")
        # pedido de visual numa tela que já existe: cobra a hierarquia dela; pedido que não é visual, não
        antiga = pr / "src/Antiga.tsx"
        antiga.write_text("x")
        for s, prompt, cobra in (("v", "melhora o visual da tela Antiga", True), ("n", "corrige o cálculo da Antiga", False)):
            evs = lambda n, **k: tratar({"hook_event_name": n, "session_id": sid + s, "cwd": str(pr), **k})
            ctx = evs("UserPromptSubmit", prompt=prompt)["hookSpecificOutput"]["additionalContext"]
            assert not cobra or "PRINCIPIOS.md" in ctx, ctx
            evs("PreToolUse", tool_name="Edit", tool_input={"file_path": str(antiga), "new_string": "y"})
            r = (evs("Stop") or {}).get("reason", "")
            assert ("Antiga.tsx: pedido de visual sem hierarquia" in r) == cobra, r
        (sup / "antiga.md").write_text("# src/Antiga.tsx\n" + hier, encoding="utf-8")
        (rev / "veredito.md").write_text("APROVADO\nHIERARQUIA: ficam a próxima rega e o Reguei\n")
        r =(tratar({"hook_event_name": "Stop", "session_id": sid + "v", "cwd": str(pr)}) or {}).get("reason", "")
        assert "sem hierarquia" not in r and "mexida" not in r, "contrato só com HIERARQUIA vale para tela que já existe"
        fora_ctx = pede("melhora o visual com o bumerangue", "d")["hookSpecificOutput"]["additionalContext"]
        assert "instalar PASTA" in fora_ctx and "PRINCIPIOS.md" in fora_ctx, "fora de projeto do kit, os princípios vêm no contexto"
        conv = pr / "conversa.jsonl"
        fala = lambda quem, txt: json.dumps({"type": quem, "message": {"content": [{"type": "text", "text": txt}]}}) + "\n"
        conv.write_text(fala("user", "cria um app"))
        doc = lambda: ev("PreToolUse", tool_name="Write", transcript_path=str(conv), tool_input={"file_path": str(pr / "PRODUCT.md"), "content": "x"})
        assert not explicou(str(conv)) and "conte o caminho" in motivo(doc()) and doc() is None, "cobra uma vez só"
        conv.write_text(fala("user", "cria um app") + fala("assistant", "entendi " * 20))
        assert explicou(str(conv)) and explicou("")
        (pr / "web").mkdir()
        (pr / "web/package.json").write_text("{}")
        assert raiz_web(pr / "web/src/A.tsx") == pr.resolve()
        for s in ("", "a", "b", "c", "d", "v", "n"):
            arquivo_estado(sid + s).unlink(missing_ok=True)
    print("ok: direção")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["teste"]:
        teste()
    else:
        try:
            saida = tratar(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
            if saida:
                print(json.dumps(saida))
        except Exception as erro:  # o gancho nunca trava o trabalho
            print("kit web: %r" % erro, file=sys.stderr)
