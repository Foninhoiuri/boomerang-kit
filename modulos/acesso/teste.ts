// Teste do módulo acesso: node --test acesso/teste.ts (de dentro de modulos/)
import { strict as ok } from 'node:assert';
import { createServer } from 'node:http';
import type { AddressInfo } from 'node:net';
import { DatabaseSync } from 'node:sqlite';
import { test } from 'node:test';
import { criarAcesso } from './arquivos/api/acesso.ts';

test('ciclo do acesso', async () => {
  const acesso = criarAcesso(new DatabaseSync(':memory:'), { segredo: 'teste', tentativas: 3 });
  const srv = createServer(async (req, res) => { if (!(await acesso.rotas(req, res))) res.writeHead(404).end(); }).listen(0);
  const base = `http://127.0.0.1:${(srv.address() as AddressInfo).port}/api/acesso/`;
  let cookie = '';
  const pede = async (c: string, corpo?: object, comCookie = true) => {
    const r = await fetch(base + c, { method: corpo ? 'POST' : 'GET', body: corpo && JSON.stringify(corpo), headers: comCookie ? { cookie } : {} });
    const novo = r.headers.get('set-cookie');
    if (novo) cookie = novo.split(';')[0];
    return { status: r.status, d: await r.json() };
  };
  try {
    ok.deepEqual((await pede('estado')).d, { configurado: false, conta: null });
    ok.equal((await pede('configurar', { nome: 'Ana', usuario: 'ana', senha: 'curta' })).status, 400);
    const dono = await pede('configurar', { nome: 'Ana', usuario: 'Ana', senha: 'senha-boa-1' });
    ok.equal(dono.d.conta.dono, true);
    ok.equal((await pede('estado')).d.conta.usuario, 'ana');
    ok.equal((await pede('configurar', { nome: 'B', usuario: 'b', senha: 'senha-boa-2' })).status, 409, 'primeiro acesso só uma vez');

    const velho = cookie;
    ok.equal((await pede('senha', { atual: 'errada', nova: 'senha-nova-1' })).status, 400);
    ok.equal((await pede('senha', { atual: 'senha-boa-1', nova: 'senha-nova-1' })).status, 200);
    ok.notEqual(cookie, velho);
    const novo = cookie;
    cookie = velho;
    ok.equal((await pede('estado')).d.conta, null, 'trocar a senha derruba as outras sessões');
    cookie = novo;
    ok.equal((await pede('estado')).d.conta.nome, 'Ana', 'a sessão de quem trocou segue');

    await pede('sair', {});
    ok.equal((await pede('estado')).d.conta, null);
    for (let i = 0; i < 3; i++) ok.equal((await pede('entrar', { usuario: 'ana', senha: 'x' }, false)).status, 401);
    ok.equal((await pede('entrar', { usuario: 'ana', senha: 'senha-nova-1' }, false)).status, 429, 'limite de tentativas');
  } finally {
    srv.close();
  }
});

test('entrar e cookie forjado', async () => {
  const acesso = criarAcesso(new DatabaseSync(':memory:'), { segredo: 'teste' });
  const srv = createServer(async (req, res) => { await acesso.rotas(req, res); }).listen(0);
  const base = `http://127.0.0.1:${(srv.address() as AddressInfo).port}/api/acesso/`;
  const post = (c: string, b: object) => fetch(base + c, { method: 'POST', body: JSON.stringify(b) });
  try {
    await post('configurar', { nome: 'Ana', usuario: 'ana', senha: 'senha-boa-1' });
    const r = await post('entrar', { usuario: 'ANA', senha: 'senha-boa-1' });
    ok.equal(r.status, 200, 'usuário sem diferença de maiúscula');
    const [id, expira] = r.headers.get('set-cookie')!.split(';')[0].split('=')[1].split('.');
    const forjado = await fetch(base + 'estado', { headers: { cookie: `sessao=${id}.${Number(expira) + 9e9}.abc` } });
    ok.equal((await forjado.json()).conta, null);
  } finally {
    srv.close();
  }
});
