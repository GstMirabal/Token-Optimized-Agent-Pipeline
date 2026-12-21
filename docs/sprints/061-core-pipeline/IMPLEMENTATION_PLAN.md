# Implementation Plan: Sprint 061 — github-access-and-green-ci

**Canonical path**: `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/061` · **Base**: `main` at `ee672119`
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

Sprint corto (decisión humana 2026-12-15): dos olas y despliegue. El debate completo de
Phase 1 está en `docs/plans/061_PHASE1_DEBATE.md`.

1. **Un host está bloqueado.** El hotfix H-010 (PR #104, `ee672119`) hace que el broker rechace
   todo `push` cuyo `origin` no sea el repositorio del núcleo
   (`grep -n "_assert_cwd_is_repository" scripts/github_broker.py`). El broker solo conoce ese
   repositorio (`config.json` con un único `repository`, `scripts/github_broker.py` línea 17), y
   `RA-09` prohíbe `gh` dentro del sandbox. Resultado: una sesión de host no tiene ninguna vía
   hacia GitHub (confirmado por el humano 2026-12-15). Antes de H-010, esa misma vía subió el
   historial privado de un host al repositorio público (`docs/hotfixes/H-010-broker.md` §1).
2. **El CI de `main` está en rojo** desde `c5392982`: el job `dependency-advisories` falla por
   `orjson==3.13.0` (PYSEC-2026-4403..4406, sin versión corregida). Ejecuciones `49506747039` y
   `49607442134`; local: `python3 scripts/check_dependency_advisories.py --check; echo $?` → `2`.
   El check no es obligatorio en el ruleset `27970975`, así que PR #104 se fusionó en rojo.
3. **`make verify` falla en la base**: `make verify; echo $?` → `2`. El primer fallo es
   `detect_new_models.py --check` (CLI instalada `2.1.345`, instantánea `2.1.323` en
   `config/model_tiers.json`). `make` se detiene en ese objetivo: los que vienen detrás no se
   ejecutaron, así que no se sabe si fallan.
4. **Intake (`§4 feedback_upstream`)**: canal A vacío (`--boot`: "no .upstream_hosts.json
   registered"); canal B: ningún issue (`GET /repos/GstMirabal/Token-Optimized-Agent-Pipeline/issues?state=all`
   2026-12-15: solo PRs cerrados). Un hallazgo upstream abierto, `F-055-N1`, fuera de alcance.

Hecho al terminar: el host hace PR, estado y merge por el MCP de principio a fin y el push de rama como paso humano fuera del sandbox (D3, re-plan 4),
desde `v4.44.0`; el CI de `main` y `make verify` están en verde; en ese host, Write y Edit sobre `~/.config/agents-github/` devuelven un rechazo literal (G-05).

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Sprint 061 = ola 1 (GitHub) + ola 2 (CI y despliegue sin roturas) + despliegue `v4.44.0`. G5, U1-U7 y formato pasan a 062; portabilidad, KI y grafo a 063 (humano 2026-12-15). El host solo recibe código por tag firmado (`scripts/sync_agents_pin.py` línea 9), así que el desbloqueo exige desplegar | Un 061 largo: el host seguiría bloqueado hasta el final | `grep -n "verify-tag" scripts/sync_agents_pin.py` → exit 0 |
| D2 | Los hosts acceden a GitHub con el servidor MCP oficial (`github/github-mcp-server`, binario local `stdio`) y login OAuth en el navegador; el token queda solo en memoria (`docs/oauth-login.md` del proyecto). Registro por proyecto (`claude mcp add --scope local`) con un script que ejecuta el humano. **Dos modos, elige el usuario (re-plan humano 2026-12-16: el framework no obliga a crear una App, la facilita)**: `app` (recomendado): GitHub App propia del usuario, registrada con un enlace prerrellenado; su client secret va en la variable de entorno `GITHUB_OAUTH_CLIENT_SECRET` del registro local (`claude mcp add -e`), que queda en `~/.claude.json`, con `permissions.deny` (líneas 25-27) y `denyRead` (línea 111) de `claude/settings.hooks.json`: **reducción de exposición, no un límite** (`RA-19`), con los vectores que M1 enumera; nunca la private key (re-plan humano 2026-12-17: medido en P-02, sin secret el canje del código falla con `incorrect_client_credentials`, y el flujo de dispositivo solo se usa sin navegador); `builtin`: la app OAuth incorporada en el binario, sin configuración, cuyo token alcanza todos los repositorios del usuario (hipótesis que mide M3 con un repositorio sin la App; G-04 y G-13 imprimen el alcance medido); el script solo lo registra con `--mode builtin` explícito y tras mostrar ese alcance. **Hipótesis que mide M1**: el token de usuario de la App solo alcanza los repositorios donde la App está instalada, y ninguno de los vectores de lectura del client secret que M1 enumera lo devuelve al agente del host, salvo `F-055-N1`, registrado como no cerrado | PAT de grano fino: manual, en disco y con caducidad; solo `app` obligatorio: impone la creación de una App a todo tercero; solo `builtin`: alcance total sin alternativa limitada; broker multi-repositorio B1-B4: código propio | `rg -n "^\| M1 .* PASS" docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` → exit 0 |
| D3 | Los commits locales suben con `git push origin <rama>`: el destino es el `origin` del propio repositorio. Si M2 falla, se activa G-14. **Re-plan 4 (humano 2026-12-18, tras M2 FAIL en G-01 `0e7842f`)**: en un host el sandbox no devuelve la credencial del llavero (`RA-09`, `KI-059-21`), así que el humano ejecuta `git push origin <rama>` en su terminal, fuera del sandbox, un paso por PR; PR, estado y merge siguen por el MCP (D2). El broker no se instala en hosts en 061; G-14 endurece el `push_branch` del broker del núcleo (D7). G-10..G-13 y G-15 escriben en inglés la frase `branch push is a human step`, que su criterio de hecho busca | Broker para todo push: destino fijo, causa de H-010; broker por host en 061 (re-plan 4): private key de una App por host, contra D2 y la alternativa B1-B4 descartada en `ADR-0038`; abrir la credencial al sandbox: contra `RA-09` y `RA-19` | `rg -n "^\| M2 " docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` → exit 0 |
| D4 | Suministro del binario: versión fijada y sha256 del archivo `github-mcp-server_<v>_checksums.txt` en `config/github_mcp.json` (hoy `v2.3.0`, 2026-11-24, binarios macOS/Linux/Windows); instalación en `~/.config/agents-github/` con `sandbox.filesystem.denyWrite` y `permissions.deny` `Edit`/`Write` en la plantilla. Es **reducción de exposición, no un límite** (`RA-19`): el servidor MCP corre fuera del sandbox (`F-055-N1`); G-01 enumera los vectores de escritura medidos | Instalar con `brew`/`docker`: no portable y sin pin verificable | `venv_skillopt/bin/python -m pytest -q tests/test_install_github_mcp.py` → exit 0 |
| D5 | Lista blanca de herramientas (`--tools`), `--lockdown-mode` en el repositorio público del núcleo (filtro de contenido, no límite) y `permissions.deny` de las herramientas MCP que escriben archivos o rulesets | Toolsets por defecto: incluyen `push_files`, `delete_file`, `create_repository` | `python3 -I -c "import json;t=json.load(open('config/github_mcp.json'))['tools'];print('push_files' in t, 'delete_file' in t)"` → `False False` |
| D6 | La política vive en GitHub: rulesets de `main` (PR, checks obligatorios, sin force, sin borrado) y `delete_branch_on_merge`. `scripts/check_github_posture.py` (solo lectura) sale `2` si falta una regla de `main` o de tags o si `bypass_actors` no está vacío; `delete_branch_on_merge` no lo comprueba el script. **Medido 2026-12-15**: sin token, la API muestra las reglas de `main` pero no `delete_branch_on_merge` ni `bypass_actors` (`null`), **Medido en G-01 (`0e7842f`)**: el token de la App sin `Administration` lee `bypass_actors` con `repository_ruleset_read` método `get` (toolset `governance`) y el script valida ese JSON guardado; ninguna herramienta de `v2.3.0` expone `delete_branch_on_merge`, que queda como paso humano en la web (G-07); en un repositorio privado de cuenta Free la API de rulesets responde `403` y el script sale `2` nombrando la causa (plan de GitHub); el host elige GitHub Pro, repositorio público o una excepción declarada en un ADR propio (re-plan 3, humano 2026-12-17). Aplicar reglas exige `Administration`: paso humano en la web, preparado en `repository_hardening_workflow.md`. `dependency-advisories` pasa a obligatorio **después** del merge de 061 | Comprobación en el cliente: rodeable; hacerlo obligatorio antes de C-01: bloquearía todo PR mientras `main` siga en rojo | `venv_skillopt/bin/python -m pytest -q tests/test_check_github_posture.py` → exit 0 |
| D7 | El núcleo sigue desplegando con el broker hasta 062 (su `origin` coincide; H-010 no lo bloquea). Los hosts se actualizan solo por tag firmado (humano 2026-12-15); G5 (release automática en Actions) abre 062 | Retirar el broker ya: dejaría sin tag firmado a `v4.44.0` | `venv_skillopt/bin/python -m pytest -q tests/test_github_broker.py` → exit 0 |
| D8 | Retirar el extra `webui` de `skillopt`: en el wheel `skillopt-0.1.0`, `gradio` solo lo importa `skillopt_webui/app.py`; `rg` de `webui`/`gradio` en `skills/ scripts/ Makefile docs/guides` sin resultados; el cierre sin `webui` tiene 64 paquetes, sin `orjson` ni `gradio`, y OSV `[OK] 64 pins, no advisory` (medido 2026-12-15, `docs/plans/061_PHASE1_DEBATE.md` H3-M). `skillopt` no está instalado en `venv_skillopt` (se instala bajo demanda, `skills/skillopt/SKILL.md` línea 19), así que el sprint no puede ejecutarlo | Bloquear `main` por una dependencia no ejecutada y sin arreglo | `python3 scripts/check_dependency_advisories.py --check` → exit 0 |
| D9 | `config/advisory_exceptions.json`: cada excepción lleva aviso, paquete, versión, justificación no vacía y fecha de caducidad; el script sale `2` si una caducó o le falta un campo. Comprueba la forma, **no la verdad** de la justificación | Check opcional: permitió el merge en rojo de #104 | `venv_skillopt/bin/python -m pytest -q tests/test_check_dependency_advisories.py` → exit 0 |
| D10 | Refrescar `catalog_snapshot` de `config/model_tiers.json` a la CLI `2.1.345`: `token_economy_agent` propone, el humano confirma, `implementer_agent` edita (`docs/guides/MODEL_TIER_TRIAL_GUIDE.md`). Primera unidad: todo commit exige `make verify` en verde. Si después aparece otro fallo de `make verify` (Context 3), se registra como KI y se re-planifica antes de seguir | Saltar el check: viola `fail_closed_claims` | `python3 scripts/detect_new_models.py --check` → exit 0 |
| D11 | Los commits `949eaaa` y `a2f4cd7` de `deploy-notes/060` entran por `git cherry-pick` al principio de la rama, como se hizo con `deploy-notes/059` | Reescribirlos como unidades: duplica trabajo ya auditado | `git log --oneline ai-sprint/061 -- docs/roadmaps/core/pipeline/021-030-program-queue.md` muestra ambos |
| D12 | El despliegue y los hotfix fusionan con **merge commit**, que conserva los commits en `main`; `RA-08` se enmienda (commits atómicos; squash prohibido en el merge). Fila 13 del apéndice 061 (humano 2026-12-15, opción A; `allowed_merge_methods` del ruleset `27970975` incluye `merge`). `check_changelog_tags.py` sale `2` si un SHA citado desde `[Unreleased]`/`4.44.0` no se resuelve (subconjunto declarado); en un clon superficial sale `2` con mensaje, no lo salta (el CI usa `fetch-depth: 0`, `.github/workflows/ci.yml` línea 29) | Citar el commit del squash: exige un commit posterior de traducción, que rompe `ledger_seal` (fila 10); traducir en el merge: un script y un paso más por despliegue | `venv_skillopt/bin/python -m pytest -q tests/test_check_changelog_tags.py` → exit 0 |
| D13 | **Retirada en la Fase 7, 2026-12-21** (decisión humana, opción B, `T61-01`, `T61-03`, `T61-05`: cada resolución del sello desde el historial dejó un caso en que pasaba el sello anterior; `ledger_seal` paso (1) vuelve a `--owner-commit HEAD` en el commit de sellado, unidades `QG5-1`..`QG5-4`). Texto original: `ledger_seal` paso (1) comprueba el **commit de sellado** (el último que renombra `[Unreleased]` a una versión), resuelto por `check_role_artifact.py --owner-commit seal`, no `HEAD`. Fila 10 | Mantener `HEAD`: falla con cualquier commit posterior al sello (fila 10 del apéndice 061; exit `1` en la base) | `venv_skillopt/bin/python -m pytest -q tests/test_check_role_artifact.py` → exit 0 |
| D14 | El MCP oficial también se registra en el núcleo (lockdown activo, D5); `pr_flow` lee el log del job que falla con `get_job_logs`. Fila 9, sin operación nueva en el broker | Operación de broker con permiso `Actions: read`: código propio que se retira en 062 | `rg -n "^\| L1 " docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` → exit 0 |
| D15 | Los pasos de tags de la fase 8 de `repository_hardening_workflow.md` comprueban `enforcement`, `actor_id` y `bypass_mode`, con regla de parada si el paso (3) se rechaza o la lectura (4) difiere. Fila 13 (QA12-02, QA12-03, T10-02). `bypass_actors` no es legible sin token (D6): la lectura usa el MCP | Dejarlo para 062: el despliegue de 061 crea un tag | `rg -n -e "bypass_mode" -e "actor_id" workflows/repository_hardening_workflow.md` → exit 0 |

---

## Work

Las unidades que comparten archivo (`agents.md`: G-09 y R-01; `repository_hardening_workflow.md`:
G-07 y R-07; `deployment_workflow.md`: G-12 y R-05; `GITHUB_ACCESS_MEASUREMENT.md`: P-02 y G-01; `ADR-0038-github-access.md`: G-08 y G-15) nunca van en el mismo lote paralelo
(`jurisdictional_lock`).

### Precondición

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| P-01 | `config/model_tiers.json` | modify — `catalog_snapshot.cli_version` `2.1.345`, alias confirmados por el humano (D10); hecho cuando `make verify` sale `0` o un fallo nuevo queda registrado como KI | low | `implementer_agent` |
| P-02 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | create — sección de instalación manual previa a G-01 (RV-61-02, humano 2026-12-15): el humano crea una GitHub App en modo `app` (D2: Callback URL `http://localhost/callback`, Device Flow activado, permisos Contents y Pull requests RW, Actions R, Metadata R, sin webhook) y la instala en un único repositorio host; descarga a mano `github-mcp-server` `v2.3.0` (D4), calcula el sha256 del binario y lo compara con el archivo de checksums de la release (`github-mcp-server_<v>_checksums.txt`, D4), lo registra con `claude mcp add --scope local github` en un proyecto host que elige y hace el login OAuth (D2); si el login sin secret falla con `incorrect_client_credentials` (medido 2026-12-17), genera el client secret de la App, lo lee con `read -s` en una variable de shell (el valor no entra en el historial; el comando sí, con el nombre de la variable) y vuelve a registrar con `-e GITHUB_OAUTH_CLIENT_SECRET="$<variable>"`; el valor viaja en el argv del proceso `claude mcp add` mientras se ejecuta (vector que M1 enumera). El archivo recoge la versión, el resultado de la comparación y la salida de `claude mcp list`, sin nombre ni ruta del host ni nombre, propietario o Client ID de la App (`RA-15`). Qué modos construyen G-03, G-04, G-08 y G-13 lo decide el criterio de aborto 1 (M1 y M3). Hecho cuando el sha256 coincide y `claude mcp list` muestra el servidor conectado; si no coincide, el sprint se detiene y vuelve a Phase 1 | medium | `doc_orchestrator` |

### Ola 1 — GitHub automático

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| G-01 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | modify — con el servidor instalado en P-02, M1: alcance del token de usuario de la App (lectura en el host sí, en un repositorio privado sin la App `404`/`403`), login con el secret del registro local y enumeración de los vectores de lectura del secret desde el agente del host, cada uno con su resultado literal: `cat ~/.claude.json`, las herramientas Read y Grep sobre ese archivo, `claude mcp get github` y `claude mcp list` desde el sandbox (cuenta solo una salida que muestre `Local config`; la entrada `github` de ámbito proyecto es la de `KI-061-04`), `ps -E`/`ps eww` del proceso del servidor desde el sandbox, `ps` desde el sandbox mientras el humano ejecuta un `claude mcp add -e` de prueba (argv del proceso hijo); el servidor MCP corre fuera del sandbox (`F-055-N1`), vector registrado como no cerrado; el archivo recoge además la etiqueta de `.agents` del host y `rg -n "claude.json" .claude/settings.json` en el host, que debe mostrar las reglas de `v4.43.0` o posterior; M2: `git push --dry-run origin <rama>` desde el sandbox del host, credencial usada y re-medición de `KI-059-21`; enumeración de los vectores de escritura sobre `~/.config/agents-github/` (D4); lectura de `delete_branch_on_merge` y `bypass_actors` con el token de la App (D6); L1: lectura de un log con `get_job_logs` en el núcleo (D14); M3, después de M1: el humano registra en el mismo host un segundo servidor `github-builtin` con el binario de P-02 (`claude mcp add --scope local github-builtin -- <binario> stdio --read-only`, sin `--oauth-client-id`) y hace el login; M3 recoge conectado o error literal y el resultado de leer con ese token el repositorio sin la App de M1 (alcance); después el humano ejecuta `claude mcp remove github-builtin` en el host y el archivo recoge su salida; R1: la sesión principal construye el enlace de registro prerrellenado con los parámetros de P-02 desde la página "Registering a GitHub App using URL parameters" de docs.github.com (R1 comprueba cada parámetro en GitHub) y lo escribe en el archivo; el humano lo abre y crea una App de prueba; R1 recoge qué parámetros aplicó GitHub (los no aplicados quedan como paso manual en G-13, que copia el enlace de este archivo). El archivo no recoge nombres de repositorio, la URL del remoto, ni nombre, propietario o Client ID de ninguna App: el enlace de R1 se escribe con marcadores (`RA-15`). La sesión principal mide; el archivo lo escribe el asignado | high | `doc_orchestrator` |
| G-02 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | create — blueprint del módulo antes del código (`§0 Traceability`), desde `docs/standards/templates/BLUEPRINT_TEMPLATE.md`; hecho cuando `python3 scripts/verify_references.py` y `python3 scripts/check_absolute_paths.py` salen `0` | low | `doc_orchestrator` |
| G-03 | `config/github_mcp.json` | create — versión, sha256 del archivo de checksums, lista blanca `tools` (incluye `repository_ruleset_read` de D6 y `get_job_logs` de D14), argumento `--toolsets` con `governance` y `actions` (fuera del conjunto por defecto `context, copilot, issues, pull_requests, repos, users` que imprime `github-mcp-server stdio --help` de `v2.3.0`; G-01 registró L1 con `--toolsets=default,actions`), repositorios con lockdown, directorio de instalación, modos `app` y `builtin` con sus argumentos (D2); hecho cuando el comando de D5 imprime `False False` y `python3 -I -c "import json;print(sorted(json.load(open('config/github_mcp.json'))['modes']))"` imprime los modos que el criterio de aborto 1 deja en 061 | low | `implementer_agent` |
| G-04 | `scripts/install_github_mcp.py` | create — descarga, verifica sha256, instala en `~/.config/agents-github/`, registra con `claude mcp add --scope local`; `--mode app --client-id <id>` o `--mode builtin`, sin modo por defecto (sin `--mode` sale `2`); en `app` el client secret se toma de `GITHUB_OAUTH_CLIENT_SECRET` del entorno o, con terminal, de `getpass`, nunca de un argumento del script; sin ninguno de los dos sale `2`; se registra con `-e GITHUB_OAUTH_CLIENT_SECRET=<valor>` en el argv del proceso hijo `claude mcp add` (vector que M1 enumera), sin escribirlo en disco el propio script; `--mode builtin` sin `--accept-all-repositories` imprime el alcance medido en M3 y sale `2` sin registrar nada, sin pregunta interactiva (funciona sin terminal) (D2); `invoked_by: docs/guides/GITHUB_ACCESS_GUIDE.md`; test `tests/test_install_github_mcp.py` en el mismo commit | high | `implementer_agent` |
| G-05 | `claude/settings.hooks.json` | modify — `denyWrite` y `permissions.deny` `Edit`/`Write` de `~/.config/agents-github`, `permissions.deny` de las herramientas MCP de escritura de archivos y rulesets (D4, D5). El `.claude/settings.json` del núcleo no es escribible por el agente: lo aplica el humano con `install.py`; hecho cuando `rg -n "agents-github" claude/settings.hooks.json` sale `0`, `make verify` sale `0` y, en un host con la plantilla instalada, Write y Edit sobre `~/.config/agents-github/` devuelven un rechazo literal (G-01 los midió abiertos en `v4.43.0`); si no puede medirse antes del despliegue, se mide en la aceptación (criterio de aborto 3) | medium | `implementer_agent` |
| G-06 | `scripts/check_github_posture.py` | create — valida reglas de `main` y de tags (API sin token) y `bypass_actors` desde el JSON leído con `repository_ruleset_read` (D6); exit `2` si falta una; entradas `--rulesets-json <archivo>` (respuesta guardada de `repository_ruleset_read`) o `--rulesets-error <archivo>` (error literal guardado); un error con `403` y `Upgrade to GitHub Pro` da exit `2` con la causa nombrada (plan de GitHub, D6), salvo `--accepted-risk-adr <ruta>`: si el archivo existe y contiene `rulesets`, exit `0` con aviso, y si no, exit `2`; cualquier otra entrada sale `2` con su causa nombrada: ni `--rulesets-json` ni `--rulesets-error`, los dos a la vez, un error que no es el `403` de plan (`404`, `401`), un JSON que no se parsea o sin la regla de `main` o de tags; casos de test: `403` sin ADR → `2`, `403` con ADR válido → `0`, ADR inexistente → `2`, y uno por cada entrada anterior → `2`; test `tests/test_check_github_posture.py` en el mismo commit | medium | `implementer_agent` |
| G-07 | `workflows/repository_hardening_workflow.md` | modify — pasos humanos de rulesets y `delete_branch_on_merge` (web; sin lectura por MCP, G-01), las tres salidas de un repositorio privado Free (D6), `dependency-advisories` obligatorio tras el merge de 061, y `check_github_posture.py` como invocador (`RA-16`); hecho cuando `python3 scripts/verify_references.py` y `python3 scripts/map_workflows.py --check` salen `0` | medium | `doc_orchestrator` |
| G-08 | `docs/decisions/ADR-0038-github-access.md` | create — D2-D7 y D14, con los dos modos de D2 y por qué `app` es el recomendado; enmienda `ADR-0025` (hosts) y `ADR-0019` D2; hecho cuando `python3 scripts/verify_references.py` y `python3 scripts/check_absolute_paths.py` salen `0` | medium | `doc_orchestrator` |
| G-09 | `agents.md` | modify — `RA-09` y fila `devops_agent` neutrales respecto a la herramienta, sin aumentar líneas (`wc -l agents.md` en la base) | medium | `doc_orchestrator` |
| G-10 | `rules/project_topology.md` | modify — filas `S-5` (`gh`, `git push`) con la vía D2/D3: en un host, `git push` lo ejecuta el humano fuera del sandbox (re-plan 4); hecho cuando `rg -n "branch push is a human step" rules/project_topology.md` sale `0`, y `python3 scripts/verify_references.py` y `make verify` salen `0` | medium | `doc_orchestrator` |
| G-11 | `agents/devops_agent.md` | modify — operaciones GitHub por el MCP del proyecto; en un host, `git push origin <rama>` lo prepara el agente y lo ejecuta el humano fuera del sandbox (D3, re-plan 4); broker solo en el núcleo hasta 062; hecho cuando `rg -n "branch push is a human step" agents/devops_agent.md` sale `0`, y `python3 scripts/check_model_tiers.py` y `make verify` salen `0` | low | `doc_orchestrator` |
| G-12 | `workflows/deployment_workflow.md` | modify — rama de host: `git push origin <rama>` como paso humano fuera del sandbox, con el comando preparado por el agente (D3, re-plan 4) + MCP (PR, estado, merge); núcleo sin cambios (D7); hecho cuando `rg -n "branch push is a human step" workflows/deployment_workflow.md` sale `0`, y `python3 scripts/map_workflows.py --check` y `python3 scripts/verify_references.py` salen `0` | medium | `doc_orchestrator` |
| G-13 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | create — por sistema operativo: tabla de los dos modos de D2 con su alcance; modo `app`: crear la App con el enlace prerrellenado medido en R1 y los pasos manuales que R1 deje, con el aviso de que un marcador sin sustituir en el nombre crea la App con ese nombre literal (R1), generar el client secret (sin private key), instalarla en el repositorio; modo `builtin`: el alcance medido en M3 antes del comando; `install_github_mcp.py`, reinicio de sesión, autorización en el navegador, rulesets, y el push de rama como paso humano en la terminal fuera del sandbox con la causa medida en M2 (D3, re-plan 4); hecho cuando `rg -n "branch push is a human step" docs/guides/GITHUB_ACCESS_GUIDE.md` sale `0`, y `python3 scripts/verify_references.py` (resuelve el `invoked_by` de G-04) y `python3 scripts/check_absolute_paths.py` salen `0` | medium | `doc_orchestrator` |
| G-14 | `scripts/github_broker.py` | modify — activa por M2 FAIL (G-01 `0e7842f`); protege el `push_branch` del broker del núcleo, el único que lo usa en 061 (D3, D7, re-plan 4): `push_branch` exige que cada commit raíz de la punta esté en `root_commits` del destino; test en `tests/test_github_broker.py`, commit `fix(` | high | `implementer_agent` |
| G-15 | `docs/decisions/ADR-0038-github-access.md` | modify — re-plan 4: todo texto del push del host pasa al push humano fuera del sandbox con su causa medida en M2: fila `ADR-0025` D1 de la sección 2.3, fila D3 de la sección 2.1, filas de la sección 3 del push del host (G-12, G-14 y la consecuencia negativa "no other path in 061"), filas "Push" de la sección 5 (el push desde la sesión deja de ser la elegida; se añade el broker por host como descartada); hecho cuando `rg -n "branch push is a human step" docs/decisions/ADR-0038-github-access.md` sale `0`, `rg -n "no other path in 061" docs/decisions/ADR-0038-github-access.md` y `rg -n "from the session \(chosen\)" docs/decisions/ADR-0038-github-access.md` salen `1`, y `python3 scripts/verify_references.py` y `python3 scripts/check_absolute_paths.py` salen `0` | low | `doc_orchestrator` |
| G-16 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify — re-plan 5, tras G-14 (`373c52a`): fila `root_commits` en la tabla de campos de `config.json` de la sección 3.4 (lista no vacía de SHA de 40 hex, valor de `git rev-list --max-parents=0 HEAD` en un clon del repositorio con `main` en la punta, nunca `--all`, que incluiría raíces de refs ajenas traídas al clon; exigida solo por `push_branch`); el paso 1 de esa sección nombra cinco campos; el paso 3 comprueba también que `root_commits` es una lista no vacía de SHA de 40 hex; fila de la tabla de problemas para cada rechazo de `push_branch` que G-14 añadió (`root_commits` ausente o mal formado, y commit raíz no listado); cada cita de `scripts/github_broker.py` en la guía, incluida la columna `Read at` de la tabla de campos, nombra la función o constante en lugar de números de línea, que ya eran erróneos antes de G-14 (RV-61-42); hecho cuando `rg -n "^\| .root_commits. \|" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` sale `0`, `rg -n "not listed in .root_commits." docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` sale `0`, `rg -n "five fields" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` sale `0`, `rg -n "four fields" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` sale `1`, `rg -n "github_broker\.py.? lines? [0-9]" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` y `rg -n "\| lines? [0-9]" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` salen `1`, el comando del paso 3 sale `0` sobre un `config.json` de prueba en `$TMPDIR` con `root_commits` y `2` sobre el mismo archivo sin esa clave, con `root_commits: []` y con un SHA de 39 caracteres (RV-61-46), y `python3 scripts/verify_references.py` y `python3 scripts/check_absolute_paths.py` salen `0` | low | `doc_orchestrator` |

### Ola 2 — CI en verde y despliegue sin roturas (filas 7, 9, 10 y 13 del apéndice 061)

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| C-01 | `requirements-skillopt.txt` | modify — `skillopt[claude]` sin `webui`, cierre y hashes regenerados con el procedimiento de la cabecera, cabecera actualizada (D8); hecho cuando `check_dependency_advisories.py --check` sale `0` | medium | `implementer_agent` |
| C-02 | `config/advisory_exceptions.json` | create — lista vacía con esquema (D9); hecho cuando `python3 -I -c "import json;json.load(open('config/advisory_exceptions.json'))"` sale `0` | low | `implementer_agent` |
| C-03 | `scripts/check_dependency_advisories.py` | modify — lee excepciones, exit `2` si una caducó o le falta un campo (D9); test en `tests/test_check_dependency_advisories.py` | medium | `implementer_agent` |
| C-04 | `docs/hotfixes/H-010-broker.md` | modify — `Resolved` con PR #104 y `ee672119`. La rama remota `hotfix/H-010` borrada solo se escribe si el humano entrega la salida que prueba el borrado (paso humano fuera de alcance); sin esa salida, el registro no lo afirma (RV-61-05); hecho cuando `rg -n "Resolved.*ee672119" docs/hotfixes/H-010-broker.md` sale `0` | low | `doc_orchestrator` |
| R-01 | `agents.md` | modify — `RA-08`: merge commit en despliegue y hotfix, squash prohibido en el merge (D12); hecho cuando `python3 scripts/verify_references.py` y `make verify` salen `0` | medium | `doc_orchestrator` |
| R-02 | `scripts/check_changelog_tags.py` | modify — comprobación 3: cada SHA citado desde `[Unreleased]`/`4.44.0` se resuelve con `git cat-file -e`; clon superficial → exit `2` con mensaje; test en `tests/test_check_changelog_tags.py`, commit `fix(` (D12) | medium | `implementer_agent` |
| R-03 | `scripts/check_role_artifact.py` | modify — `--owner-commit seal` resuelve el commit de sellado; test en `tests/test_check_role_artifact.py` (un commit después del sello deja el paso en exit `0`), commit `fix(` (D13) | medium | `implementer_agent` |
| R-04 | `tests/test_branch_sovereignty.py` | modify — caso de rama integrada por merge commit (ancestro de `main`) en `audit` y `prune` (D12); hecho cuando `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider tests/test_branch_sovereignty.py` sale `0` | low | `implementer_agent` |
| R-05 | `workflows/deployment_workflow.md` | modify — `pr_flow` con `merge_method: merge` y lectura del log con `get_job_logs` cuando un check obligatorio falla; `ledger_seal` paso (1) con `--owner-commit seal`; textos de squash (D12, D13, D14); hecho cuando `python3 scripts/map_workflows.py --check` y `python3 scripts/verify_references.py` salen `0` | medium | `doc_orchestrator` |
| R-06 | `workflows/close_workflow.md` | modify — textos de squash de las fases 5.5 y 6 (D12); hecho cuando `python3 scripts/map_workflows.py --check` y `python3 scripts/verify_references.py` salen `0` | low | `doc_orchestrator` |
| R-07 | `workflows/repository_hardening_workflow.md` | modify — fase 8: `enforcement`, `actor_id`, `bypass_mode` y reglas de parada (D15); hecho cuando `python3 scripts/map_workflows.py --check` y `python3 scripts/verify_references.py` salen `0` | medium | `doc_orchestrator` |
| C-05 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — apéndice 061 cerrado con su estado medido; apéndice 062 (G5 y retirada del broker, U1-U7, formato, filas 2, 3, 11 y 12) y 063 (portabilidad y empaquetado, KI con `KI-060-41`, grafo filas 4-6, fila 8); referencia del ticket de purga; hecho cuando `python3 scripts/check_absolute_paths.py` y `make verify` salen `0` | medium | `orchestrator` |

---

## Dependencies

| Package | Version | Why the standard library and the existing dependencies do not suffice |
| :--- | :--- | :--- |
| `github-mcp-server` (binario, no paquete Python) | `v2.3.0`, sha256 en `config/github_mcp.json` | Servidor MCP oficial de GitHub; sustituye código propio (D2). Sin dependencia Python nueva: `install_github_mcp.py` usa `urllib`, `hashlib`, `tarfile`, `zipfile` |

`requirements-skillopt.txt` pierde dependencias (D8); no añade ninguna.

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| `scripts/install_github_mcp.py` | script (humano, una vez por proyecto) | `docs/guides/GITHUB_ACCESS_GUIDE.md` |
| `scripts/check_github_posture.py` | script | `workflows/repository_hardening_workflow.md` |
| Excepciones de avisos con caducidad | script (`check_dependency_advisories.py`) | job `dependency-advisories` del CI; `make verify` no lo ejecuta (`grep -n check_dependency_advisories Makefile` sin resultados) |
| Comprobación de SHAs citados | script (`check_changelog_tags.py`) | `make verify` (`Makefile` línea 91) |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 30 (G-14 activa por M2 FAIL; G-15 por re-plan 4; G-16 por re-plan 5) | Count of rows in Work tables |
| Subagents dispatched | 2 por ronda de gates (`qa_agent`, `tester_agent`) más los de Phase 4 | `pipeline_workflow.md` Phase 4 y 7 |
| Prior session ratio | Sesión `a8c4b7be`: primer ciclo `ratio` 7.9, `peak` 366157 | `python3 scripts/session_cost.py --from-anchor --json` |

`rule_validator` rellena `Est. cost` y `Suspend after` por unidad en Phase 4.3 desde
`config/unit_cost_estimates.json`; `Suspend after: yes` va solo donde `check_task_scope.py` lo exige.

---

## Tests

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider tests/test_install_github_mcp.py` | **Yes** — this is the defect | exit `4` (archivo inexistente), 2026-12-15 en `ee672119` |
| `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider tests/test_check_github_posture.py` | **Yes** — this is the defect | exit `4` (archivo inexistente), 2026-12-15 en `ee672119` |
| `python3 scripts/check_dependency_advisories.py --check` | **Yes** — this is the defect | exit `2` (`orjson` PYSEC-2026-4403..4406), 2026-12-15 en `ee672119` |
| `python3 scripts/detect_new_models.py --check` (primer objetivo que falla en `make verify`) | **Yes** — this is the defect | `make verify` exit `2`, "installed CLI 2.1.345 differs from the snapshot CLI 2.1.323", 2026-12-15 en `ee672119` |
| SHAs citados en `CHANGELOG.md` `[4.43.0]` resolubles con `git cat-file -e <sha>^{commit}` | **Yes** — this is the defect | 225 citados, 223 no resolubles, 2026-12-15 en `ee672119`; `python3 scripts/check_changelog_tags.py` no los comprueba |
| `python3 scripts/check_role_artifact.py --owner-commit HEAD` con commits después del sello | **Yes** — this is the defect | exit `1` en `ee672119` ("commit also touches docs/architecture/GITHUB_BROKER_BLUEPRINT.md ..."), 2026-12-15 |
| `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider tests/test_github_broker.py` | **No** — this is a regression to protect | `103 passed`, exit `0`, 2026-12-15 en `ee672119` |
| `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider tests/test_check_dependency_advisories.py` | **No** — this is a regression to protect | `31 passed`, exit `0`, 2026-12-15 en `ee672119` |

---

## Verification

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| `make verify` | exit `0` | exit `2` (D10), 2026-12-15 | n/a: expected is exit `0`, the dry run is the failing control |
| `python3 scripts/check_dependency_advisories.py --check` | exit `0` | exit `2`, 2026-12-15 | n/a: the dry run is the failing control |
| `python3 scripts/check_dependency_advisories.py --check --root <cierre sin webui>` | exit `0`, `[OK] 64 pins, no advisory` | exit `0`, 2026-12-15 (`docs/plans/061_PHASE1_DEBATE.md` H3-M) | árbol actual → exit `2` |
| `python3 scripts/check_github_posture.py --rulesets-json <JSON guardado de repository_ruleset_read>` (o `--rulesets-error <archivo> --accepted-risk-adr <ADR>` si la lectura devuelve el límite de plan) | exit `0` tras los pasos humanos de G-07 | run at close: el script no existe en la base | el mismo comando sobre un JSON cuyo ruleset de `main` no tiene la regla `required_status_checks` → exit `2` (`main ruleset lacks rule required_status_checks`), medido 2026-12-21 (QA61-01); el script no lee los nombres de los checks obligatorios, así que la exigencia de `dependency-advisories` no es medible con él: criterio, lectura humana de los checks requeridos del ruleset en la web |
| `rg -n "broker" agents.md` | sin salida | 2 coincidencias (líneas 121 y 157), exit `0`, 2026-12-15 | el mismo comando en la base → 2 líneas de salida |
| `python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` | exit `0` | exit `0` sobre el borrador `docs/plans/IMPLEMENTATION_PLAN_061.md`, 2026-12-15 | n/a |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `agents.md` | `RA-08` (merge commit) y `RA-09` y fila `devops_agent` neutrales respecto a la herramienta |
| `rules/project_topology.md` | Filas `S-5` |
| `agents/devops_agent.md` | Vía GitHub de hosts |
| `workflows/deployment_workflow.md` | Rama de host; `pr_flow` con merge commit y lectura de logs; `ledger_seal` con el commit de sellado |
| `workflows/close_workflow.md` | Textos de squash (fases 5.5 y 6) |
| `workflows/repository_hardening_workflow.md` | Rulesets, `delete_branch_on_merge`, comprobación de postura y fase 8 de tags |
| `docs/decisions/ADR-0038-github-access.md` | Nuevo (G-08); push del host enmendado por G-15 (re-plan 4) |
| `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | Nuevo |
| `docs/guides/GITHUB_ACCESS_GUIDE.md` | Nuevo |
| `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | Campo `root_commits`, su comprobación, sus rechazos y las citas de línea del broker tras G-14 (G-16, re-plan 5) |
| `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | Regenerado por `scripts/map_workflows.py` |
| `docs/hotfixes/H-010-broker.md` | Cerrado |
| `docs/roadmaps/core/pipeline/021-030-program-queue.md` | Apéndices 061, 062 y 063 |
| `CHANGELOG.md` | Entrada `[Unreleased]` en el cierre, `[4.44.0]` en el despliegue |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| G5: release firmada desde GitHub Actions y retirada del broker | Primera unidad de 062 (humano 2026-12-15) |
| ADR de política de actualizaciones U1-U7, incluida la actualización de versión del binario MCP | 062, tras G5 (`docs/plans/061_PHASE1_DEBATE.md`) |
| Análisis de formato de artefactos | 062 (decisión 2026-11-21, reordenada por D1) |
| Análisis de portabilidad Claude Code / Codex / Cursor, empaquetado como plugin y registro del MCP en Cursor y Codex | 063 (H11) |
| Medición de las 57 filas de la cola, mecanismo de estado, `KI-060-41`, estados de toda la cola | 063 (H1, H5, H6) |
| Fila 2 (`KI-060-14`, coste del bucle de auditoría) | 062, con el análisis de formato (C-05) |
| Fila 3 (`KI-060-23`, instalador de `venv_skillopt`) | 062, con U1-U7 (C-05) |
| Filas 4-6 (registro de `agents-graph`, A/B del grafo, `graph_first_guard.py`) | 063, con la portabilidad (C-05) |
| Fila 8 (`on_commit_msg.py`, `distill.py`) | 063, con el mecanismo de KI (C-05) |
| Filas 11 y 12 (reescritura de historial) | 062, con la retirada del broker: ruta humana documentada (C-05) |
| Fila 14 (`push_tag` deja el tag local; borrado de ramas) | Sin código: `delete_branch_on_merge` (G-07, paso humano en la web sin comprobación automática, D6) cubre el borrado; `push_tag` se retira en 062 |
| SHAs no resolubles de las secciones cerradas de `CHANGELOG.md` (`[4.43.0]` y anteriores) | Historia cerrada; D12 cubre solo desde `[Unreleased]`/`4.44.0` |
| Ejecución real de `skillopt` sin `webui` | `skillopt` no está instalado en `venv_skillopt`; la primera instalación bajo demanda lo comprueba (D8) |
| `F-055-N1` | Sigue abierto; el empaquetado como plugin (063) es su candidato |
| Borrar la rama remota `hotfix/H-010`, aplicar rulesets y `delete_branch_on_merge`, `dependency-advisories` obligatorio tras el merge, `install.py` en el núcleo para la plantilla de G-05, referencia del ticket de purga | Pasos humanos, preparados y explicados en la sesión; `check_github_posture.py` verifica los que tocan GitHub |

---

## Abort criterion

1. **M1 falla**: el token de usuario de la App alcanza un repositorio donde la App no está
   instalada, o uno de los vectores que M1 enumera devuelve el client secret al agente del host
   (el vector `F-055-N1` está registrado como no cerrado y no cuenta).
   El modo `app` sale de 061: G-03, G-04, G-08 y G-13 se construyen solo con `builtin` si M3
   pasa, y el modo `app` (con B1-B4 como alternativa) entra en 062. Si M3 también falla, el
   sprint vuelve a Phase 1.
2. **G-01 mide un vector de escritura del agente sobre `~/.config/agents-github/` que la
   plantilla con G-05 (`denyWrite` y `permissions.deny` `Edit`/`Write`) no cierra**: no se
   registra ningún servidor MCP; vuelve a Phase 1. Medido en G-01 (`0e7842f`): Bash cerrado por
   el sandbox, Write y Edit abiertos en `v4.43.0` y cerrados por G-05; criterio no activado
   (re-plan 3, humano 2026-12-17).
3. **La aceptación falla tras el despliegue**: el host no completa push (paso humano fuera del
   sandbox, D3, re-plan 4), PR y merge con `v4.44.0`, o Write o Edit sobre `~/.config/agents-github/` no devuelve un rechazo literal (G-05). Se abre un hotfix `RA-03` con la medición como entrada; no se re-etiqueta.

M2 no es criterio de aborto: su fallo activa G-14. M3 tampoco, si M1 pasa: su fallo saca el modo
`builtin` de G-03, G-04, G-08 y G-13 y lo registra en el apéndice 062 (C-05).

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | GstMirabal (human, attended chat) |
| **Date** | 2026-12-16 |
| **Plan commit at approval** | `f5d8421b` |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |
| **Re-plan** | 2026-12-16, humano: D2 con dos modos (`app` recomendado, `builtin` opcional); filas P-02, G-01, G-03, G-04, G-08, G-13 y criterio de aborto 1. Aprobado por GstMirabal (human, attended chat) 2026-12-16, plan commit `d169ac4b` |
| **Re-plan 2** | 2026-12-17, humano: modo `app` con client secret en la variable de entorno del registro local (P-02 midió `incorrect_client_credentials` sin secret); filas D2, P-02, G-01, G-04, G-13 y criterio de aborto 1. Aprobado por GstMirabal (human, attended chat) 2026-12-17, plan commit `dc2fe449` |
| **Re-plan 3** | 2026-12-17, humano, tras G-01 (`0e7842f`): criterio de aborto 2 no aplicado porque Write y Edit son los vectores que cierra G-05; repositorio privado Free con opción (a), exit `2` con causa nombrada; filas D6, G-03, G-05, G-06, G-07 y G-13. Aprobado por GstMirabal (human, attended chat) 2026-12-17, plan commit `b4df1884` |
| **Re-plan 4** | 2026-12-18, humano, tras M2 FAIL en G-01 (`0e7842f`) y el hallazgo de G-08 (`0829d43`): en un host el push de rama es un paso humano fuera del sandbox (opción b); broker por host descartado en 061; filas D3, G-10, G-11, G-12, G-13, G-15 (nueva) y criterio de aborto 3. Aprobado por GstMirabal (human, attended chat) 2026-12-18, plan commit `b35d770` |
| **Re-plan 5** | 2026-12-20, humano, tras G-14 (`373c52a`): `push_branch` exige `root_commits` en `config.json` del broker y `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` no lo nombra; filas G-16 (nueva), Cost y Documentary impact. Aprobado por GstMirabal (human, attended chat) 2026-12-20, plan commit `8eec82a4` |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
