// Demonstração do módulo acesso na vitrine (não vai para o projeto): o app de mentira que fica atrás da porta.
import { useState } from 'react';
import { Acesso, TrocarSenha, useConta } from './arquivos/web/src/modulos/acesso/Acesso';

function Dentro() {
  const { conta, sair, atualizar } = useConta();
  const [trocando, setTrocando] = useState(false);
  return (
    <div className="demo-app">
      <header className="demo-topo">
        <strong>Seu app</strong>
        <span>{conta.nome}{conta.dono ? ' · dono' : ''}</span>
        <button onClick={sair}>Sair</button>
      </header>
      <div className="demo-corpo">
        <p>Você entrou como <b>{conta.usuario}</b>. Aqui começa o app; tudo daqui para dentro chama <code>acesso.exige(req)</code> no servidor.</p>
        {trocando
          ? <div className="demo-caixa"><TrocarSenha aoTrocar={c => { atualizar(c); setTrocando(false); }} /></div>
          : <button onClick={() => setTrocando(true)}>Trocar senha</button>}
      </div>
    </div>
  );
}

export default function Demo() {
  return <Acesso titulo="Seu app"><Dentro /></Acesso>;
}
