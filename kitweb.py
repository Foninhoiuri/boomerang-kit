"""Kit Web: direção, componentes e referências para projetos web. Cada parte funciona sozinha.

Uso (Python 3.9+, só biblioteca padrão):
  python kitweb.py instalar PASTA [--site]     põe tudo dentro do projeto: skills, gancho, método, componentes
  python kitweb.py estado [PASTA]              em que etapa o projeto está e o que falta
  python kitweb.py buscar TERMOS               peça pronta: da casa e do acervo, em português, com o comando de instalar
  python kitweb.py componentes [--ver ID | --copiar PASTA]
  python kitweb.py referencias [TERMOS | --ver ID]
  python kitweb.py adicionar --id x --nome X --url https://... --categoria referencia [--licenca MIT] [--tags a,b] [--resumo "..."]
  python kitweb.py manter                      renova o acervo, confere links e avisa skill com versão nova
  python kitweb.py modulos [--ver NOME]        módulos prontos (servidor e tela) que vão para o projeto
  python kitweb.py instalar-modulo NOME [PASTA] copia o módulo para o projeto, com versão e impressão digital
  python kitweb.py devolver NOME [PASTA] [--aplicar --nota "..."]   melhoria feita no projeto volta para o kit
  python kitweb.py atualizar NOME [PASTA]      traz a versão nova do kit para o projeto
  python kitweb.py teste
"""
import argparse
import difflib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import acervo
import direcao

KIT = Path(__file__).resolve().parent
CATALOGO = KIT / "catalogo.json"
CACHE = Path.home() / ".kitweb"
INI, FIM = "<!-- kit-web -->", "<!-- /kit-web -->"
ACESSOS = ("gratis", "gratis+pro", "freemium", "pago", "conferir")


def baixar(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "KitWeb"}), timeout=180).read()


# ── direção ────────────────────────────────────────────
def skill(nome, s):
    """Pasta da skill na versão fixada (commit exato), baixada uma vez por máquina."""
    alvo = CACHE / ("%s-%s" % (nome, s["commit"][:12]))
    if not alvo.is_dir():
        tmp = alvo.with_suffix(".tmp")
        shutil.rmtree(tmp, ignore_errors=True)
        with tarfile.open(fileobj=io.BytesIO(baixar("https://codeload.github.com/%s/tar.gz/%s" % (s["repo"], s["commit"])))) as t:
            for m in t.getmembers():
                rel = m.name.partition("/")[2]
                destino = next((para + rel[len(de):] for de, para in s["pastas"].items() if rel == de or rel.startswith(de + "/")), None)
                if m.isfile() and destino and ".." not in Path(destino).parts:
                    p = tmp / destino
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(t.extractfile(m).read())
                    p.chmod(0o755 if m.mode & 0o100 else 0o644)
        tmp.rename(alvo)
    return alvo


def bloco(arquivo, corpo):
    """Grava o trecho do Kit num arquivo do projeto sem tocar no resto."""
    s = direcao.ler(arquivo)
    novo = "%s\n%s\n%s" % (INI, corpo.strip(), FIM)
    s = re.sub(re.escape(INI) + ".*?" + re.escape(FIM), lambda _: novo, s, flags=re.S) if INI in s else (s.rstrip() + "\n\n" + novo).lstrip() + "\n"
    arquivo.write_text(s, encoding="utf-8", newline="\n")


def ligar_gancho(pasta, script, ligar=True):
    """Liga o gancho no projeto. ligar=False só tira o antigo: com o plugin instalado, o gancho vem dele."""
    alvo = pasta / ".claude/settings.json"
    d = json.loads(direcao.ler(alvo) or "{}")
    cmd = 'py -X utf8 "$CLAUDE_PROJECT_DIR/{0}" 2>/dev/null || python3 -X utf8 "$CLAUDE_PROJECT_DIR/{0}" 2>/dev/null || true'.format(script)
    ferr = "Write|Edit|MultiEdit|Bash|PowerShell"
    for ev in ("SessionStart", "UserPromptSubmit", "SubagentStart", "PreToolUse", "PostToolUse", "Stop"):
        grupos = d.setdefault("hooks", {}).setdefault(ev, [])
        grupos[:] = [g for g in grupos if not any(re.search(r"/(gancho|direcao)\.py", h.get("command", "")) for h in g.get("hooks", []))]
        if ev != "PostToolUse" and ligar:
            g = {"hooks": [{"type": "command", "command": cmd, "timeout": 10, "shell": "bash"}]}
            grupos.append({"matcher": ferr, **g} if ev == "PreToolUse" else g)
        if not grupos:
            del d["hooks"][ev]
    if not d.get("hooks"):
        d.pop("hooks", None)
        if not d and not alvo.is_file():
            return
    alvo.parent.mkdir(parents=True, exist_ok=True)
    alvo.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def bash():
    """O Bash de verdade; no Windows o `bash` do PATH costuma ser o do WSL."""
    if os.name != "nt":
        return shutil.which("bash")
    git = shutil.which("git")
    achados = [Path(git).resolve().parents[1] / "bin/bash.exe"] if git else []
    achados += [Path(os.environ.get(v, "C:/")) / "Git/bin/bash.exe" for v in ("ProgramFiles", "LOCALAPPDATA")]
    return next((str(p) for p in achados if p.is_file()), None)


def navegador():
    bases = [os.environ.get(v, "") for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    fixos = [Path(b) / r for b in bases if b for r in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")]
    fixos.append(Path("/Applications/Google Chrome.app"))
    return next((str(p) for p in fixos if p.exists()), None) or next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "chrome"))), None)


def requisitos():
    """(nome, achou, para que serve) do que o Kit usa e não instala sozinho."""
    no = shutil.which("node")
    v = subprocess.run([no, "--version"], capture_output=True, text=True).stdout.strip() if no else ""
    num = tuple(int(x) for x in re.findall(r"\d+", v)[:2])
    return [("Python", sys.version.split()[0] if shutil.which("py") or shutil.which("python3") else "", "`py` ou `python3` no PATH, para os ganchos"),
            ("Bash", bash(), "ganchos e Impeccable (no Windows vem com o Git)"),
            ("Node 22.12+", v if num >= (22, 12) else "", "React e Vite%s" % (" (achei %s)" % v if v else "")),
            ("npm", shutil.which("npm"), "dependências do projeto"),
            ("Navegador", navegador(), "capturas da etapa 6 (Chrome, Edge ou Chromium)")]


def preparar_front(pasta):
    """Pasta nova ganha a base React; projeto React existente ganha o que faltar. Devolve o erro, se houver."""
    raiz = next((p for p in [pasta] + [pasta / n for n in ("web", "frontend", "client", "site", "app")] if (p / "package.json").is_file()), None)
    modelo = json.loads(direcao.ler(KIT / "base/package.json") or "{}")
    if not raiz:
        codigo = [p.name for p in pasta.iterdir() if not p.name.startswith(".") and p.suffix.lower() not in (".md", ".png", ".jpg", ".jpeg", ".svg", ".pdf", ".txt") and p.name not in ("marca", "docs")]
        if codigo or not modelo:
            print("Front: pasta com código e sem package.json; nada criado. Crie o front e rode `instalar` de novo.")
            return
        shutil.copytree(KIT / "base", pasta, dirs_exist_ok=True)
        shutil.copytree(pasta_kit(), pasta / "src/kit", dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.teste.ts"))
        print("Front: base React + Vite criada, componentes em src/kit.")
        raiz, faltam = pasta, []
    else:
        try:
            pac = json.loads(direcao.ler(raiz / "package.json"))
        except ValueError:
            return "package.json inválido"
        tem = {**pac.get("dependencies", {}), **pac.get("devDependencies", {}), **pac.get("peerDependencies", {})}
        if "react" not in tem:
            print("Front: package.json sem React; os componentes da casa são React. Nenhum pacote foi acrescentado.")
            return
        faltam = ["react-dom"] if "react-dom" not in tem and "react-native" not in tem else []
    travas = {"pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "bun.lock": "bun", "bun.lockb": "bun"}
    ger = next((g for f, g in travas.items() if (raiz / f).is_file()), "npm")
    if (raiz / "node_modules").is_dir() and not faltam:
        return print("Front: dependências já instaladas (%s)." % raiz.name)
    exe = shutil.which(ger)
    if not exe:
        return "%s não encontrado para instalar as dependências" % ger
    cmd = [exe, "add" if ger != "npm" and faltam else "install"] + faltam + (["--no-fund", "--no-audit"] if ger == "npm" else [])
    print("Front: %s" % " ".join([ger] + cmd[1:]), flush=True)
    ok = subprocess.run(cmd, cwd=raiz).returncode == 0
    if not ok and ger == "npm":  # cache do npm apontando para disco que não existe: tenta com um cache próprio
        print("Front: tentando de novo com outro cache", flush=True)
        ok = subprocess.run(cmd + ["--cache", str(CACHE / "npm")], cwd=raiz).returncode == 0
    if not ok:
        return "`%s install` falhou em %s" % (ger, raiz)


def motor(pasta):
    """Baixa agora o motor do Impeccable (conferido por SHA-256), em vez de na primeira tela. Devolve o erro, se houver."""
    b = bash()
    if not b:
        return "motor do Impeccable não instalado: falta o Bash"
    try:
        r = subprocess.run([b, (pasta / ".claude/skills/impeccable/scripts/impeccable").as_posix(), "engine-probe"], cwd=pasta, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return "motor do Impeccable: o download demorou demais"
    if not r.stdout.startswith("impeccable-engine"):
        return "motor do Impeccable: " + (r.stderr or r.stdout).strip()[-200:]
    print("motor %s" % r.stdout.strip())


def cmd_instalar(a):
    pasta = Path(a.pasta).resolve()
    if not pasta.is_dir() or pasta == KIT:
        sys.exit("Pasta de projeto inválida: %s" % pasta)
    if a.so_gancho:  # pasta que hospeda vários projetos (Jarvis): usa o Kit daqui, sem copiar nada
        ligar_gancho(pasta, Path(os.path.relpath(KIT / "direcao.py", pasta)).as_posix())
        return print("Gancho ligado em %s" % pasta)
    for nome, s in json.loads(direcao.ler(KIT / "skills.json")).items():
        if s.get("so_site") and not a.site:
            continue
        shutil.copytree(skill(nome, s), pasta / ".claude", dirs_exist_ok=True)
        print("skill %s %s (%s)" % (nome, s["versao"], s["licenca"]))
    dentro = pasta / ".claude/kitweb"
    for n in ("base", "inventario"):
        if KIT != dentro and (KIT / n).is_dir():
            shutil.copytree(KIT / n, dentro / n, dirs_exist_ok=True)
    dentro.mkdir(parents=True, exist_ok=True)
    origem = KIT / "componentes" if (KIT / "componentes").is_dir() else KIT
    for p in [KIT / n for n in ("kitweb.py", "direcao.py", "acervo.py", "acervo.json", "catalogo.json", "skills.json", "DIRECAO.md", "PRINCIPIOS.md")] + [origem / "docs.json"]:
        if p.resolve() != (dentro / p.name).resolve():
            shutil.copy2(p, dentro / p.name)
    if (origem / "kit").resolve() != (dentro / "kit").resolve():
        shutil.copytree(origem / "kit", dentro / "kit", dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.teste.ts"))
    ligar_gancho(pasta, ".claude/kitweb/direcao.py", ligar=not a.plugin)
    gravar_projeto(pasta, ler_projeto(pasta))  # marca o projeto como do kit e diz onde estão os módulos
    corpo = """## Boomerang Kit: como se faz interface neste projeto

Antes de qualquer tela, leia `.claude/kitweb/DIRECAO.md` e siga as etapas na ordem; `python .claude/kitweb/kitweb.py estado` diz onde
o projeto está. Identidade, direção de arte e o símbolo animado fazem parte do método: não espere ninguém pedir. Todo trabalho visual
(tela, componente, CSS, "melhore o visual") segue `.claude/kitweb/PRINCIPIOS.md`: hierarquia decidida no contrato antes do estilo, e
cada mudança explicada pelo princípio. Reutilize antes de criar (`kitweb.py buscar`). Conte o caminho: o que entendeu e o que vem, e uma linha ao fechar cada etapa. Código pelo Ponytail.
Skills em `.claude/skills`: impeccable (direção e revisão), ponytail (código), ux-heuristics%s.""" % (", design-taste-frontend (só site)" if a.site else "")
    bloco(pasta / "CLAUDE.md", corpo)
    bloco(pasta / "AGENTS.md", corpo)
    ign = pasta / ".gitignore"
    linhas = direcao.ler(ign).splitlines()
    novas = [x for x in ("node_modules/", "dist/", ".env", ".env.*", "!.env.example", ".claude/skills/", ".claude/agents/impeccable-*", ".claude/kitweb/", ".impeccable/config.local.json") if x not in linhas]
    if novas:
        ign.write_text("\n".join(linhas + novas) + "\n", encoding="utf-8", newline="\n")
    erros = [e for e in (motor(pasta), preparar_front(pasta)) if e]
    print("\nRequisitos:")
    for nome, achou, para in requisitos():
        print("  %s %s" % ("ok   " if achou else "FALTA", nome if achou else "%s: %s" % (nome, para)))
        if not achou:
            erros.append("falta " + nome)
    print("\nInstalado em %s. Reinstalar atualiza. Abra uma sessão nova da IA nessa pasta.\n" % pasta)
    cmd_estado(a)
    if erros:
        sys.exit("\nInstalação incompleta:\n- " + "\n- ".join(erros))


def cmd_estado(a):
    pasta = Path(a.pasta).resolve()
    for n, f in direcao.medir(pasta):
        print("%-12s %s" % (n, "ok" if not f else "falta: " + "; ".join(f)))
    rev = pasta / ".impeccable/review"
    print("%-12s %d captura(s)%s" % ("6 Conferir", len([p for p in rev.rglob("*") if p.suffix in (".png", ".jpg", ".jpeg", ".webp")]) if rev.is_dir() else 0,
                                     ", com veredito" if (rev / "veredito.md").is_file() else ", sem veredito"))
    print("%-12s %s" % ("7 Registrar", "ok" if (pasta / "DESIGN.md").is_file() else "falta DESIGN.md"))
    for nome, aqui, nokit, mudou, apos in direcao.situacao_modulos(pasta):
        print("%-12s %s %s (kit: %s)%s%s" % ("módulo", nome, aqui, nokit, ", melhorado aqui" if mudou else "", ", APOSENTADO" if apos else ""))
    for aviso in direcao.avisos_modulos(pasta):
        print("  -> " + aviso)


# ── módulos: copiados para o projeto, melhorados lá e devolvidos ao kit ──
def mods_ou_sair(pasta):
    m = direcao.pasta_modulos(pasta)
    if not m:
        sys.exit("Não achei a pasta de módulos do Kit Web (rode de dentro do Kit ou de um projeto com `kit` no kitweb.json).")
    return m


def arquivos_mod(raiz, nome):
    """{caminho no projeto: arquivo no kit} do módulo."""
    base = raiz / nome / "arquivos"
    return {p.relative_to(base).as_posix(): p for p in sorted(base.rglob("*")) if p.is_file()}


def ler_projeto(pasta):
    d = direcao.ler_json(pasta / "kitweb.json")
    d.setdefault("kit", KIT.as_posix())
    d.setdefault("modulos", {})
    d.setdefault("decisoes", [])  # gosto e recusas deste projeto, para a IA não propor de novo
    return d


def gravar_projeto(pasta, d):
    (pasta / "kitweb.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def registrar(pasta, d, nome, m, rels):
    d["modulos"][nome] = {"versao": m["versao"], "arquivos": sorted(rels), "impressao": direcao.impressao(pasta, rels)}


def cmd_modulos(a):
    raiz = mods_ou_sair(Path("."))
    todos = {p.parent.name: direcao.ler_json(p) for p in sorted(raiz.glob("*/modulo.json"))}
    if a.ver:
        m = todos.get(a.ver) or sys.exit("Módulo %s não existe. Há: %s" % (a.ver, ", ".join(todos)))
        print("%s %s: %s" % (a.ver, m["versao"], m["resumo"]))
        for t in m.get("telas", []):
            print("  tela %s: %s" % (t["nome"], t["faz"]))
        for e in m.get("endpoints", []):
            print("  %-6s %-28s %s" % (e["metodo"], e["caminho"], e["faz"]))
        print("  arquivos: " + ", ".join(arquivos_mod(raiz, a.ver)))
        return print("  depende de: " + (", ".join(m.get("depende", [])) or "nada"))
    for nome, m in todos.items():
        print("%-14s %-7s %s%s" % (nome, m["versao"], m["resumo"], "  [APOSENTADO: %s]" % m["aposentado"] if m.get("aposentado") else ""))
    print("\nVitrine (ver funcionando): cd modulos && npm install && npm run vitrine")


def cmd_instalar_modulo(a, nome=None):
    pasta, nome = Path(a.pasta).resolve(), nome or a.nome
    raiz, d = mods_ou_sair(pasta), ler_projeto(pasta)
    m = direcao.ler_json(raiz / nome / "modulo.json")
    if not m:
        sys.exit("Módulo %s não existe." % nome)
    if m.get("aposentado"):
        print("Aviso: %s está aposentado (%s)." % (nome, m["aposentado"]))
    if nome in d["modulos"]:
        return print("%s já está no projeto (%s). Para trazer versão nova: atualizar." % (nome, d["modulos"][nome]["versao"]))
    for dep in m.get("depende", []):
        if dep not in d["modulos"]:
            cmd_instalar_modulo(a, dep)
            d = ler_projeto(pasta)
    arqs = arquivos_mod(raiz, nome)
    ja = [r for r in arqs if (pasta / r).exists()]
    if ja:
        sys.exit("Não instalei %s: estes arquivos já existem no projeto e seriam sobrescritos:\n- %s" % (nome, "\n- ".join(ja)))
    for r, f in arqs.items():
        (pasta / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, pasta / r)
    registrar(pasta, d, nome, m, arqs)
    gravar_projeto(pasta, d)
    print("%s %s instalado: %d arquivo(s).%s" % (nome, m["versao"], len(arqs), "\n" + m["instalar"] if m.get("instalar") else ""))


def mudados(pasta, raiz, nome):
    """Arquivos do módulo que o projeto mudou em relação ao kit."""
    norm = lambda p: p.read_bytes().replace(b"\r\n", b"\n") if p.is_file() else None
    return [r for r, f in arquivos_mod(raiz, nome).items() if norm(pasta / r) != norm(f)]


def cmd_devolver(a):
    """Leva a melhoria do projeto ao kit: primeiro como proposta; --aplicar só depois de neutra, testada e com o sim do usuário."""
    pasta = Path(a.pasta).resolve()
    raiz, d = mods_ou_sair(pasta), ler_projeto(pasta)
    reg = d["modulos"].get(a.nome) or sys.exit("%s não está neste projeto." % a.nome)
    m = direcao.ler_json(raiz / a.nome / "modulo.json")
    prop = raiz / a.nome / "proposta"
    if a.aplicar:
        if not prop.is_dir():
            sys.exit("Sem proposta. Rode primeiro: devolver %s (sem --aplicar)." % a.nome)
        if not a.nota:
            sys.exit("--nota diz o que melhorou (vai para o CHANGELOG).")
        guarda = Path(tempfile.mkdtemp(prefix="kitweb-volta-"))
        shutil.copytree(raiz / a.nome / "arquivos", guarda, dirs_exist_ok=True)
        shutil.copytree(prop, raiz / a.nome / "arquivos", dirs_exist_ok=True)
        teste = m.get("teste")
        if teste and subprocess.run(teste, shell=True, cwd=raiz).returncode != 0:
            shutil.rmtree(raiz / a.nome / "arquivos")
            shutil.copytree(guarda, raiz / a.nome / "arquivos")
            sys.exit("O teste do módulo falhou: nada mudou no kit. Corrija a proposta em %s." % prop)
        v = list(direcao.versao(m["versao"]))
        i = {"maior": 0, "menor": 1}.get(a.tipo, 2)
        m["versao"] = ".".join(map(str, v[:i] + [v[i] + 1] + [0] * (2 - i)))
        (raiz / a.nome / "modulo.json").write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        log = raiz / a.nome / "CHANGELOG.md"
        log.write_text(direcao.ler(log).rstrip() + "\n\n## %s (%s, de %s)\n%s\n" % (m["versao"], time.strftime("%d/%m/%Y"), pasta.name, a.nota),
                       encoding="utf-8", newline="\n")
        shutil.rmtree(prop)
        registrar(pasta, d, a.nome, m, arquivos_mod(raiz, a.nome))
        gravar_projeto(pasta, d)
        return print("%s %s no kit. Os outros projetos recebem com: atualizar %s" % (a.nome, m["versao"], a.nome))
    if direcao.versao(m["versao"]) != direcao.versao(reg["versao"]):
        sys.exit("O kit já tem %s %s e o projeto está na %s: atualize antes de devolver, para não desfazer a outra melhoria." % (a.nome, m["versao"], reg["versao"]))
    lista = mudados(pasta, raiz, a.nome)
    if not lista:
        return print("%s está igual ao kit: nada a devolver." % a.nome)
    shutil.rmtree(prop, ignore_errors=True)
    for r in lista:
        (prop / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pasta / r, prop / r)
        antes, depois = (direcao.ler(f).splitlines() for f in (raiz / a.nome / "arquivos" / r, pasta / r))
        sys.stdout.writelines(l + "\n" for l in difflib.unified_diff(antes, depois, "kit/" + r, pasta.name + "/" + r, lineterm=""))
    print("\nProposta em %s.\nAntes de --aplicar:\n- deixe neutro: sem marca, nome de cliente, texto ou regra de negócio de %s;\n"
          "- o que for do projeto fica no projeto, fora do módulo;\n- mostre ao usuário e espere o sim;\n"
          "- então: devolver %s --aplicar --nota \"o que melhorou\" [--tipo menor|maior] (maior = quebra quem usa)." % (prop, pasta.name, a.nome))


def cmd_atualizar(a):
    pasta = Path(a.pasta).resolve()
    raiz, d = mods_ou_sair(pasta), ler_projeto(pasta)
    reg = d["modulos"].get(a.nome) or sys.exit("%s não está neste projeto." % a.nome)
    m = direcao.ler_json(raiz / a.nome / "modulo.json")
    if direcao.versao(m["versao"]) <= direcao.versao(reg["versao"]):
        return print("%s já está na versão do kit (%s)." % (a.nome, reg["versao"]))
    if direcao.impressao(pasta, reg["arquivos"]) != reg["impressao"]:
        sys.exit("%s foi mudado neste projeto. Devolva a melhoria primeiro (devolver %s) ou desfaça a mudança: atualizar agora apagaria o que foi feito aqui."
                 % (a.nome, a.nome))
    arqs = arquivos_mod(raiz, a.nome)
    for r in set(reg["arquivos"]) - set(arqs):
        (pasta / r).unlink(missing_ok=True)
    for r, f in arqs.items():
        (pasta / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, pasta / r)
    print("%s: %s -> %s" % (a.nome, reg["versao"], m["versao"]))
    registrar(pasta, d, a.nome, m, arqs)
    gravar_projeto(pasta, d)
    print(direcao.ler(raiz / a.nome / "CHANGELOG.md").split("## %s" % reg["versao"])[0].strip())


# ── componentes ────────────────────────────────────────
def pasta_kit():
    return KIT / "componentes/kit" if (KIT / "componentes/kit").is_dir() else KIT / "kit"


def cmd_componentes(a):
    docs = direcao.dados("docs.json")
    if a.ver:
        c = docs.get(a.ver) or sys.exit("Ids: " + ", ".join(docs))
        print("# %s (%s)\n%s\n\n%s\n\n%s\n" % (c["nome"], c["categoria"], c["descricao"], c["importar"], c["uso"]))
        return print("\n".join("  %s: %s (padrão %s) — %s" % tuple(p) for p in c["props"]))
    if a.copiar:
        destino = Path(a.copiar) / "kit"
        shutil.copytree(pasta_kit(), destino, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.teste.ts"))
        return print("Copiado para %s. Importe './kit/kit.css' uma vez; a cor da marca entra em --kw-acento. Não edite a cópia." % destino)
    for i, c in docs.items():
        print("%-16s %s" % (i, c["nome"]))


def cmd_buscar(a):
    texto = " ".join(a.termos)
    casa = [(i, c) for i, c in direcao.dados("docs.json").items() if acervo.partes(i + " " + c["nome"]) & acervo.partes(texto)]
    for i, c in casa:
        print("kit:%s — %s" % (i, c["nome"]))
    for i in acervo.buscar(texto, a.n):
        print("acervo:%s — %s\n    %s" % (i["id"], i["resumo"], acervo.instalar(i)))
    for lib, grupo, x in acervo.buscar_inventario(texto, catalogo(), a.n):
        aviso = " [paga: só referência]" if x.get("pro") is True or lib["acesso"] == "pago" else " [confira o plano: %s]" % lib["acesso"] if lib["acesso"] != "gratis" else ""
        print("lib:%s — %s (%s)%s\n    %s" % (lib["id"], x["nome"], grupo, aviso, lib["url"]))


# ── referências ────────────────────────────────────────
def catalogo():
    return json.loads(direcao.ler(CATALOGO))


def linha(i):
    aviso = "\n  ! " + i["cuidado"] if i.get("cuidado") else ""
    if i["acesso"] in ("pago", "gratis+pro", "freemium"):
        aviso += "\n  ! Parte paga: só referência; a ideia se recria do zero, sem abrir o código."
    return "lib:%s — %s | %s | %s\n  %s\n  %s%s" % (i["id"], i["nome"], i["acesso"], i["licenca"], i["url"], i.get("resumo", ""), aviso)


def cmd_referencias(a):
    d = catalogo()
    if a.ver:
        print(linha(next((i for i in d["itens"] if i["id"] == a.ver), None) or sys.exit("Não existe: " + a.ver)))
        for g in json.loads(direcao.ler(KIT / "inventario" / (a.ver + ".json")) or "{}").get("grupos", []):
            print("- %s (%d): %s" % (g["nome"], len(g["itens"]), "; ".join(x["nome"] + (" [Pro]" if x.get("pro") is True else "") for x in g["itens"][:40])))
        return
    busca = acervo.partes(" ".join(a.termos))
    if not busca:
        for c, desc in d["categorias"].items():
            print("%s: %s\n  %s" % (c, desc, ", ".join(i["id"] for i in d["itens"] if i["categoria"] == c)))
        return
    nota = lambda i: len(busca & acervo.partes(" ".join([i["id"], i["nome"], i["categoria"], i.get("resumo", "")] + i["tags"])))
    for i in sorted((i for i in d["itens"] if nota(i)), key=nota, reverse=True)[:10]:
        print(linha(i))


def cmd_adicionar(a):
    d = catalogo()
    if a.categoria not in d["categorias"] or a.acesso not in ACESSOS or not re.match(r"^https?://", a.url):
        sys.exit("Categoria (%s), acesso (%s) ou URL inválidos." % (", ".join(d["categorias"]), ", ".join(ACESSOS)))
    if any(i["id"] == a.id or i["url"].rstrip("/").lower() == a.url.rstrip("/").lower() for i in d["itens"]):
        sys.exit("Já existe.")
    lista = lambda t: [x.strip() for x in t.split(",") if x.strip()]
    d["itens"].append({"id": a.id, "nome": a.nome, "url": a.url, "categoria": a.categoria, "stack": lista(a.stack) or ["qualquer"], "acesso": a.acesso,
                       "licenca": a.licenca, "tags": lista(a.tags), "resumo": a.resumo, "cuidado": a.cuidado, "adicionado": date.today().isoformat()})
    CATALOGO.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(linha(d["itens"][-1]))


# ── manutenção ─────────────────────────────────────────
def cmd_manter(a):
    acervo.atualizar()
    for nome, s in json.loads(direcao.ler(KIT / "skills.json")).items():
        try:
            nova = json.loads(baixar("https://api.github.com/repos/%s/releases/latest" % s["repo"]))["tag_name"]
        except (OSError, KeyError):
            continue
        # não troca sozinho: é texto de terceiros que vira instrução; leia o que mudou e troque versão e commit
        print("%s %s%s" % (nome, s["versao"], "" if nova == s["versao"] else "  -> saiu " + nova))

    def responde(u):
        try:
            return u, urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).status
        except Exception as e:  # noqa: BLE001 — só relatório; 403 costuma ser bloqueio de robô
            return u, getattr(e, "code", type(e).__name__)
    with ThreadPoolExecutor(8) as pool:
        for u, r in pool.map(responde, [i["url"] for i in catalogo()["itens"]]):
            if r != 200:
                print(r, u)


def teste_modulos():
    """Instalar, perceber a melhoria, propor a volta e recusar atualizar por cima: num projeto de mentira, sem mexer no kit."""
    import argparse as ap
    import contextlib
    raiz = mods_ou_sair(KIT)
    nome = "acesso"
    assert all({"versao", "resumo", "telas", "endpoints"} <= set(direcao.ler_json(p)) for p in raiz.glob("*/modulo.json"))
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        pasta = Path(tmp)
        arg = ap.Namespace(pasta=tmp, nome=nome, aplicar=False, nota="", tipo="correcao")
        cmd_instalar_modulo(arg)
        reg = direcao.ler_json(pasta / "kitweb.json")["modulos"][nome]
        assert reg["arquivos"] and direcao.do_kit(pasta) and not direcao.avisos_modulos(pasta)
        f = pasta / reg["arquivos"][0]
        f.write_text(direcao.ler(f) + "\n// melhoria\n", encoding="utf-8")
        assert any("melhorado" in a for a in direcao.avisos_modulos(pasta))
        try:
            cmd_atualizar(arg)
        except SystemExit:
            pass
        reg2 = direcao.ler_json(pasta / "kitweb.json")["modulos"][nome]
        assert reg2 == reg, "versão igual: atualizar não mexe"
        cmd_devolver(arg)
        prop = raiz / nome / "proposta"
        try:
            assert (prop / reg["arquivos"][0]).read_text(encoding="utf-8").endswith("// melhoria\n")
        finally:
            shutil.rmtree(prop, ignore_errors=True)


def cmd_teste(a):
    d, docs = catalogo(), direcao.dados("docs.json")
    ids = [i["id"] for i in d["itens"]]
    assert len(ids) == len(set(ids)) and all(i["categoria"] in d["categorias"] and i["acesso"] in ACESSOS for i in d["itens"])
    assert acervo.buscar("grafico area")[0]["id"] == "bklit/area-chart"
    fonte = "".join(p.read_text(encoding="utf-8") for p in pasta_kit().glob("*.tsx"))
    for peca in re.findall(r"[A-Z]\w+", " ".join(direcao.CAMPOS.values())):
        assert re.search(r"export function %s\b" % peca, fonte), "a trava manda usar %s, que não existe" % peca
    assert all(len(p) == 4 for c in docs.values() for p in c["props"])
    assert all(len(s["commit"]) == 40 for s in json.loads(direcao.ler(KIT / "skills.json")).values())
    assert acervo.total_inventario() >= 30 and acervo.buscar_inventario("fundo animado", d)
    assert all({"nome", "itens"} <= set(g) for p in (KIT / "inventario").glob("*.json") for g in json.loads(direcao.ler(p))["grupos"])
    direcao.teste()
    teste_modulos()
    print("ok: %d componentes, %d no acervo, %d referências" % (len(docs), len(acervo.ler()["itens"]), len(ids)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Kit Web: direção, componentes e referências.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("instalar")
    s.add_argument("pasta")
    s.add_argument("--site", action="store_true", help="site de empresa: instala também a Taste")
    s.add_argument("--so-gancho", action="store_true", help="pasta que hospeda vários projetos")
    s.add_argument("--plugin", action="store_true", help="o gancho vem do plugin Boomerang Kit: não liga outro no projeto")
    sub.add_parser("estado").add_argument("pasta", nargs="?", default=".")
    s = sub.add_parser("buscar")
    s.add_argument("termos", nargs="+")
    s.add_argument("--n", type=int, default=10)
    s = sub.add_parser("componentes")
    s.add_argument("--ver", metavar="ID")
    s.add_argument("--copiar", metavar="PASTA")
    s = sub.add_parser("referencias")
    s.add_argument("termos", nargs="*")
    s.add_argument("--ver", metavar="ID")
    s = sub.add_parser("adicionar")
    for c in ("id", "nome", "url", "categoria"):
        s.add_argument("--" + c, required=True)
    for c, v in (("stack", ""), ("acesso", "conferir"), ("licenca", "conferir"), ("tags", ""), ("resumo", ""), ("cuidado", "")):
        s.add_argument("--" + c, default=v)
    sub.add_parser("modulos").add_argument("--ver", metavar="NOME")
    for c in ("instalar-modulo", "devolver", "atualizar"):
        s = sub.add_parser(c)
        s.add_argument("nome")
        s.add_argument("pasta", nargs="?", default=".")
    s = sub.choices["devolver"]
    s.add_argument("--aplicar", action="store_true", help="leva a proposta ao kit (só com o sim do usuário)")
    s.add_argument("--nota", default="", help="o que melhorou, para o CHANGELOG")
    s.add_argument("--tipo", choices=["correcao", "menor", "maior"], default="correcao", help="maior = muda o que quem usa precisa fazer")
    sub.add_parser("manter")
    sub.add_parser("teste")
    a = p.parse_args()
    globals()["cmd_" + a.cmd.replace("-", "_")](a)


if __name__ == "__main__":
    main()
