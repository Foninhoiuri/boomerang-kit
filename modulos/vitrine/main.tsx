// Vitrine de módulos do Kit Web: ver cada módulo funcionando, o que ele tem e como levar para o projeto.
import { lazy, StrictMode, Suspense, useState, type ComponentType } from 'react';
import { createRoot } from 'react-dom/client';
import './vitrine.css';

interface Ficha {
  versao: string; resumo: string; depende: string[]; instalar?: string; aposentado?: string; tokens?: string[];
  telas: { nome: string; faz: string; botoes: string[] }[];
  endpoints: { metodo: string; caminho: string; faz: string; recebe: string; devolve: string }[];
  servidor?: { nome: string; faz: string }[];
}

const nomeDe = (k: string) => k.split('/')[1];
const fichas = Object.fromEntries(Object.entries(import.meta.glob<Ficha>('../*/modulo.json', { eager: true, import: 'default' }))
  .map(([k, v]) => [nomeDe(k), v]));
const demos = Object.fromEntries(Object.entries(import.meta.glob<{ default: ComponentType }>('../*/vitrine.tsx'))
  .map(([k, v]) => [nomeDe(k), lazy(v)]));
const mudancas = Object.fromEntries(Object.entries(import.meta.glob<string>('../*/CHANGELOG.md', { eager: true, query: '?raw', import: 'default' }))
  .map(([k, v]) => [nomeDe(k), v]));
const arquivos = Object.keys(import.meta.glob('../*/arquivos/**/*'));

const ABAS = ['Funcionando', 'Telas e botões', 'Endpoints', 'Arquivos', 'Mudanças'] as const;

function Vitrine() {
  const nomes = Object.keys(fichas);
  const [atual, setAtual] = useState(nomes[0]);
  const [aba, setAba] = useState<(typeof ABAS)[number]>('Funcionando');
  const [rodada, setRodada] = useState(0);
  const [copiado, setCopiado] = useState(false);
  const f = fichas[atual];
  if (!f) return <p className="v-vazio">Nenhum módulo em modulos/*/modulo.json.</p>;
  const Demo = demos[atual];
  const comando = `python kitweb.py instalar-modulo ${atual} PASTA_DO_PROJETO`;
  const zerar = async () => { await fetch('/api/vitrine/zerar', { method: 'POST' }); setRodada(r => r + 1); };

  return (
    <div className="v">
      <aside className="v-lado">
        <p className="v-marca">Kit Web <span>módulos</span></p>
        <nav aria-label="Módulos">
          {nomes.map(n => (
            <button key={n} className="v-item" aria-current={n === atual} onClick={() => { setAtual(n); setAba('Funcionando'); }}>
              <span className="v-item-nome">{n}<small>{fichas[n].versao}</small></span>
              <span className="v-item-resumo">{fichas[n].resumo}</span>
            </button>
          ))}
        </nav>
      </aside>

      <main className="v-principal">
        <header className="v-cabeca">
          <div>
            <h1>{atual} <small>{f.versao}</small></h1>
            <p>{f.resumo}</p>
            {f.aposentado && <p className="v-aviso">Aposentado: {f.aposentado}</p>}
          </div>
          <button className="v-copiar" onClick={() => { navigator.clipboard.writeText(comando); setCopiado(true); setTimeout(() => setCopiado(false), 1500); }}>
            <code>{comando}</code><span>{copiado ? 'Copiado' : 'Copiar'}</span>
          </button>
        </header>

        <div className="v-abas" role="tablist">
          {ABAS.map(a => <button key={a} role="tab" aria-selected={a === aba} onClick={() => setAba(a)}>{a}</button>)}
        </div>

        {aba === 'Funcionando' && (
          <section>
            <div className="v-barra">
              <span>Servidor de verdade, banco em memória. Use como no app.</span>
              <button onClick={zerar}>Zerar dados</button>
            </div>
            <div className="v-palco">
              {Demo ? <Suspense fallback={null}><Demo key={rodada} /></Suspense> : <p className="v-vazio">Este módulo não tem demonstração (vitrine.tsx).</p>}
            </div>
          </section>
        )}

        {aba === 'Telas e botões' && (
          <section className="v-lista">
            {f.telas.map(t => (
              <article key={t.nome} className="v-cartao">
                <h2>{t.nome}</h2><p>{t.faz}</p>
                <div className="v-etiquetas">{t.botoes.map(b => <span key={b}>{b}</span>)}</div>
              </article>
            ))}
            {f.servidor?.length ? <>
              <h2 className="v-sub">No servidor</h2>
              {f.servidor.map(s => <article key={s.nome} className="v-cartao"><h2><code>{s.nome}</code></h2><p>{s.faz}</p></article>)}
            </> : null}
          </section>
        )}

        {aba === 'Endpoints' && <Endpoints lista={f.endpoints} />}

        {aba === 'Arquivos' && (
          <section className="v-lista">
            <p className="v-nota">Vão para o projeto, nestes caminhos:</p>
            <ul className="v-arquivos">{arquivos.filter(a => nomeDe(a) === atual).map(a => <li key={a}><code>{a.split('/arquivos/')[1]}</code></li>)}</ul>
            {f.instalar && <><h2 className="v-sub">Como ligar</h2><p className="v-nota">{f.instalar}</p></>}
            {f.tokens?.length ? <><h2 className="v-sub">Cores e medidas que vêm do projeto</h2>
              <div className="v-etiquetas">{f.tokens.map(t => <span key={t}><code>{t}</code></span>)}</div></> : null}
            <h2 className="v-sub">Depende de</h2><p className="v-nota">{f.depende.join(', ') || 'Nada.'}</p>
          </section>
        )}

        {aba === 'Mudanças' && <pre className="v-mudancas">{mudancas[atual] || 'Sem CHANGELOG.md.'}</pre>}
      </main>
    </div>
  );
}

function Endpoints({ lista }: { lista: Ficha['endpoints'] }) {
  const [respostas, setRespostas] = useState<Record<string, string>>({});
  const chamar = async (caminho: string) => {
    const r = await fetch(caminho);
    const texto = `${r.status}  ${JSON.stringify(await r.json(), null, 2)}`;
    setRespostas(x => ({ ...x, [caminho]: texto }));
  };
  return (
    <section className="v-lista">
      {lista.map(e => (
        <article key={e.metodo + e.caminho} className="v-cartao v-endpoint">
          <h2><span className={'v-metodo v-' + e.metodo.toLowerCase()}>{e.metodo}</span><code>{e.caminho}</code></h2>
          <p>{e.faz}</p>
          <dl>
            <dt>Recebe</dt><dd><code>{e.recebe || 'nada'}</code></dd>
            <dt>Devolve</dt><dd><code>{e.devolve}</code></dd>
          </dl>
          {e.metodo === 'GET' && <button onClick={() => chamar(e.caminho)}>Chamar agora</button>}
          {respostas[e.caminho] && <pre>{respostas[e.caminho]}</pre>}
        </article>
      ))}
    </section>
  );
}

createRoot(document.getElementById('raiz')!).render(<StrictMode><Vitrine /></StrictMode>);
