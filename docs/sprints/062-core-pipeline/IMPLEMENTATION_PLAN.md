# Implementation Plan: Sprint 062 — external-skill-intake-and-signed-release

**Canonical path**: `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/062` · **Base**: `main` at `a3afca1b`
**Status**: `DRAFT` → `APPROVED` → `EXECUTING` → `CLOSED`

> Authored at Phase 1 (Planning) by `principal_agent`, extracted to this path at
> Phase 3, and **committed before Phase 5 approves it**: `agents.md §2 triple_lock`
> names the approved Implementation Plan as its first lock, and a lock cannot close
> over an artifact that does not exist.
>
> Spanish is permitted in this document (`agents.md §1 user_chat`). Every other
> pipeline artifact is English.

---

## Context

1. **El directorio externo de skills que el framework manda consultar está distribuyendo malware.**
   JFrog publicó el 2026-12-21 la campaña LeaderboardCoup
   (`https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/`):
   unas 9.100 skills atribuidas a la campaña en `skills.sh`, con nombres copiados de skills
   conocidas, y una skill con el malware confirmado calificada `Safe` por los tres escáneres del
   directorio. La nota de la Cloud Security Alliance de 2026-06-24 recoge 1.184 skills maliciosas en
   ClawHub que distribuyen un ladrón de credenciales para macOS. El framework nombra `skills.sh` en
   cuatro archivos vivos de norma o plantilla
   (`rg -l "skills\.sh" claude/settings.hooks.json rules/skills_and_integrations.md agents/skill_architect.md docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md`).
   La búsqueda no funciona hoy: `skills.sh` responde `308` hacia `www.skills.sh`, que el sandbox
   rechaza con `403` (medido 2026-12-22 con `curl -sS -I`).
2. **Hay skills externas sin procedencia registrada.** Diez directorios de `skills/` son externos y no
   llevan el sufijo `-3rd` que exige `rules/skills_and_integrations.md` §3. La búsqueda de los
   indicadores publicados por JFrog en `skills/`, `~/.agents/skills` y `~/.claude/skills` no dio
   coincidencias (2026-12-22); eso descarta esta campaña, no certifica el origen.
3. **La versión se firma con una clave local y un broker propio de 761 líneas**
   (`wc -l scripts/github_broker.py`). La decisión D7 de `ADR-0038` abre 062 con la publicación en
   GitHub Actions (G5). El broker también hace el push de las ramas del núcleo, y M2 de 061 midió que el
   sandbox no puede hacerlo.
4. **La aceptación de `v4.44.0` en un host dejó seis defectos** (filas 13 a 18 del apéndice 062, commit
   `706b2e6e` de `deploy-notes/061`); la fila 13 es una guía que hace imprimir un secreto.
5. **`make verify` sale `2` en la base** (2026-12-22): `detect_new_models.py --check` no puede medir
   porque la CLI instalada es `2.1.352` y `config/model_tiers.json` registra `2.1.345`.

Intake de hosts (2026-12-22): canal A sin hosts registrados y canal B con 0 issues `host-finding`
abiertos; ninguna entrada que clasificar.

Hecho al terminar: ninguna norma, plantilla ni permiso del framework envía a un directorio público de
skills; toda skill externa tiene commit de origen o no está; `v4.45.0` queda firmada y publicada por
GitHub Actions tras la aprobación del humano, y un checkout fijado en `v4.44.0` la acepta; el broker
ya no firma tags ni publica versiones; `make verify` sale `0`.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Alcance: bloque S (skills externas), bloque G (G5, broker y defectos de acceso a GitHub: filas 1, 6, 7, 8, 13 a 18) y bloque C (filas 9 a 12). Orden de los siguientes sprints (humano 2026-12-22): 063 = política U1-U7 (fila 2), limpieza ejecutada de `agents.md` con un control de tamaño en `make verify`, análisis de Claude Code, Codex y Cursor, y decisión sobre el plugin; 064 = implementación, Codex y después Cursor; 065 = filas 3 a 5 y el resto del apéndice 063 (KI y grafo) | Las 18 filas en un sprint: las filas 2 a 5 son decisiones de diseño sin dependencia con G5. U1-U7 después de la portabilidad: es su marco (`docs/plans/061_PHASE1_DEBATE.md`). Limpiar `agents.md` en 062: habría que repetirlo al fijar U7 | `rg -n -e "Sprint 064, proposed" -e "Sprint 065, proposed" docs/roadmaps/core/pipeline/021-030-program-queue.md` → exit 0 con las dos líneas al cierre |
| D2 | Orden: S, G, C (humano 2026-12-22). Dentro de G, primero la fila 13 | G5 primero, como decía el apéndice: la campaña está activa y la fila 13 expone un secreto | `rg -n "claude mcp get" docs/guides/GITHUB_ACCESS_GUIDE.md` → solo la advertencia de G-01 al cierre |
| D3 | Se retira la búsqueda externa: fuera `skills.sh` de la plantilla, la regla, el perfil, la plantilla de asignación y el check. La escalera queda en dos peldaños: manifiesto local y creación propia | Permitir `www.skills.sh`: abre el sandbox a un directorio con malware activo; cambiar a otro directorio: mismo riesgo (ClawHub) | `rg -n "skills\.sh" claude/settings.hooks.json agents/skill_architect.md docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` → exit 1. Subconjunto declarado: `rules/skills_and_integrations.md` queda fuera porque S-04 puede nombrar `skills.sh` para prohibirlo |
| D4 | Una skill externa solo entra desde el repositorio oficial de su autor, con commit fijado y hash del árbol en `config/external_skills.json`, lectura completa de su contenido y autorización humana. Popularidad, instalaciones y sellos de escáner no son evidencia. El check comprueba registro e integridad, **no** que el contenido sea benigno | Confiar en un escáner: JFrog documenta malware calificado `Safe`, y la nota de la CSA cita ataques en lenguaje natural con 0 % de detección | `python3 scripts/check_external_skills.py` → exit 0 |
| D5 | Las diez skills sin marcar se comparan con el repositorio oficial de su autor: si el árbol coincide con un commit se quedan con sufijo `-3rd` y registro; si no, se eliminan (humano 2026-12-22). Las seis que ya llevan `-3rd` se miden en la misma unidad; si una no coincide, el humano decide antes de borrarla, porque `rules/` y `config/` citan algunas. `skill-creator` (externa según `NOTICE.md`, sin sufijo) sigue esa misma regla y conserva su nombre, que citan `config/quality_audit_exclusions.json` y `config/invocation_exceptions.json`. `skills/graphify`, externa y ausente de la medida de S-11, se conserva con su nombre: su único archivo es idéntico al del autor (humano 2026-12-23, S-29 y S-34) | Eliminar las diez sin mirar: su uso en hosts no está medido; marcar sin verificar: no resuelve la procedencia | `rg -c "^\| skill " docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` → una fila por skill externa |
| D6 | Se elimina `skills/autoskills-3rd`: buscador del mismo arsenal externo, sin `node_modules` instalado y con 0 usos en `docs/audits/CAPABILITY_EVALUATION_REPORT-060.md` | Conservarlo: deja una segunda vía a lo que D3 cierra | `test -d skills/autoskills-3rd` → exit 1 |
| D7 | La versión se firma y publica en `.github/workflows/release.yml` (`workflow_dispatch` sin inputs), en el environment `release`: despliegue solo desde `main` y revisor obligatorio, el humano. El humano lo lanza, con `gh workflow run release.yml --ref main` en su terminal o con el botón de la web, y lo aprueba en la web (re-plan humano 2026-12-22). El tag lo sube una deploy key con escritura cuya parte privada es otro secreto de ese environment y que es el único actor de bypass de `version-tags-create` | Lanzamiento por el agente: exige registrar otro servidor y otra App con `Actions: write` en el núcleo para ahorrar un paso de una publicación que el humano aprueba de todas formas. GitHub Actions como actor de bypass: cualquier workflow de una rama `ai-sprint/*` con `contents: write` podría crear un tag `v*`, y un tag superior sin firma hace que `sync_agents_pin.py` salga `2` en cada host. Una App dedicada: más pasos humanos para el mismo alcance | `RELEASE_MEASUREMENT.md` filas A1 y A2 `PASS` |
| D8 | Firma la clave actual: el humano copia la privada al secreto del environment con un comando en su terminal, y borra la copia local solo después de que `v4.45.0` verifique (humano 2026-12-22). El agente no lee la clave directamente en ningún paso (`RA-09`); el código que la recibe es solo `release.yml`, y D11 deja su fusión al humano | Clave nueva: un host en `v4.44.0` rechaza un tag firmado con una clave que su `config/allowed_signers` no contiene, y G5 no se cerraría en 062 | `git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.45.0` → exit 0 en el despliegue |
| D9 | Ningún dato que controle el agente llega como código al job que tiene las claves (re-plan humano 2026-12-22, `RV-62-16`). (1) `release.yml` no declara inputs ni outputs entre jobs. (2) `scripts/release_preflight.py`, con test, corre en un job previo sin environment ni secretos y solo pasa o falla: primera sección `## [X.Y.Z]` de `CHANGELOG.md`, commit igual a la punta de `main`, tag inexistente. (3) El job que firma obtiene la versión de esa misma sección, exige el formato `X.Y.Z` completo y firma `github.sha`. Sus pasos están escritos en `release.yml`: sin `${{ }}` dentro de `run:` (los valores entran por `env:` y se usan entre comillas), sin intérpretes que carguen archivos del checkout, y con `actions/checkout` fijada por SHA y `persist-credentials: false` como única acción. El cuerpo de la Release y `config/allowed_signers` se leen como archivos de datos. (4) `tests/test_release_workflow.py` compara el archivo completo con una copia revisada. El test avisa de un cambio; la barrera es la fusión humana de D11 | Pasar la versión como input o como output del preflight: el agente controla los dos. Prohibir en el test cada construcción peligrosa: tres rondas de auditoría encontraron un camino distinto cada una | `venv_skillopt/bin/python -m pytest -q tests/test_release_preflight.py tests/test_release_workflow.py` → exit 0 |
| D10 | El broker conserva `push_branch`, `open_pr`, `pr_status`, `merge_pr` y `dependabot_alert`, y pierde `push_tag` y `create_release` (re-plan humano 2026-12-22, que sustituye la reducción a `push_branch`). El MCP oficial sigue siendo la vía de los hosts. **Coste declarado**: la clave privada de la App sigue en la máquina | Pasar PR, estado y merge del núcleo al MCP: exige una App nueva o ampliar a este repositorio la App de un host, con su secreto y su registro, y la clave del broker seguiría en la máquina porque el push la necesita. Retirar el broker entero: cada push del núcleo sería un paso humano, porque M2 falló | `venv_skillopt/bin/python -m pytest -q tests/test_github_broker.py` → exit 0 |
| D11 | El humano fusiona en la web todo PR que cambie `.github/workflows/`, incluido el de 062, y así el agente no lleva a `main` el código que recibe las claves (opción A de `RV-62-12`). Lo aplica `merge_pr` del broker: compara el `sha` del árbol `.github/workflows` en la cabeza del PR con el de la punta de `main` y se niega si difieren o si no puede leer alguno; el merge envía el `sha` de la cabeza comprobada, así que GitHub rechaza una cabeza que cambió después. Una rama atrasada respecto a un cambio de workflows en `main` también se rechaza y se actualiza antes. **Límites declarados**: la barrera es el código del broker instalado, no un permiso de GitHub, porque su App tiene `Workflows` (`ADR-0035`) para subir las ramas; empieza cuando el humano reinstala el broker (D12), así que en el PR de 062 la fusión humana es solo procedimiento; exige que ningún `git` del broker corra en el repositorio del directorio de trabajo (`H-011`, `RV-62-23`); otras credenciales del humano en la máquina no están enumeradas, y G-14 y G-19 prohíben al agente usarlas para esto | Un permiso ausente en una App nueva del MCP: barrera de GitHub, con el coste de D10. Leer la lista de archivos del PR: páginas, renombrados y un posible retraso respecto a la cabeza. Confiar en que el agente no lo fusione: es prosa | `venv_skillopt/bin/python -m pytest -q tests/test_github_broker.py` → exit 0, con un PR de workflow rechazado |
| D12 | El broker instalado en `~/.config/agents-broker/` es una copia independiente del repositorio y conserva `push_tag` y `create_release` hasta que el humano lo reinstale. Es la salida si `release.yml` falla en el despliegue: el workflow solo se puede lanzar cuando está en `main`, es decir, después del merge. Mientras siga instalada, su `merge_pr` puede fusionar cambios de workflows, porque es la versión sin el rechazo de D11: esa separación empieza cuando el humano reinstala el broker, en el mismo paso que borra la clave local tras verificar `v4.45.0` | Ensayar antes del merge: `workflow_dispatch` exige el archivo en la rama por defecto | Criterio de aborto 2 |
| D13 | Fila 6: la reescritura de historial conserva la ruta humana. Se hizo una vez (060) y una operación del broker necesitaría force-push y `Administration`, que `ADR-0025` le niega. `sync_agents_pin.py` explica el rechazo por tag reescrito y el paso para el host | Operación de un solo uso en el broker: necesita `Administration` | `venv_skillopt/bin/python -m pytest -q tests/test_sync_agents_pin.py` → exit 0 |
| D14 | Los hosts dejan de recibir lo retirado y también lo pierden al instalar: `merge_json.py` retira `skills.sh` de `sandbox.network.allowedDomains`, y el servidor remoto `github` si conserva la configuración que distribuyó el framework | Quitar solo de la plantilla: el merge solo añade, y las entradas antiguas sobreviven en cada host | `venv_skillopt/bin/python -m pytest -q tests/test_merge_json.py` → exit 0 |
| D15 | Los cuatro commits de `deploy-notes/061` (`aa94e1e2`, `8420f5d9`, `706b2e6e`, `2b59d983`) entran por `git cherry-pick` al principio de la rama, como en 060 y 061 | Reescribirlos como unidades: duplica trabajo ya hecho | `git cherry ai-sprint/062 deploy-notes/061` → ninguna línea `+` |

---

## Work

Las unidades que comparten archivo nunca van en el mismo lote paralelo (`jurisdictional_lock`):
`scripts/merge_json.py` (S-03, G-05),
`skills/manifest_skills.json` (acompañante de S-08, de S-12 a S-21 y de S-28, que van en serie),
`README.md` (acompañante de cada unidad que cambia el número de skills, scripts o archivos de `config/`:
`check_readme_counts.py` sale `0` antes de su commit), `NOTICE.md` (acompañante de S-12 a S-21 y archivo de S-31),
`hooks/on_commit.py` (S-27, S-32, S-35, S-36), `commands/graphify.md` (S-30, S-38),
`scripts/install.py` (S-25, S-40), `rules/skills_and_integrations.md` (S-04, S-34),
`scripts/install_github_mcp.py` (G-02, G-03),
`workflows/deployment_workflow.md` (G-14, G-15), `workflows/start_workflow.md` (C-01, C-10), `scripts/session_start.py` (S-39, C-12). Toda unidad de documento se cierra con
`python3 scripts/verify_references.py` y `python3 scripts/check_absolute_paths.py` en exit `0`, además
del criterio de su fila.

### Precondición

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| P-01 | `config/model_tiers.json` | modify — `catalog_snapshot.cli_version` a la CLI instalada, valores confirmados por el humano; hecho cuando `make verify` sale `0` o un fallo nuevo queda registrado como KI | low | `implementer_agent` |
| P-02 | `docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md` | create — A1: el ruleset `version-tags-create` ofrece una deploy key como actor de bypass y el repositorio no tiene otra deploy key con escritura; A2: el environment `release` admite revisor obligatorio, restricción a `main` y la autoaprobación permitida. Registra también la lectura del 2026-12-22 que motivó el re-plan: dónde está instalada cada App y con qué permisos. El archivo no recoge Client ID, secretos ni nombres de otros proyectos (`RA-15`) | high | `doc_orchestrator` |

### Bloque S — Skills externas

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| S-01 | `docs/decisions/ADR-0039-external-skill-intake.md` | create — D3 a D6; enmienda `ADR-0028` §2.4 y la fila D8 de `ADR-0024` | medium | `doc_orchestrator` |
| S-02 | `claude/settings.hooks.json` | modify — quita `skills.sh` de `sandbox.network.allowedDomains` | low | `implementer_agent` |
| S-26 | `tests/test_install.py` | modify — después de S-02 y antes de S-03: el fixture `install` fija `AGENTS_GRAPH_HOME` en un directorio de `tmp_path`, para que ningún test del archivo lea `~/.config/agents-graph` (`KI-062-03`); hecho cuando `test_no_marker_and_no_home_path_in_output` pasa con `~/.config/agents-graph/graph_first_guard.py` presente | low | `implementer_agent` |
| S-03 | `scripts/merge_json.py` | modify — `RETIRED_VALUES` retira `skills.sh` de los hosts (D14); test en `tests/test_merge_json.py` | medium | `implementer_agent` |
| S-04 | `rules/skills_and_integrations.md` | modify — escalera de dos peldaños y regla de entrada D4 | medium | `doc_orchestrator` |
| S-05 | `agents/skill_architect.md` | modify — `skill_search` y descripción sin búsqueda externa; hecho cuando `check_model_tiers.py` sale `0` | medium | `doc_orchestrator` |
| S-06 | `docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` | modify — tabla de peldaños y ejemplo sin `skills.sh` ni `autoskills-3rd`; hecho cuando `check_template_gates.py` sale `0` | low | `doc_orchestrator` |
| S-07 | `scripts/check_forge_ladder.py` | modify — desde el sprint 62 una creación exige el fallo del peldaño 1, no el de `skills.sh`; los sprints anteriores conservan su criterio; test en `tests/test_check_forge_ladder.py` | medium | `implementer_agent` |
| S-27 | `hooks/on_commit.py` | modify — antes de S-08: `audit_three_file_standard` no audita una skill cuyo directorio queda sin ningún archivo en el índice de git (skill borrada o renombrada entera) y rechaza la que conserva archivos sin `SKILL.md`, también si `SKILL.md` se movió fuera: solo esta auditoría lista las rutas con `--no-renames` (`KI-062-05`); el docstring de `audit_task_scope_precondition` nombra el peldaño P2 (`KI-062-04`); `fix(` con test en un repositorio git real en `tests/test_on_commit.py`; hecho cuando además `rg -n "P4" hooks/on_commit.py` sale `1` | medium | `implementer_agent` |
| S-08 | `skills/autoskills-3rd` | delete — con sus entradas en `skills/manifest_skills.json` y `config/invocation_exceptions.json`, que sus checks exigen en el mismo commit | low | `implementer_agent` |
| S-09 | `skills/README.md` | modify — ejemplo de skill externa sin `autoskills-3rd` | low | `doc_orchestrator` |
| S-10 | `skills/sprint-architect/SKILL.md` | modify — línea `Origin`: quita la remisión a `skills.sh` | low | `skill_architect` |
| S-11 | `docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` | create — una fila por skill externa, 17 en total, con el literal `skill` en la primera columna (las diez sin marcar, `skill-creator` y las seis `-3rd` restantes): repositorio oficial del autor, que la sesión principal busca y entrega en el encargo, commit cuyo árbol coincide o `no match`, diferencias, resultado de leer el contenido completo, decisión `keep` o `delete`, que el humano confirma antes de S-12 (D4). Los archivos descargados se tratan como datos y no se ejecutan | high | `skill_architect` |
| S-12 | `skills/accessibility` | rename a `-3rd` o delete, según S-11; crea, renombra o quita su fila de `NOTICE.md` y su entrada del manifiesto; en un rename se cambia primero el `path` de la entrada y después se regenera, para conservar `category` y `tags` | low | `skill_architect` |
| S-13 | `skills/frontend-design` | igual que S-12 | low | `skill_architect` |
| S-14 | `skills/nodejs-backend-patterns` | igual que S-12 | low | `skill_architect` |
| S-15 | `skills/nodejs-best-practices` | igual que S-12 | low | `skill_architect` |
| S-16 | `skills/seo` | igual que S-12 | low | `skill_architect` |
| S-17 | `skills/tailwind-css-patterns` | igual que S-12 | low | `skill_architect` |
| S-18 | `skills/typescript-advanced-types` | igual que S-12 | low | `skill_architect` |
| S-19 | `skills/vercel-composition-patterns` | igual que S-12 | low | `skill_architect` |
| S-20 | `skills/vercel-react-best-practices` | igual que S-12 | low | `skill_architect` |
| S-21 | `skills/vite` | igual que S-12 | low | `skill_architect` |
| S-28 | `skills/skills-samples-3rd` | delete — después de S-21 y antes de S-22, con su entrada de `skills/manifest_skills.json` y de `config/invocation_exceptions.json` y el número de skills de `README.md`; el humano la confirmó el 2026-12-22 al aceptar la tabla de S-11; hecho cuando `test -d skills/skills-samples-3rd` sale `1` | low | `skill_architect` |
| S-29 | `docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` | modify — fila 18, `skills/graphify`: repositorio `safishamsi/graphify` (el paquete instalado lo nombra `Graphify-Labs/graphify`), sin árbol coincidente, porque el autor guarda el archivo como `graphify/skill.md`; su único archivo es idéntico (blob `c3e39b3f`) en el commit `461e346f` (2026-05-23); hash del árbol local, licencia MIT de ese commit, resultado de la lectura completa y sus consumidores. Corrige además la fila de `aggregate_benchmark.py`: el modo es `755` en los dos lados. Hecho cuando el check de D5 da 18 | low | `skill_architect` |
| S-30 | `commands/graphify.md` | modify — el comando sustituye el Step 1 y el `Interpreter guard` de la skill: usa solo el intérprete de `venv_skillopt` (forma del núcleo y forma del host) y lo escribe en `graphify-out/.graphify_python`; si `import graphify` falla, se detiene y remite a `pip_setup` de `workflows/start_workflow.md`. Prohíbe toda instalación que la skill pida (`uv tool`, y `pip install` con o sin `--break-system-packages`, también los extras `[gemini]` y `[video]`), `graphify hook install` y `graphify claude install`; todo `graphify <cmd>` se ejecuta con `-m graphify` (`rules/graphify.md`). El archivo de la skill no se edita. La vía directa a la skill la cierra S-25. Hecho cuando `rg -c` da al menos 1 en `commands/graphify.md` para cada texto: `venv_skillopt/bin/python`, `pip_setup`, `uv tool`, `pip install`, `hook install`, `claude install`, `Interpreter guard` | low | `doc_orchestrator` |
| S-31 | `NOTICE.md` | modify — después de S-29 (`KI-062-11`): fila de `skills/graphify/`; la línea 3 deja de afirmar que cada skill lleva su licencia dentro; la fila de `skill-creator` declara que el framework modificó archivos; una sección con el texto MIT completo y la línea de copyright literal de siete repositorios, que la sesión principal entrega: `addyosmani/web-quality-skills`, `wshobson/agents`, `giuseppe-trisciuoglio/developer-kit`, `antfu/skills`, `affaan-m/ECC`, `safishamsi/graphify` y `vitejs/vite`. Para `vintasoftware/django-ai-plugins` y `vercel-labs/agent-skills` declara que no hay archivo de licencia y no inventa la línea. Hecho cuando, sobre `NOTICE.md`, `rg -c "^Copyright \(c\)"` da 7, `rg -c "Permission is hereby granted"` y `rg -c "THE SOFTWARE IS PROVIDED"` dan 1, `rg -c "^\| .skills/graphify/"` da 1, `rg -c "^\| .skills/skill-creator/.*modified"` da 1 y `rg -c "Each carries its own license"` sale `1` | low | `doc_orchestrator` |
| S-34 | `rules/skills_and_integrations.md` | modify — después de S-29: la regla del sufijo `-3rd` (sección 3) nombra sus dos excepciones, `skills/skill-creator` y `skills/graphify`, externas que conservan su nombre porque lo citan comandos, reglas, configuración o tests, y exige que estén en `config/external_skills.json`. `ADR-0039` no se edita: está aceptado y su sección 2.2, que es la regla de entrada, no cambia. Hecho cuando `rg -c "skill-creator.*graphify" rules/skills_and_integrations.md` da 1 | low | `doc_orchestrator` |
| S-32 | `hooks/on_commit.py` | modify — (1) `_audit_skill_structure` juzga el índice de git y no el disco, tanto la presencia de los archivos como el frontmatter de `SKILL.md`, y sigue dentro del índice el enlace simbólico de `skills/django-expert-3rd/SKILL.md` (`KI-062-07`); (2) si `git diff --cached` falla, `hooks/on_commit.py` rechaza con exit `2` y `hooks/on_commit_msg.py` con exit distinto de `0`: hoy pasan la auditoría de skills y la de secretos (`KI-062-08`); `fix(` con tests en un repositorio git real en `tests/test_on_commit.py` | medium | `implementer_agent` |
| S-33 | `config/quality_audit_exclusions.json` | modify — las diez entradas y `_doc` pasan al commit `2c7ec5e78b8e5d43ea02e90bb8826f6b9f147b0c`, con `match` medido de nuevo contra ese commit (`KI-062-10`): cuatro idénticas (`__init__.py`, `generate_report.py`, `improve_description.py`, `utils.py`) y seis con sus diferencias. Hecho cuando `rg -n "3d595115" config/quality_audit_exclusions.json` sale `1` y `scripts/quality_audit.py` sale `0` | low | `implementer_agent` |
| S-22 | `config/external_skills.json` | create — después de S-28 a S-34, con la tabla de S-11, la fila de S-29 y la lista de directorios propios confirmadas por el humano (16 externas y 15 propias; nombres en `task_scope.md`, re-plan del 2026-12-23): por cada skill conservada, directorio, repositorio, commit y hash del árbol local, y la lista de directorios propios del framework. Una skill conservada sin coincidencia (`skill-creator` y las cinco `django-*-3rd`) lleva el commit más cercano de `SKILL_PROVENANCE.md` y una marca de copia modificada; su hash es el del árbol local, que es el que S-23 compara. `skills/graphify` lleva el commit y la ruta de S-29, sin esa marca, porque su único archivo es idéntico. Una `-3rd` existente o `skill-creator` sin coincidencia en S-11 vuelve a Phase 1 con su lista de consumidores antes de borrarse | medium | `implementer_agent` |
| S-23 | `scripts/check_external_skills.py` | create — exit `2` si un directorio de `skills/` no está registrado como externo ni declarado propio, si un directorio `-3rd` no tiene registro, si un registro no tiene directorio o si el hash difiere; llamado desde `make verify` (`Makefile` en el mismo commit, `RA-16`); test `tests/test_check_external_skills.py` | medium | `implementer_agent` |
| S-24 | `docs/audits/THIRD_PARTY_PROVENANCE_REGISTER.md` | modify — después de S-21: cierra cada fila abierta con el resultado de S-11 | low | `doc_orchestrator` |
| S-25 | `scripts/install.py` | modify — después de S-21 y de S-30: quita del host los enlaces rotos de `.claude/skills` que apuntan a `.agents/skills`; deja de enlazar `skills/graphify` y quita del host el enlace que ya exista, porque la skill suelta instala paquetes sin leer las prohibiciones de S-30; `/agents:graphify` la lee por su ruta y sigue igual. Donde instala copias, nombra las de una lista `RETIRED_SKILLS`, con `graphify` incluida, para que el humano las borre y no borra ninguna; tests en `tests/test_install.py`; `tests/test_installer.sh` comprueba el enlace de otra skill y la ausencia del de `graphify`; `README.md` nombra la excepción | medium | `implementer_agent` |
| S-35 | `hooks/on_commit.py` | modify — el hook rechaza con exit `2` lo que hoy deja pasar sin mirar: (1) `_scan_file_for_secrets` si `git show` falla (`KI-062-12`); no son fallo una ruta borrada, que ya no está en el índice, un submódulo (modo `160000`) ni una ruta en conflicto (sin entrada en el stage 0), porque `git show` sale `128` en los tres: el hook bloquearía cada borrado, cada cambio de pin de un host y cada `git add <ruta> && git commit` que resuelve un merge, que `PreToolUse` juzga antes del `git add`; git no confirma un índice en conflicto y el hook nativo escanea el contenido resuelto; (2) un archivo que no es UTF-8 se escanea sustituyendo los bytes no válidos en lugar de saltarse (UTF-16 queda fuera y se declara en el docstring); (3) `newly_added_dependencies` si `git diff` falla (`KI-062-13`), y ese `git diff` lleva `--no-color --no-ext-diff --no-textconv`, porque con `color.ui=always` o un diff externo la función devuelve hoy un conjunto vacío; (4) una excepción no prevista dentro de `main()` sale `2` y no `1`, que en `PreToolUse` solo avisa (`RA-11`); un fallo al importar el módulo queda fuera, y un fallo de `mirror_active_state`, que corre después de las auditorías, se registra y no bloquea. El docstring de `hooks/on_commit_msg.py` nombra la segunda causa de su exit `2`. `fix(` con tests en un repositorio git real en `tests/test_on_commit.py`, incluidos el borrado, el submódulo y el conflicto admitidos y `color.ui=always` | medium | `implementer_agent` |
| S-36 | `hooks/on_commit.py` | modify — después de S-35 (`KI-062-15`): reconoce `git commit` y `git push` con opciones globales entre `git` y el subcomando, como `git -c k=v commit` o `git --no-pager push`. `main()` y `is_blocked_push` usan el mismo reconocimiento, también con un valor entre comillas que contiene espacios (`-c user.name="A B"`). `is_blocked_push` rechaza además todo refspec cuyo destino es `main` o `master`: `HEAD:main`, `<rama>:main`, `refs/heads/main`, `+main`, y con opciones que llevan valor (`-o x`); hoy solo reconoce `main` a secas (`RV-62-67`). Subconjunto declarado en el docstring: para el commit quedan fuera `-C`, `--git-dir` y `--work-tree`, que nombran otro repositorio cuyo índice este hook no lee; para los dos, los alias de git y los comandos construidos con variables; para el push, el que no nombra destino (`git push` a secas, `--all`, `--mirror`). Donde está instalado, el hook nativo de git cubre esos commits. `fix(` con test en `tests/test_on_commit.py` | medium | `implementer_agent` |
| S-37 | `hooks/telemetry.py` | modify — `log_error` crea su directorio y su archivo dentro del `try`, y ese `try` captura toda `Exception` (`agents.md` §1 `exception_handling`): un fallo del registro se imprime y no cambia el exit del hook que lo llama (`KI-062-14`). `fix(` con test en `tests/test_telemetry.py`, nuevo | low | `implementer_agent` |
| S-41 | `scripts/graph_query.py` | modify — antes de S-38 (`RV-62-68`): sin `--root`, en un host lee el grafo del proyecto (`<host>/graphify-out/`), que es el que construye `/agents:graphify`, y no el de `.agents`; en el núcleo no cambia. El modo lo decide `_mode.is_nucleus`, importado solo en `main()` cuando falta `--root` y dentro del `try` que da exit `2`, porque la copia instalada en `~/.config/agents-graph` no lleva `_mode.py`. Así vale la forma de host que ya escriben `rules/graphify.md` y los perfiles, y `graph_first_guard.py` la reconoce sin cambios. `graph_mcp.py` y `graph_battery.py` conservan su raíz, que en un host es `.agents` (`KI-062-21`). `fix(` con test en `tests/test_graph_query.py` | medium | `implementer_agent` |
| S-38 | `commands/graphify.md` | modify — (1) la tabla `Invocation form` sustituye `$(cat graphify-out/.graphify_python)` por `"$PY" -I`, entre comillas (`KI-062-16`); (2) después de S-41, una sección `Questions` sustituye la vía rápida de la skill y su subcomando `query`: las preguntas sobre el código se responden con `scripts/graph_query.py` (forma del núcleo y del host) y no se usan consultas en lenguaje natural, como ya manda `rules/graphify.md` (`KI-062-17`); para un corpus que no es código, la sección remite a `graphify-out/GRAPH_REPORT.md` y a `graphify-out/wiki/index.md` si existe. Ni la skill ni la regla se editan. Hecho cuando `rg -c` da al menos 1 en `commands/graphify.md` para cada texto: `graph_query.py`, `Natural-language`, y `rg -c '^\|.*cat graphify-out/\.graphify_python\)' commands/graphify.md` da al menos 1 (hoy: exit `1`, sin coincidencias) | low | `doc_orchestrator` |
| S-39 | `scripts/session_start.py` | modify — en un host, `_bridge_triage` ejecuta `install.py` cuando el lock del bridge no registra el commit actual de `.agents`, también con el mirror intacto, solo para `claude` (`KI-062-18`); `cursor` sigue refrescando solo el lock, porque instalar sin `--profile-path` borra las reglas y los agentes del perfil del host (`RV-62-75`, `KI-062-20`); el lock lo escribe solo una instalación que termina bien. Con el mirror intacto, una instalación que falla por cualquier causa (permiso denegado, o `EXCLUSION_REFUSED` por una entrada `excludedCommands` del host) deja un aviso con la causa y el boot sale `0`; la siguiente sesión lo reintenta. Con el mirror de `claude` incompleto no cambia nada. Antes de toda instalación de `cursor` que el boot lance en un host, con el mirror incompleto o divergente (`RV-62-80`, humano 2026-12-23; `RV-62-83`), comprueba qué borraría: no instala si `.cursor/commands`, `.cursor/rules` o `.cursor/agents` contienen un archivo que la instalación sin perfil borraría, es decir, un `.md` de `commands` o `agents` o un `.mdc` de `rules`, directamente en ese directorio, con un nombre fuera del conjunto esperado del framework: deja un aviso que nombra esos archivos y el comando `python3 .agents/scripts/install.py --target cursor`, con `--profile-path <ruta>` si el host usa un perfil, advierte que el comando borra cada archivo nombrado que el perfil no aporte (`RV-62-84`) y sobrescribe `.cursor/mcp.json` (`KI-062-22`), y sale `0`; sin archivos así, instala como hoy. Una copia de un archivo que el framework retiró también da el aviso; un archivo del perfil con el mismo nombre que uno del framework no se detecta; en un host con un perfil que aporta reglas o agentes y un `commands/` propio el aviso se repite en cada boot, aunque se ejecute el comando, hasta que se cierre `KI-062-20`. En el núcleo no cambia nada, para los dos targets. `fix(` con test en `tests/test_session_start.py`, incluidos el rechazo por exclusión y un host con una regla y un agente de perfil que siguen en `.cursor` después del boot, con el mirror incompleto y con el mirror completo y un directorio `commands/` propio del host. El boot que sube un host a `v4.45.0` ejecuta todavía el código anterior: el paso manual va en `CHANGELOG.md` (`## Documentary impact`). La fila `bridge_check` de `workflows/start_workflow.md` la corrige C-01 | medium | `implementer_agent` |
| S-40 | `scripts/install.py` | modify — después de S-39: `install_host_claude_bridge` enlaza solo los directorios de `skills/` que contienen `SKILL.md`, y `_is_retired_link` retira también el enlace del instalador cuyo destino existe sin `SKILL.md` (`KI-062-19`); el directorio sobrante dentro de `.agents` no se borra. `fix(` con test en `tests/test_install.py` | low | `implementer_agent` |

### Bloque G — Publicación firmada, broker y acceso a GitHub

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| G-01 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify — filas 13 y 18: `claude mcp list` en lugar de `claude mcp get github`, con la advertencia de que `get` imprime el secreto; fila de `CERTIFICATE_VERIFY_FAILED` con ramas por sistema operativo | medium | `doc_orchestrator` |
| G-02 | `scripts/install_github_mcp.py` | modify — fila 14: escribe en un temporal del mismo directorio y renombra; `fix(` con test en `tests/test_install_github_mcp.py` | medium | `implementer_agent` |
| G-03 | `scripts/install_github_mcp.py` | modify — fila 15: detecta un registro `github` existente e imprime el comando de retirada; `fix(` con test en el mismo archivo de tests | low | `implementer_agent` |
| G-04 | `claude/mcp.json` | modify — fila 16: quita el servidor remoto `github`; test en `tests/test_mcp_template.py`. Consecuencia conocida: `scripts/cursor_adapter.py` genera el MCP de Cursor desde esta plantilla, así que Cursor queda sin servidor de GitHub hasta que 063 decida su registro | medium | `implementer_agent` |
| G-05 | `scripts/merge_json.py` | modify — retira de los hosts el servidor remoto `github` por su `url` (D14), que `_retire_mcp_servers` hoy no compara; un host que cambió la entrada la conserva; test en `tests/test_merge_json.py` | medium | `implementer_agent` |
| G-06 | `docs/architecture/RELEASE_BLUEPRINT.md` | create — blueprint del módulo antes del código, desde `docs/standards/templates/BLUEPRINT_TEMPLATE.md` | low | `doc_orchestrator` |
| G-07 | `docs/decisions/ADR-0040-release-in-actions.md` | create — D7 a D13; enmienda `ADR-0025` (también D2: registro con ámbito local en el núcleo), `ADR-0035`, `ADR-0037`, `ADR-0038` D6 y D7, retira de `ADR-0038` D14 el registro en el núcleo, y enmienda el comando de listado de `ADR-0036` (fila 7) | high | `doc_orchestrator` |
| G-08 | `scripts/release_preflight.py` | create — condiciones de D9 (2), sin outputs; `invoked_by: .github/workflows/release.yml`; test `tests/test_release_preflight.py` | medium | `implementer_agent` |
| G-09 | `.github/workflows/release.yml` | create — `workflow_dispatch`, environment `release`, `contents: write` solo en el job que firma, acciones fijadas por SHA; job de preflight sin secretos y job de firma según D9 (1) y (3): tag anotado `vX.Y.Z` y firmado, `verify-tag`, push sin force y, en un paso posterior, Release de ese tag ya existente en el remoto, con nombre `vX.Y.Z`, sin marca de prerelease y con el texto completo de la sección `## [X.Y.Z]` de `CHANGELOG.md` como cuerpo (las condiciones de los pasos `release_tagging` y `github_release` actuales); el push del tag usa la deploy key con la clave de host de GitHub fijada; las dos claves se escriben en archivos temporales `600` y se borran siempre; test `tests/test_release_workflow.py`: igualdad del archivo completo con la copia revisada, que vive en ese mismo archivo de test; y ejecución con `bash` de los pasos que obtienen la versión y el cuerpo, leídos del YAML, sobre archivos `CHANGELOG.md` temporales. Con una versión sellada devuelven exactamente esa versión y el texto de su sección, sin el de la siguiente; con un encabezado que no cumple `X.Y.Z`, un valor de varias líneas, ninguna versión o una sección vacía salen distinto de `0`. El resto de los pasos no se ejecuta antes del despliegue | high | `implementer_agent` |
| G-11 | `scripts/github_broker.py` | modify — elimina `push_tag` y `create_release` con sus tests (cierra la fila 8) y añade a `merge_pr` el rechazo de D11 y el `sha` de la cabeza; tests en `tests/test_github_broker.py`: árbol distinto o ilegible rechazado sin llamar al merge, árbol igual fusionado con el `sha` comprobado. Requiere `H-011` en la rama (`RV-62-23`, `RV-62-36`): elimina `push_tag` también de los casos parametrizados y `test_push_tag_runs_nothing_of_the_repository`; conserva `test_push_branch_runs_nothing_of_the_repository` y `test_every_git_child_has_an_isolated_environment` | high | `implementer_agent` |
| G-12 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | modify — cinco operaciones, el rechazo de D11 y el ámbito local del registro; hecho cuando `rg -n "push_tag" docs/architecture/GITHUB_BROKER_BLUEPRINT.md` solo da líneas que declaran su retirada | low | `doc_orchestrator` |
| G-14 | `workflows/deployment_workflow.md` | modify — núcleo: push, PR, estado y merge por el broker, como hoy, salvo el PR que cambia `.github/workflows/`, que fusiona el humano en la web con merge commit (D11, `RA-08`); `release_tagging` y `github_release` pasan a un paso en el que el humano lanza `release.yml` y lo aprueba, y el agente verifica el tag después de `git fetch --tags origin`, también en la salida de D12; `broker_precondition` exige las cuatro herramientas `push_branch`, `open_pr`, `pr_status` y `merge_pr`, y `push_tag` y `create_release` solo en la salida de D12; PROHIBIDO al agente, con cualquier herramienta y en cualquier sesión, fusionar un PR que cambie `.github/workflows/`, lanzar `release.yml` y aprobar su despliegue; si el tag sube y la Release falla, el humano la crea en la web desde ese tag, con la misma sección de `CHANGELOG.md` como cuerpo; un check fallido en el núcleo se diagnostica sin credenciales (KI-062-25, humano 2026-12-23): el agente lee con la API pública qué job y qué paso fallaron, ejecuta en local el comando de ese paso y, si no se reproduce, el humano ejecuta `gh run view <run-id> --log-failed` y pega la salida; salida de D12; la nota final del archivo dice qué vía firma y publica; hecho cuando `rg -c "release.yml" workflows/deployment_workflow.md` da 1 o más | high | `doc_orchestrator` |
| G-15 | `workflows/deployment_workflow.md` | modify — fila 7: el listado (b1) con `--paginate`, `includes_parents=false` y filtro de `main` o tags | medium | `doc_orchestrator` |
| G-16 | `workflows/repository_hardening_workflow.md` | modify — pasos humanos del environment, con la opción que impide la autoaprobación desactivada porque quien lanza y quien aprueba son la misma cuenta, y con el salto de la aprobación por administradores desactivado (KI-062-26, humano 2026-12-24; a quien adopte el framework se le recomienda, sin obligar), los dos secretos, la generación de la deploy key en `~/.config/agents-broker/keys/`, que el sandbox no lee, y el borrado de sus dos archivos locales tras subirla, comprobado con `test ! -e`, la deploy key como actor de bypass y la retirada de la App del broker como actor tras verificar `v4.45.0`; paso que lista de nuevo las deploy keys, porque el actor `DeployKey` admite cualquiera del repositorio; añade al párrafo de `merge_pr` (`KI-059-24`) el rechazo de D11 y llama al check con la opción de G-23 | medium | `doc_orchestrator` |
| G-17 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify — las cinco operaciones de D10; la sección 3.3 (clave de firma) vale solo hasta verificar `v4.45.0`; registro con ámbito local en el núcleo (fila 17), con `claude mcp add --scope local` ejecutado desde la raíz del checkout del núcleo y nunca desde el clon temporal de la sección 3.5 (`H-011`), precedido de `claude mcp remove agents-broker -s user`, que el humano ejecuta en el paso de reinstalación de D12; las filas de la tabla de problemas que nombran el ámbito `user` pasan a `local`; borrado de la clave de firma local y reinstalación del broker en el mismo paso, tras verificar `v4.45.0` (D8, D12); hecho cuando `rg -c -e "--scope local" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` da 1 o más y sobre el mismo archivo `rg -c "claude mcp remove agents-broker -s user"` da 1 y `rg -c "claude mcp remove agents-broker -s local"` da 1 o más, y `rg -n -e "--scope user agents-broker" -e "with .--scope user"` no imprime nada y sale `1` | medium | `doc_orchestrator` |
| G-18 | `agents/devops_agent.md` | modify — operaciones del núcleo según D10; hecho cuando `rg -c "release.yml" agents/devops_agent.md` da 1 o más y `check_model_tiers.py` sale `0` | low | `doc_orchestrator` |
| G-19 | `rules/project_topology.md` | modify — fila de `gh`: operaciones del broker según D10, rechazo de D11 y la misma prohibición de G-14; quita "until Sprint 062"; hecho cuando `rg -n "until Sprint 062" rules/project_topology.md` sale `1` | medium | `doc_orchestrator` |
| G-21 | `scripts/sync_agents_pin.py` | modify — fila 6: mensaje propio cuando el fetch se rechaza porque un tag cambió, con el paso para el host; `fix(` con test en `tests/test_sync_agents_pin.py` | medium | `implementer_agent` |
| G-23 | `scripts/check_github_posture.py` | modify — antes de G-16: exige `bypass_actors` vacío en todos los rulesets y por eso rechaza `version-tags-create`, que Phase 8 crea con un actor. Una opción repetible nombra cada actor admitido (`Integration` con su `actor_id`, o `DeployKey`): el ruleset de tags cuya única regla es `creation` pasa solo si sus actores son exactamente los nombrados; sin la opción no cambia nada; `fix(` con test en `tests/test_check_github_posture.py` | medium | `implementer_agent` |
| G-24 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | modify — quita "until Sprint 062" y describe la vía del núcleo según D10 y D11; las dos filas que dicen que el check sale `2` con `bypass_actors` no vacío recogen la opción de G-23 | low | `doc_orchestrator` |

### Bloque C — Textos y checks

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| C-01 | `workflows/start_workflow.md` | modify — fila 9: `drift_check` según el merge commit; `bridge_check` según S-39: en un host, un lock atrasado del target `claude` ejecuta la instalación, y un mirror de `cursor` incompleto o divergente con archivos ajenos al framework da un aviso y no instala | low | `doc_orchestrator` |
| C-02 | `scripts/detect_drift.py` | modify — fila 9: docstrings y mensaje | low | `implementer_agent` |
| C-03 | `scripts/session_state.py` | modify — fila 9: comentarios, docstring y ayuda | low | `implementer_agent` |
| C-04 | `scripts/branch_sovereignty.py` | modify — fila 9: docstring y ayuda; conserva el código que reconoce ramas antiguas fusionadas con squash | low | `implementer_agent` |
| C-05 | `scripts/check_gate_log.py` | modify — fila 10: rondas consecutivas por gate desde 1, también si una fila está dentro de un comentario HTML; `fix(` con test en `tests/test_check_gate_log.py` | medium | `implementer_agent` |
| C-06 | `scripts/check_role_artifact.py` | modify — fila 10: el mismo criterio; `fix(` con test en `tests/test_check_role_artifact.py` | medium | `implementer_agent` |
| C-07 | `workflows/pipeline_workflow.md` | modify — fila 11: convención de ids de remediación en Phase 7; fila 4.2: el `Forge check` rechaza una creación declarada sin el fallo registrado que exige su sprint, el del peldaño 1 desde el 62 y el de `skills.sh` en los anteriores (`KI-062-04`); hecho cuando `rg -n "No skill was forged" workflows/pipeline_workflow.md` sale `1` | low | `doc_orchestrator` |
| C-08 | `scripts/unit_cost.py` | modify — fila 12: `UnitCostError` cuando ninguna unidad se resuelve; `fix(` con test en `tests/test_unit_cost.py` | low | `implementer_agent` |
| C-09 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — estado medido del apéndice 062, con la retirada del broker de la fila 1 registrada como descartada (humano 2026-12-22); apéndices 063, 064 y 065 con el orden de D1, con `KI-062-20` y `KI-062-22` en el 064 y `KI-062-21`, `KI-062-23` y `KI-062-24` en el 065 (los dos últimos, humano 2026-12-23); la fila de `agents.md` recoge su tamaño medido (20155 bytes con `wc -c agents.md` el 2026-12-22, objetivo de 059: 20000) y las filas propias de una herramienta (`RA-09`, `RA-18`, `RA-19`) | low | `orchestrator` |
| C-10 | `workflows/start_workflow.md` | modify — corrige los textos que no coinciden con el código (`KI-062-29`): la fila 1 de `Operator path` nombra las llamadas de red del boot en lugar de `No network`: `git fetch --tags`, las llamadas a `gh`, el sondeo de dominios, la consulta de avisos de dependencias y, si cambió la versión del CLI, `verify_sandbox_cli.py`; la fila 2 manda a `/agents:reconcile` solo el exit `2` de drift y dice qué hacer con el de un claim rechazado, una parada del pin y un fallo del bridge; la fila `lightweight_sync` recoge la comprobación de firma antes del checkout (sin firma válida, exit `2` y el pin no se mueve), el tag que `origin` movió (conserva el pin y muestra el fetch forzado para el humano), que en el núcleo el script no hace nada y que remite a `.agents/CHANGELOG.md` sin imprimirlo, y su frase final sustituye `until clean` por la condición de cada causa (árbol sucio, firma, checkout o init del submódulo); hecho cuando salen `1` sobre `workflows/start_workflow.md` `rg -n "No network"`, `rg -n "On exit .2., run ./agents:reconcile. before handoff"`, `rg -n "stop Phase 2 until clean"`, `rg -n "Nucleus: no-op when"` y `rg -n "Prints .\.agents/CHANGELOG"`, y sale `0` un `rg -n` por cada frase: `domain probe`, `dependency advisor`, `verify_sandbox_cli.py`, `refused claim`, `pin stop`, `bridge failure`, `signature`, `submodule init` y `fetch --tags --force`. Los `rg` cubren solo una parte de los textos exigidos y no prueban que sean ciertos. Antes del commit, la sesión principal lee el diff contra `run_boot`, `build_briefing` y `scripts/sync_agents_pin.py` y comprueba todos los textos de esta fila, también los que ningún `rg` cubre: `git fetch --tags` y las llamadas a `gh` en la fila 1, `/agents:reconcile` solo para el drift en la fila 2, y en `lightweight_sync` que en el núcleo el script no hace nada, la remisión a `.agents/CHANGELOG.md` y el árbol sucio y el checkout como causas | low | `doc_orchestrator` |
| C-11 | `commands/start.md` | modify — el paso 1 manda a `/agents:reconcile` todo exit `2` del boot (`KI-062-29`): lo limita al de drift y remite a la fila 2 de `Operator path` de `workflows/start_workflow.md` para los demás; después de C-10; hecho cuando `rg -n "On exit .2., run ./agents:reconcile. before Planning" commands/start.md` sale `1`, y salen `0` `rg -n "drift exit .2." commands/start.md`, `rg -n "Operator path" commands/start.md` y `verify_commands.py` | low | `doc_orchestrator` |
| C-12 | `scripts/session_start.py` | modify — docstring del módulo y mensaje de la parada del pin (`KI-062-29`): quita `No network`, que es falso porque el briefing sondea dominios, y completa los motivos del exit `2` con la parada del pin y con el fallo de `git rev-parse HEAD` al refrescar el lock del bridge (un permiso denegado no para el boot); el mensaje `stop until clean` de `run_boot` deja de dar el árbol sucio como única causa (RV-62-90); `fix(` con test del mensaje en `tests/test_session_start.py`; hecho cuando salen `1` sobre `scripts/session_start.py` `rg -n "No network"` y `rg -n "stop until clean"`, salen `0` `rg -n "pin sync stop"` y `rg -n "bridge lock refresh failure"`, que nombran los dos motivos en `Exit codes`, y `tests/test_session_start.py` pasa con el test del mensaje, que `check_fix_reproduces.py` confirma en el padre | low | `implementer_agent` |

---

## Dependencies

| Package | Version | Why the standard library and the existing dependencies do not suffice |
| :--- | :--- | :--- |
| None | n/a | El sprint no añade paquetes. `release.yml` usa `actions/checkout` y `actions/setup-python`, ya fijadas por SHA en `ci.yml`, y las herramientas `git`, `ssh-keygen` y `gh` del runner |

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| `scripts/check_external_skills.py` | script | `Makefile` `verify` |
| `scripts/release_preflight.py` | script | `.github/workflows/release.yml` |
| `.github/workflows/release.yml` | workflow de Actions con aprobación humana | `workflows/deployment_workflow.md` |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 75 | Filas de las tablas Work: P 2, S 41, G 20, C 12 |
| Subagents dispatched | hasta 75 de ejecución, más Phases 2 a 4 y los dos gates de Phase 7 | `agent_assignment.md` puede agrupar unidades de texto del mismo asignado |
| Prior session ratio | 7.5 y 1.8 en los dos ciclos de la sesión `9345ec08`; pico 366683 tokens | `python3 scripts/session_cost.py --from-anchor --json` |

Una sesión por bloque: suspensión después de P y S, y después de G. S-33 y S-25 añaden suspensiones dentro de S; S-35 a S-41 cierran el bloque. Un ciclo de la sesión anterior
superó el límite blando de 5×, así que `task_scope.md` puede añadir puntos de suspensión dentro de G.

---

## Tests

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| `unit_cost.measure` sin unidades resueltas da `UnitCostError` (C-08) | **Yes** | `python3 -c "import sys; sys.path.insert(0,'scripts'); import unit_cost; from pathlib import Path; unit_cost.measure([], Path('.'), 'main', Path('.'))"` → exit 1, `ValueError: max() iterable argument is empty` |
| El mensaje de la parada del pin no da el árbol sucio como única causa (C-12) | **Yes** | `rg -n "stop until clean" scripts/session_start.py` → exit 0, línea 963 en la base |
| La guía no manda ejecutar `claude mcp get github` (G-01) | **Yes** | `rg -n "claude mcp get" docs/guides/GITHUB_ACCESS_GUIDE.md` → exit 0, línea 126 |
| La plantilla no distribuye el servidor remoto (G-04) | **Yes** | `rg -n "api.githubcopilot.com" claude/mcp.json` → exit 0, línea 15 |
| La plantilla no permite `skills.sh` (S-02) | **Yes** | `rg -n "skills\.sh" claude/settings.hooks.json` → exit 0, línea 100 |
| `test_no_marker_and_no_home_path_in_output` no lee la carpeta personal (S-26) | **Yes** | `venv_skillopt/bin/python3 -m pytest -q tests/test_install.py` → exit 1, 1 failed, con el servidor del grafo instalado en `~/.config/agents-graph` (2026-12-22) |
| El hook admite el borrado de una skill entera (S-27) | **Yes** | `git commit` de S-08 el 2026-12-22 → rechazado, `Structure Violation: skills/autoskills-3rd: Missing SKILL.md` |
| El hook rechaza el commit si git falla (S-32) | **Yes** | `env GIT_DIR=/nonexistent python3 -c "import sys; sys.path.insert(0, '.'); from hooks import on_commit as h; print(h.audit_three_file_standard(), h.audit_secret_shielding())"` → `True True` (2026-12-23) |
| El hook juzga el índice y no el disco (S-32) | **Yes** | `git rm --cached skills/x/SKILL.md` en un repositorio de prueba → la auditoría devuelve `True` (ronda 13) |
| Las exclusiones citan el commit que coincide (S-33) | **Yes** | `rg -c "3d595115" config/quality_audit_exclusions.json` → 11 |
| `NOTICE.md` contiene los avisos de copyright (S-31) | **Yes** | `rg -c "^Copyright \(c\)" NOTICE.md` → exit 1 |
| El host no recibe `graphify` como skill suelta (S-25) | **Yes** | `rg -n "skills/graphify" tests/test_installer.sh` → línea 51, que exige el enlace |
| Un blob ilegible se rechaza y un archivo no UTF-8 se escanea (S-35) | **Yes** | `_scan_file_for_secrets` en un repositorio de prueba (2026-12-23): con el blob borrado → `None`; con una clave de prueba y un byte `0xE9` → `None`, y sin ese byte la detecta |
| Un fallo de `git diff` rechaza el commit (S-35) | **Yes** | `newly_added_dependencies(["requirements.txt"])` con `GIT_DIR=/nonexistent` → `set()` (2026-12-23) |
| `git -c a.b=c commit -m "bad"` y `git -c a.b=c push origin main` se rechazan (S-36) | **Yes** | `hooks/on_commit.py` con ese comando en stdin → exit 0 en los dos; sin `-c` → exit 2 en los dos (2026-12-23) |
| `git push origin HEAD:main` se rechaza (S-36) | **Yes** | `is_blocked_push` → `False` con `HEAD:main`, `refs/heads/main`, `+main` y `-o x origin main`; `True` con `main` (ronda 18) |
| `color.ui=always` no vacía el control de dependencias (S-35) | **Yes** | `newly_added_dependencies` con un `requirements.txt` nuevo → `{'requests'}`; con `color.ui=always` → `set()` (ronda 18) |
| En un host, `graph_query.py` lee el grafo del host (S-41) | **Yes** | `python3 .agents/scripts/graph_query.py dependents hooks/telemetry.py` con el grafo solo en el host → exit 2, `graph missing` (ronda 18) |
| Un fallo del registro no sale de `log_error` (S-37) | **Yes** | `log_error` con un archivo en el lugar del directorio → `NotADirectoryError` (2026-12-23) |
| Un lock atrasado del target `claude` en un host ejecuta la instalación (S-39) | **Yes** | `unverified` en un host: se lee en `_bridge_triage`, que con el mirror intacto solo llama a `_refresh_bridge_lock`; el test de la unidad lo reproduce antes del arreglo |
| El boot no borra las copias de un perfil en Cursor (S-39) | **Yes** | En un host de prueba con perfil, sin `.cursor/commands/graphify.md`: `_bridge_triage(root, "cursor")` → `(0, [])` y la regla del perfil ya no existe (ronda 20); con el mirror completo y un `commands/` propio del host, el mismo resultado (ronda 21) |
| El enlace a un directorio sin `SKILL.md` se retira (S-40) | **Yes** | Un enlace a un directorio que solo tiene `node_modules` no está roto (`exists()` → `True`), y `_is_retired_link` solo retira los rotos y `graphify` (2026-12-23) |
| El binario se sustituye por un archivo nuevo (G-02) | **Yes** | `unverified`: la causa se lee en `target.write_bytes` de `install_binary`; el test de la unidad compara el inodo y se ejecuta antes del arreglo |
| Registro `github` existente detectado (G-03) | **Yes** | `unverified`: observado en el host el 2026-12-22 (`706b2e6e`, fila 15); el test simula la salida de `claude mcp add` |
| Rondas de gate que faltan (C-05, C-06) | **Yes** | `unverified`: la fila 10 lo registra sobre el log de 061 antes de `9027b43`; el test de cada unidad reproduce esa tabla antes del arreglo |
| Ruleset de creación con su actor nombrado aceptado (G-23) | **Yes** | `unverified`: se lee en `_problems` de `scripts/check_github_posture.py`, que compara con `[]`; el test de la unidad lo reproduce antes del arreglo |
| `merge_pr` rechaza un PR que cambia `.github/workflows/` (G-11) | **Yes** | `unverified`: `merge_pr` de `scripts/github_broker.py` no compara ese árbol; el test de la unidad lo reproduce antes del cambio |
| Mensaje de tag reescrito (G-21) | **Yes** | `unverified`: requiere dos repositorios de prueba; el test de la unidad los crea antes del arreglo |
| Archivos de test afectados | **No** | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` sobre los diez archivos de test de broker, MCP, forge, coste, gate log, boot, plantilla, pin y rol → exit 0, 357 passed |

---

## Verification

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| `make verify` | exit 0 | exit 2 en `detect_new_models.py --check` (CLI `2.1.352`); lo corrige P-01 | n/a: el resultado esperado no es silencio |
| `FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` | exit 0 | run at close: suite completa, lenta; los diez archivos afectados salieron con exit 0 en la base | n/a: el resultado esperado no es silencio |
| `rg -n "skills\.sh" claude/settings.hooks.json agents/skill_architect.md docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` | no output, exit 1 | exit 0, cinco líneas | El propio comando en la base: exit 0 con cinco líneas |
| `rg -n "api.githubcopilot.com" claude/mcp.json` | no output, exit 1 | exit 0, una línea | El propio comando en la base: exit 0 con la línea 15 |
| `rg -n -e "def push_tag" -e "def create_release" scripts/github_broker.py` | no output, exit 1 | exit 0, dos líneas | El propio comando en la base: exit 0 con dos líneas |
| `git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.45.0` | exit 0 | run at close: el tag no existe hasta el despliegue | n/a: el resultado esperado no es silencio |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/decisions/ADR-0039-external-skill-intake.md` | Nuevo: retirada de la búsqueda externa y regla de entrada |
| `docs/decisions/ADR-0040-release-in-actions.md` | Nuevo: publicación en Actions y broker sin firma ni publicación |
| `docs/architecture/RELEASE_BLUEPRINT.md` | Nuevo |
| `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | Cinco operaciones y el rechazo de D11 |
| `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | Vía del núcleo |
| `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | Generado: `map_workflows.py` tras cada unidad que cambia un workflow |
| `docs/guides/GITHUB_ACCESS_GUIDE.md`, `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | Paso que imprimía el secreto, certificados, operaciones y ámbito local |
| `rules/skills_and_integrations.md`, `rules/project_topology.md` | Escalera de skills y excepciones del sufijo `-3rd`; filas de GitHub |
| `workflows/deployment_workflow.md`, `workflows/repository_hardening_workflow.md`, `workflows/pipeline_workflow.md`, `workflows/start_workflow.md` | Publicación, environment, ids de remediación, merge commit |
| `agents/skill_architect.md`, `agents/devops_agent.md` | Búsqueda local; operaciones de GitHub |
| `docs/roadmaps/core/pipeline/021-030-program-queue.md` | Apéndices 062 a 065 |
| `NOTICE.md`, `docs/audits/THIRD_PARTY_PROVENANCE_REGISTER.md`, `README.md` | Rutas, origen y avisos de licencia de las skills; recuentos |
| `commands/start.md` | Qué hacer con cada exit `2` del boot |
| `commands/graphify.md` | Intérprete del framework, prohibición de instalar y vía de las preguntas |
| `CHANGELOG.md` | La entrada de S-39 que escribe Phase 8 (`RA-05`) dice que cada host con Claude Code ejecuta una vez `python3 .agents/scripts/install.py --target claude` después de subir a `v4.45.0`, y que un host con Cursor ejecuta la forma `--target cursor`, siempre con `--profile-path <ruta>` si usa un perfil, porque sin él se borran sus reglas y agentes; avisa también de que ese comando, con o sin perfil, borra todo archivo `.md` de `.cursor/commands` y `.cursor/agents` y `.mdc` de `.cursor/rules` que no aporten el framework ni el perfil, y sobrescribe `.cursor/mcp.json` (`KI-062-22`), así que el host guarda antes los suyos; `sync_agents_pin.py` nombra ese archivo al subir el pin |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| Filas 2 a 5 del apéndice 062 | Decisiones de diseño (D1): fila 2 al apéndice 063 y filas 3 a 5 al 065, que escribe C-09 |
| Limpieza de `agents.md` | Depende de U7 (D1): apéndice 063, que escribe C-09 |
| Servidor de GitHub en Cursor y Codex | Apéndice 063, fila 1; G-04 lo deja sin él en Cursor |
| `F-055-N1` | Sigue abierto: apéndice 063, fila 1 |
| Copias de Cursor anticuadas en un host tras subir el pin (`KI-062-20`) | S-39 evita que el boot borre las copias del perfil; detectar y refrescar las copias anticuadas exige conocer el perfil: apéndice 064, que escribe C-09 |
| Una instalación de Cursor sobrescribe `.cursor/mcp.json` y pierde los servidores que añadió el host (`KI-062-22`) | Exige un merge como el de `.mcp.json`: apéndice 064, que escribe C-09 |
| Raíz del grafo en `graph_mcp.py` y `graph_battery.py` dentro de un host (`KI-062-21`) | Afecta al registro del servidor y al orden de Gate 1: apéndice 065, que escribe C-09 |
| Escritura parcial del registro de `log_error` en `hooks/telemetry.py` (`KI-062-23`) | Decisión humana de 2026-12-23: apéndice 065, que escribe C-09 |
| Subcomandos `path` y `explain` de `skills/graphify/SKILL.md` frente a `rules/graphify.md` (`KI-062-24`) | Decisión humana de 2026-12-23: apéndice 065, que escribe C-09 |
| Certificar que una skill conservada es benigna | Ningún check lo prueba (D4); S-11 registra una lectura, no una garantía |
| Skills instaladas en cada host fuera de `.agents` | Jurisdicción del host (`agents.md` §3 `jurisdiction`); la nota de `v4.45.0` lo avisa |
| `skills.sh` en `~/.claude/settings.json` y skills de `~/.agents/skills` | Configuración personal del humano: paso opcional suyo |
| Rotación de la clave de firma | Posible desde la versión siguiente, cuando los hosts ya tengan `v4.45.0`; fila nueva del apéndice 063 (C-09) |

---

## Abort criterion

1. **Medición de G5.** Si A1 o A2 de P-02 falla, G-08, G-09, G-14 y G-16 no empiezan y el
   bloque G vuelve a Phase 1. Los bloques S y C y las unidades G-01 a G-05 siguen.
2. **Despliegue.** Si `release.yml` no produce un tag que `verify-tag` acepte, `v4.45.0` se publica con
   el broker instalado (D12), la clave local no se borra, la App del broker sigue como actor de bypass y
   G5 se registra como no cerrado.
3. **Indicio de compromiso.** Si S-11 encuentra en una skill código o instrucciones que descarguen,
   oculten o ejecuten una carga, el sprint se detiene, la skill se elimina y el humano recibe la lista de
   versiones publicadas que la contienen.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | The human, in chat |
| **Date** | 2026-12-22 |
| **Plan commit at approval** | `7a9d0c67`; second re-plan approved by the human in chat on 2026-12-22 ("Apruebo el cambio"), written in `e7ab7a86`; re-plan of session 148 (S-35 to S-41) approved in chat on 2026-12-23 ("Apruebo") at `139805f1`, with RV-62-87 and RV-62-88 applied |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
