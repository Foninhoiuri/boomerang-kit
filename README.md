# Boomerang Kit

**Build software, installable apps and websites on a strong base from day one, without AI slop.**
[Leia em português](README.pt-BR.md).

AI coding tools are fast, but left alone they skip the thinking (who is this for? what is the brand? which layout?), glue
together random components and ship screens that all look the same. Rules in a prompt don't fix it: they get forgotten or
arrive at the wrong moment. Boomerang Kit gives the AI three things instead:

| Part | What it does |
| --- | --- |
| **A method it cannot skip** | Seven steps, from product to `DESIGN.md`. Hooks measure the project's **files**, not the AI's report, block a new screen before product, brand, structure and contract exist, and block raw browser fields and "Loading..." text. Each turn, only the current step is injected. |
| **Design principles, enforced** | How senior designers decide a screen ([PRINCIPIOS.md](PRINCIPIOS.md)): task, content and visual hierarchy, Gestalt, scanning, scales, component architecture, states, interaction, density, accessibility. Every screen contract states its hierarchy before any styling, and the reviewer runs the squint test. Applies to the visual part only. |
| **Working modules** | Real, tested code copied into your project (not an npm package): server and screen. The first is `acesso`: first-run owner setup, sign in, sign out, temporary password, change password. Node 24 standard library + React, zero dependencies. |
| **The boomerang** | Improve a module inside a project and the kit notices. `devolver` turns the change into a neutral proposal, runs the module's test, bumps the version and writes the changelog. The next project starts better, and so does everyone's. |

Plus a **module showcase** (every module running with its real server, its screens, buttons and endpoints you can call),
15 house components, a searchable index of 1,399 components from 7 open libraries and a catalog of references with licenses.

## Install (Claude Code plugin)

```
/plugin marketplace add Foninhoiuri/boomerang-kit
/plugin install boomerang-kit@boomerang-kit
```

Then, in any folder, say **"use the Boomerang Kit"**. The AI runs `instalar` on the project, and from the next session on the
hooks guide every step. Ask *"what step are we in?"* at any time.

Without the plugin (any AI agent):

```bash
git clone https://github.com/Foninhoiuri/boomerang-kit.git
python boomerang-kit/kitweb.py instalar YOUR_PROJECT            # app, dashboard, tool
python boomerang-kit/kitweb.py instalar YOUR_PROJECT --site     # company website
```

### Requirements

Python 3.9+ (`py` on Windows, `python3` elsewhere) · Git (on Windows it brings the Bash the hooks use) · Node 24 for modules,
22.12+ for the React base · Chrome, Edge or Chromium for captures.

## Commands

```bash
python kitweb.py estado FOLDER                  # which step the project is in and what is missing
python kitweb.py modulos [--ver NAME]           # modules, their screens and endpoints
python kitweb.py instalar-modulo NAME FOLDER    # copy a module into the project
python kitweb.py devolver NAME FOLDER           # turn a project's improvement into a proposal for the kit
python kitweb.py atualizar NAME FOLDER          # bring a newer module version into the project
python kitweb.py buscar date picker             # reuse before creating
python kitweb.py teste                          # run every check
cd modulos && npm install && npm run vitrine    # module showcase, port 8661
```

The commands, messages and the method ([DIRECAO.md](DIRECAO.md)) are in Brazilian Portuguese for now; the AI reads them and talks
to you in your language. Translations are a welcome contribution.

## Contributing

Modules, fixes, translations and new references are welcome. Every module that comes back must be neutral and tested; see
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). Components ported from other projects keep their own licenses: [componentes/kit/LICENCAS.md](componentes/kit/LICENCAS.md).
In the catalog, `conferir` means nobody has checked the license yet; paid parts of libraries are reference only.
