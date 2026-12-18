---
name: boomerang-kit
description: Build or improve software, an installable app or a website on a strong base, without AI slop. Use when the user says "use the Boomerang Kit", starts a new web project, asks for a screen, login, dashboard or site, asks to improve the look, layout or visual hierarchy of a screen, wants a ready module, or asks what step the project is in.
argument-hint: "[start | status | modules | module NAME | give-back NAME]"
---

# Boomerang Kit

The kit gives an AI three things a prompt alone never does: a **method with steps it cannot skip** (hooks measure the project's
files, not the AI's report), **working modules** copied into the project, and a way for improvements made in a project to
**come back** to the kit, so the next project starts better.

All commands are one script, standard-library Python 3.9+:

```bash
python "${CLAUDE_PLUGIN_ROOT}/kitweb.py" COMMAND ...
```

On Windows use `py` instead of `python` when `python` is not on the PATH. Output and the method itself are in Brazilian
Portuguese for now; read them and talk to the user in the user's language.

## What to do

| The user wants | Run | Then |
| --- | --- | --- |
| start a project (new or existing folder) | `kitweb.py instalar FOLDER --plugin` (add `--site` for a company website) | ask the user to open a **new session** in that folder, so the hooks see it |
| know where the project is | `kitweb.py estado FOLDER` | do only the current step; the hook also says it every turn |
| a ready piece of the product (login, sessions...) | `kitweb.py modulos`, `kitweb.py modulos --ver NAME` | `kitweb.py instalar-modulo NAME FOLDER`, follow its "instalar" line |
| to improve the visual of a screen (look, layout, hierarchy, "it looks off") | read `${CLAUDE_PLUGIN_ROOT}/PRINCIPIOS.md` | follow its "Melhore o visual" steps: the `HIERARQUIA:` block first, then principles 3–11 in order; explain each change by the principle's name. Works even before `instalar` |
| to understand why a screen works (hierarchy, Gestalt, components) | read `${CLAUDE_PLUGIN_ROOT}/PRINCIPIOS.md` | explain in the user's language, with the source of each principle |
| a component (date, money, chart...) | `kitweb.py buscar TERMS` | reuse before creating; extracting means the original code, never a rewrite |
| bring an improvement back | `kitweb.py devolver NAME FOLDER` | see "Giving back" below |
| a newer module version | `kitweb.py atualizar NAME FOLDER` | refused if the project changed the module: give it back first |

`--plugin` matters: with the plugin installed the hooks come from it, so `instalar` must not wire a second copy into the project.

## The method, in order

The full method is `${CLAUDE_PLUGIN_ROOT}/DIRECAO.md`. Steps: **1 Product** (`PRODUCT.md`: who, when, what for) → **2 Brand**
(`marca/`: meaning, SVG, palette, what the symbol does in each state) → **3 Structure** (show three, the user picks) →
**4 Contract** (`.impeccable/surfaces/NAME.md`, one per screen) → **5 Build** → **6 Review** (do the main task through the
screen, mobile and desktop captures, an independent reviewer's verdict) → **7 Record** (`DESIGN.md`).

**The visual part follows `${CLAUDE_PLUGIN_ROOT}/PRINCIPIOS.md`** (task, content hierarchy, visual hierarchy, Gestalt, scanning,
scales, component architecture, states, interaction, density, accessibility, review). It applies to screens, components and CSS
only, never to servers, screenless modules or deploys. Step 4's contract carries a `HIERARQUIA:` block (`N1`, `N2`, `N3`, `Ação`,
`Fora`) and the step 6 verdict a `HIERARQUIA:` line with the squint test result.

The hook blocks a new screen before steps 1–4 exist (contract with `HIERARQUIA:` included), blocks raw browser fields the kit already has (date, time, money, number,
color, `<select>`), blocks "Loading..." text (use a spinner or skeleton) and, at the end, asks for captures and a verdict.
Fixing an existing screen goes through steps 5 and 6 only; when the request is about its visual, the hook also asks, at the
end, for the `HIERARQUIA:` block of each screen touched and a verdict. Tell the user the path: what you understood, what comes next, one
line when each step closes.

## Giving back (the boomerang)

When the project improved a module, `estado` and the hook say so. Then:

1. `kitweb.py devolver NAME FOLDER` writes a proposal and shows the diff.
2. Make it **neutral**: no brand, client names, project copy or business rules. What belongs to the project stays there.
3. Show the user and wait for a yes. Then `kitweb.py devolver NAME FOLDER --aplicar --nota "what improved" [--tipo menor|maior]`
   runs the module test, bumps the version and writes the CHANGELOG. `maior` = users must change something.
4. The kit installed by the plugin is a read-only copy. To share with everyone, open a pull request on
   https://github.com/Foninhoiuri/boomerang-kit (see CONTRIBUTING.md).

## Module showcase

`cd "${CLAUDE_PLUGIN_ROOT}/modulos" && npm install && npm run vitrine` (port 8661): every module running with its real server,
its screens and buttons, endpoints you can call, files and changelog.
