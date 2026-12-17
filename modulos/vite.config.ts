// Vitrine dos módulos: cada módulo roda aqui com o servidor dele de verdade, num banco em memória.
import react from '@vitejs/plugin-react';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { defineConfig, type Plugin } from 'vite';

type Rotas = { rotas: (req: unknown, res: unknown) => Promise<boolean> };

function servidores(): Plugin {
  return {
    name: 'vitrine-servidores',
    configureServer(server) {
      const raiz = server.config.root;
      let db = new DatabaseSync(':memory:');
      const vivos = new Map<string, { fonte: unknown; api: Rotas }>();
      server.middlewares.use(async (req, res, next) => {
        if (!req.url?.startsWith('/api/')) return next();
        if (req.method === 'POST' && req.url === '/api/vitrine/zerar') {
          db.close();
          db = new DatabaseSync(':memory:');
          vivos.clear();
          return res.setHeader('Set-Cookie', 'sessao=; Path=/; Max-Age=0').end('{}');
        }
        try {
          for (const nome of readdirSync(raiz).filter(n => existsSync(join(raiz, n, 'modulo.json')))) {
            const api = JSON.parse(readFileSync(join(raiz, nome, 'modulo.json'), 'utf8')).api;
            if (!api) continue;
            const fonte = await server.ssrLoadModule('/' + api.arquivo); // recarrega quando o módulo muda
            let vivo = vivos.get(nome);
            if (!vivo || vivo.fonte !== fonte) vivos.set(nome, vivo = { fonte, api: fonte[api.criar](db, { segredo: 'vitrine' }) });
            if (await vivo.api.rotas(req, res)) return;
          }
          next();
        } catch (e) {
          next(e);
        }
      });
    },
  };
}

export default defineConfig({ plugins: [react(), servidores()] });
