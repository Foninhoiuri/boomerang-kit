// Módulo acesso (Kit Web): contas, senha com scrypt, sessão em cookie assinado, primeiro acesso e troca de senha.
// Só a biblioteca padrão do Node 24 (http, crypto, sqlite). Rotas em /api/acesso. Neutro: nada de marca nem regra de negócio.
import { createHmac, randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
import type { IncomingMessage, ServerResponse } from 'node:http';
import type { DatabaseSync } from 'node:sqlite';

export interface Conta { id: number; nome: string; usuario: string; dono: boolean; trocarSenha: boolean }

export interface OpcoesAcesso {
  segredo?: string;        // assina o cookie; padrão SESSION_SECRET (obrigatório em produção)
  cookie?: string;         // nome do cookie; padrão "sessao"
  validadeDias?: number;   // padrão 30
  minimoSenha?: number;    // padrão 8
  tentativas?: number;     // erros de login por IP a cada 15 min; padrão 10
  confiaProxy?: boolean;   // atrás de Caddy/nginx: lê o IP de X-Forwarded-For (sem proxy, o cabeçalho é falsificável)
}

export class ErroAcesso extends Error {
  status: number;
  constructor(status: number, mensagem: string) { super(mensagem); this.status = status; }
}

export function criarAcesso(db: DatabaseSync, op: OpcoesAcesso = {}) {
  const segredo = op.segredo || process.env.SESSION_SECRET || (() => {
    if (process.env.NODE_ENV === 'production') throw new Error('SESSION_SECRET é obrigatória em produção');
    return randomBytes(32).toString('hex'); // desenvolvimento: as sessões caem a cada reinício
  })();
  const COOKIE = op.cookie || 'sessao', VALIDADE = (op.validadeDias || 30) * 86_400_000;
  const MINIMO = op.minimoSenha || 8, LIMITE = op.tentativas || 10;

  db.exec(`CREATE TABLE IF NOT EXISTS contas (
    id INTEGER PRIMARY KEY, nome TEXT NOT NULL, usuario TEXT NOT NULL UNIQUE COLLATE NOCASE, hash TEXT NOT NULL,
    dono INTEGER NOT NULL DEFAULT 0, trocar_senha INTEGER NOT NULL DEFAULT 0, criado TEXT NOT NULL DEFAULT (datetime('now')))`);

  const gerarHash = (senha: string) => {
    const sal = randomBytes(16);
    return `${sal.toString('hex')}:${scryptSync(senha, sal, 64).toString('hex')}`;
  };
  const conferir = (senha: string, hash: string) => {
    const [sal, h] = hash.split(':');
    return !!sal && !!h && timingSafeEqual(scryptSync(senha, Buffer.from(sal, 'hex'), 64), Buffer.from(h, 'hex'));
  };
  // a assinatura cobre também o fim do hash: trocar a senha derruba as sessões antigas
  const assinar = (dados: string) => createHmac('sha256', segredo).update(dados).digest('base64url');
  const selo = (hash: string) => hash.slice(-12);
  const criarSessao = (id: number, hash: string) => {
    const dados = `${id}.${Date.now() + VALIDADE}`;
    return `${dados}.${assinar(dados + selo(hash))}`;
  };

  type Linha = { id: number; nome: string; usuario: string; hash: string; dono: number; trocar_senha: number };
  const porId = (id: number) => db.prepare('SELECT * FROM contas WHERE id = ?').get(id) as Linha | undefined;
  const publica = (l: Linha): Conta => ({ id: l.id, nome: l.nome, usuario: l.usuario, dono: !!l.dono, trocarSenha: !!l.trocar_senha });

  function lerCookie(req: IncomingMessage) {
    const par = (req.headers.cookie || '').split(';').map(c => c.trim().split('=')).find(([k]) => k === COOKIE);
    return par ? decodeURIComponent(par[1] || '') : '';
  }

  function linhaDaSessao(req: IncomingMessage): Linha | null {
    const [id, expira, assinatura] = lerCookie(req).split('.');
    if (!id || !expira || !assinatura || Number(expira) < Date.now()) return null;
    const l = porId(Number(id));
    if (!l) return null;
    const certo = Buffer.from(assinar(`${id}.${expira}` + selo(l.hash))), veio = Buffer.from(assinatura);
    return certo.length === veio.length && timingSafeEqual(certo, veio) ? l : null;
  }

  /** Quem está logado, ou null. */
  const quem = (req: IncomingMessage) => { const l = linhaDaSessao(req); return l ? publica(l) : null; };

  /** Conta logada; 401 sem sessão, 403 enquanto a senha provisória não for trocada. */
  function exige(req: IncomingMessage): Conta {
    const c = quem(req);
    if (!c) throw new ErroAcesso(401, 'Entre para continuar.');
    if (c.trocarSenha) throw new ErroAcesso(403, 'Troque a senha provisória antes de continuar.');
    return c;
  }

  const erros = new Map<string, { n: number; ate: number }>();
  const ip = (req: IncomingMessage) =>
    String((op.confiaProxy && req.headers['x-forwarded-for']) || req.socket.remoteAddress || '').split(',')[0].trim();
  function contarErro(chave: string) {
    const t = erros.get(chave);
    if (!t || t.ate < Date.now()) erros.set(chave, { n: 1, ate: Date.now() + 15 * 60_000 });
    else t.n++;
  }
  const bloqueado = (chave: string) => { const t = erros.get(chave); return !!t && t.ate > Date.now() && t.n >= LIMITE; };

  function poeCookie(req: IncomingMessage, res: ServerResponse, valor: string, idade: number) {
    const seguro = (op.confiaProxy && req.headers['x-forwarded-proto'] === 'https') || (req.socket as { encrypted?: boolean }).encrypted;
    res.setHeader('Set-Cookie', `${COOKIE}=${encodeURIComponent(valor)}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${idade}${seguro ? '; Secure' : ''}`);
  }

  async function corpo(req: IncomingMessage): Promise<Record<string, unknown>> {
    let t = '';
    for await (const parte of req) {
      t += parte;
      if (t.length > 10_000) throw new ErroAcesso(413, 'Pedido grande demais.');
    }
    try { return t ? JSON.parse(t) : {}; } catch { throw new ErroAcesso(400, 'O pedido não veio em JSON.'); }
  }
  const texto = (v: unknown, max: number) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
  const senhaBoa = (s: string) => {
    if (s.length < MINIMO) throw new ErroAcesso(400, `A senha precisa de ${MINIMO} caracteres ou mais.`);
    if (s.length > 200) throw new ErroAcesso(400, 'A senha passou de 200 caracteres.');
    return s;
  };
  const total = () => (db.prepare('SELECT count(*) AS n FROM contas').get() as { n: number }).n;

  const ROTAS: Record<string, (req: IncomingMessage, res: ServerResponse) => Promise<unknown>> = {
    'GET /api/acesso/estado': async req => ({ configurado: total() > 0, conta: quem(req) }),

    'POST /api/acesso/configurar': async (req, res) => {
      const b = await corpo(req);
      const nome = texto(b.nome, 80), usuario = texto(b.usuario, 60).toLowerCase(), senha = senhaBoa(String(b.senha ?? ''));
      if (!nome || !usuario) throw new ErroAcesso(400, 'Informe nome e usuário.');
      if (total() > 0) throw new ErroAcesso(409, 'O primeiro acesso já foi feito.');
      const hash = gerarHash(senha);
      const id = Number(db.prepare('INSERT INTO contas (nome, usuario, hash, dono) VALUES (?, ?, ?, 1)').run(nome, usuario, hash).lastInsertRowid);
      poeCookie(req, res, criarSessao(id, hash), VALIDADE / 1000);
      return { conta: publica(porId(id)!) };
    },

    'POST /api/acesso/entrar': async (req, res) => {
      const quemPede = ip(req);
      if (bloqueado(quemPede)) throw new ErroAcesso(429, 'Muitas tentativas. Espere 15 minutos e tente de novo.');
      const b = await corpo(req);
      const l = db.prepare('SELECT * FROM contas WHERE usuario = ?').get(texto(b.usuario, 60).toLowerCase()) as Linha | undefined;
      if (!l || !conferir(String(b.senha ?? ''), l.hash)) {
        contarErro(quemPede);
        throw new ErroAcesso(401, 'Usuário ou senha não conferem.');
      }
      erros.delete(quemPede);
      poeCookie(req, res, criarSessao(l.id, l.hash), VALIDADE / 1000);
      return { conta: publica(l) };
    },

    'POST /api/acesso/sair': async (req, res) => {
      poeCookie(req, res, '', 0);
      return { ok: true };
    },

    'POST /api/acesso/senha': async (req, res) => {
      const l = linhaDaSessao(req);
      if (!l) throw new ErroAcesso(401, 'Entre para continuar.');
      const b = await corpo(req);
      if (!conferir(String(b.atual ?? ''), l.hash)) throw new ErroAcesso(400, 'A senha atual não confere.');
      const hash = gerarHash(senhaBoa(String(b.nova ?? '')));
      db.prepare('UPDATE contas SET hash = ?, trocar_senha = 0 WHERE id = ?').run(hash, l.id);
      poeCookie(req, res, criarSessao(l.id, hash), VALIDADE / 1000); // esta sessão segue; as outras caem
      return { conta: publica(porId(l.id)!) };
    },
  };

  /** Atende as rotas do módulo. Devolve false quando o pedido não é dele. */
  async function rotas(req: IncomingMessage, res: ServerResponse): Promise<boolean> {
    const rota = ROTAS[`${req.method} ${(req.url || '').split('?')[0]}`];
    if (!rota) return false;
    try {
      const r = await rota(req, res);
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }).end(JSON.stringify(r));
    } catch (e) {
      const status = e instanceof ErroAcesso ? e.status : 500;
      if (status === 500) console.error(e);
      res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' })
        .end(JSON.stringify({ erro: status === 500 ? 'Erro no servidor.' : (e as Error).message }));
    }
    return true;
  }

  return { rotas, quem, exige, gerarHash };
}
