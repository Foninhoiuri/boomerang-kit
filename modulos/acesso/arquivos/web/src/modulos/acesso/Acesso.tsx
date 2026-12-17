// Módulo acesso (Kit Web), tela: porta de entrada do app. Primeiro acesso cria o dono; depois, entrar; senha provisória obriga a trocar.
// Uso: <Acesso titulo="Nome do app"><App /></Acesso> e, dentro do app, useConta() para nome, sair e trocar a senha.
import { createContext, useContext, useEffect, useState, type FormEvent, type ReactNode } from 'react';
import './acesso.css';

export interface Conta { id: number; nome: string; usuario: string; dono: boolean; trocarSenha: boolean }

async function pedir<T>(caminho: string, corpo?: object): Promise<T> {
  const r = await fetch('/api/acesso/' + caminho, corpo
    ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo), credentials: 'same-origin' }
    : { credentials: 'same-origin' });
  const d = await r.json().catch(() => ({ erro: 'O servidor não respondeu direito.' }));
  if (!r.ok) throw new Error(d.erro || 'Não deu certo.');
  return d as T;
}

const ContaCtx = createContext<{ conta: Conta; sair: () => Promise<void>; atualizar: (c: Conta) => void } | null>(null);

export function useConta() {
  const c = useContext(ContaCtx);
  if (!c) throw new Error('useConta precisa estar dentro de <Acesso>.');
  return c;
}

export function Acesso({ titulo, marca, children }: { titulo: string; marca?: ReactNode; children: ReactNode }) {
  const [estado, setEstado] = useState<{ configurado: boolean; conta: Conta | null } | null>(null);
  const [falha, setFalha] = useState('');

  const ler = () => pedir<{ configurado: boolean; conta: Conta | null }>('estado').then(setEstado, e => setFalha(e.message));
  useEffect(() => { ler(); }, []);

  if (falha) return <Moldura titulo={titulo} marca={marca}><p className="acesso-erro" role="alert">{falha}</p>
    <button className="acesso-botao" onClick={() => { setFalha(''); ler(); }}>Tentar de novo</button></Moldura>;
  if (!estado) return <div className="acesso-espera" aria-busy="true"><span className="acesso-giro" aria-label="Abrindo" /></div>;

  const entrou = (conta: Conta) => setEstado({ configurado: true, conta });
  if (!estado.configurado) return <Moldura titulo={titulo} marca={marca}><PrimeiroAcesso aoCriar={entrou} /></Moldura>;
  if (!estado.conta) return <Moldura titulo={titulo} marca={marca}><Entrar aoEntrar={entrou} /></Moldura>;
  if (estado.conta.trocarSenha) return <Moldura titulo={titulo} marca={marca}><TrocarSenha provisoria aoTrocar={entrou} /></Moldura>;

  const sair = async () => { await pedir('sair', {}); setEstado({ configurado: true, conta: null }); };
  return <ContaCtx.Provider value={{ conta: estado.conta, sair, atualizar: entrou }}>{children}</ContaCtx.Provider>;
}

function Moldura({ titulo, marca, children }: { titulo: string; marca?: ReactNode; children: ReactNode }) {
  return (
    <main className="acesso">
      <section className="acesso-cartao">
        <header className="acesso-topo">{marca}<h1>{titulo}</h1></header>
        {children}
      </section>
    </main>
  );
}

function Campo({ rotulo, nome, tipo = 'text', auto, valor, mudar, dica }: {
  rotulo: string; nome: string; tipo?: string; auto: string; valor: string; mudar: (v: string) => void; dica?: string;
}) {
  const [ver, setVer] = useState(false);
  const senha = tipo === 'password';
  return (
    <label className="acesso-campo">
      <span>{rotulo}</span>
      <span className="acesso-entrada">
        <input name={nome} type={senha && ver ? 'text' : tipo} autoComplete={auto} value={valor} required
               onChange={e => mudar(e.target.value)} />
        {senha && <button type="button" className="acesso-olho" aria-label={ver ? 'Esconder senha' : 'Mostrar senha'}
                          aria-pressed={ver} onClick={() => setVer(!ver)}>{ver ? 'Esconder' : 'Mostrar'}</button>}
      </span>
      {dica && <small>{dica}</small>}
    </label>
  );
}

function Formulario({ acao, enviar, children }: { acao: string; enviar: () => Promise<void>; children: ReactNode }) {
  const [erro, setErro] = useState('');
  const [indo, setIndo] = useState(false);
  const aoEnviar = async (e: FormEvent) => {
    e.preventDefault();
    setErro('');
    setIndo(true);
    try { await enviar(); } catch (x) { setErro((x as Error).message); } finally { setIndo(false); }
  };
  return (
    <form className="acesso-form" onSubmit={aoEnviar} noValidate={false}>
      {children}
      {erro && <p className="acesso-erro" role="alert">{erro}</p>}
      <button className="acesso-botao" disabled={indo} aria-busy={indo}>
        {indo ? <span className="acesso-giro" aria-hidden /> : null}{acao}
      </button>
    </form>
  );
}

export function Entrar({ aoEntrar }: { aoEntrar: (c: Conta) => void }) {
  const [usuario, setUsuario] = useState('');
  const [senha, setSenha] = useState('');
  return (
    <Formulario acao="Entrar" enviar={async () => aoEntrar((await pedir<{ conta: Conta }>('entrar', { usuario, senha })).conta)}>
      <Campo rotulo="Usuário" nome="usuario" auto="username" valor={usuario} mudar={setUsuario} />
      <Campo rotulo="Senha" nome="senha" tipo="password" auto="current-password" valor={senha} mudar={setSenha} />
      <p className="acesso-nota">Esqueceu a senha? Peça a quem cuida das contas uma senha provisória.</p>
    </Formulario>
  );
}

export function PrimeiroAcesso({ aoCriar }: { aoCriar: (c: Conta) => void }) {
  const [nome, setNome] = useState('');
  const [usuario, setUsuario] = useState('');
  const [senha, setSenha] = useState('');
  return (
    <>
      <p className="acesso-intro">Primeiro acesso: esta conta será a do dono, com acesso a tudo.</p>
      <Formulario acao="Criar e entrar" enviar={async () => aoCriar((await pedir<{ conta: Conta }>('configurar', { nome, usuario, senha })).conta)}>
        <Campo rotulo="Seu nome" nome="nome" auto="name" valor={nome} mudar={setNome} />
        <Campo rotulo="Usuário" nome="usuario" auto="username" valor={usuario} mudar={setUsuario} dica="É com ele que você vai entrar." />
        <Campo rotulo="Senha" nome="senha" tipo="password" auto="new-password" valor={senha} mudar={setSenha} dica="8 caracteres ou mais." />
      </Formulario>
    </>
  );
}

export function TrocarSenha({ provisoria, aoTrocar }: { provisoria?: boolean; aoTrocar: (c: Conta) => void }) {
  const [atual, setAtual] = useState('');
  const [nova, setNova] = useState('');
  return (
    <>
      {provisoria && <p className="acesso-intro">Sua senha é provisória. Crie a sua para continuar.</p>}
      <Formulario acao="Trocar senha" enviar={async () => { aoTrocar((await pedir<{ conta: Conta }>('senha', { atual, nova })).conta); setAtual(''); setNova(''); }}>
        <Campo rotulo="Senha atual" nome="atual" tipo="password" auto="current-password" valor={atual} mudar={setAtual} />
        <Campo rotulo="Nova senha" nome="nova" tipo="password" auto="new-password" valor={nova} mudar={setNova} dica="8 caracteres ou mais." />
      </Formulario>
    </>
  );
}
