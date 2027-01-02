# Implementation Plan: Sprint 064 — host-findings-and-return-circuit

**Canonical path**: `docs/sprints/064-core-pipeline/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/064` · **Base**: `main` at `8016fcb5`
**Status**: `EXECUTING` (approved by the human on 2026-12-30)

> Authored at Phase 1 (Planning) by `principal_agent`, extracted to this path at
> Phase 3, and **committed before Phase 5 approves it**: `agents.md §2 triple_lock`
> names the approved Implementation Plan as its first lock, and a lock cannot close
> over an artifact that does not exist.
>
> Spanish is permitted in this document (`agents.md §1 user_chat`). Every other
> pipeline artifact is English.

---

## Context

Mediciones del 2026-12-30 sobre `8be955a6` (`main` en `8016fcb5` más cinco commits de documentación).

1. **El boot lista 29 hallazgos de dos hosts como `drafted`** (`python3 scripts/upstream_intake.py`). De ellos, 14 ya
   están resueltos, 12 esperan en el apéndice 065 y 3 no tenían veredicto.
2. **El aviso de vuelta al host no funciona**. `HOST_CITATION` de `scripts/sync_agents_pin.py` lee `host:<id>`. La
   sección `[4.47.0]` escribe el id entre comillas invertidas: seis ids citados, cero leídos. `[4.46.0]` no cita los
   tres que corrigió. El host ejecuta el script de su versión instalada, así que cambiar el patrón no arregla la
   próxima actualización: hay que cambiar el texto. Los dos hosts tienen instaladas `v4.44.0` y `v4.46.0`.
3. **El boot no compara la cola con los veredictos del registro**, por eso no distingue lo nuevo de lo clasificado.
4. **Intake**. Canal A: tres entradas nuevas, con veredicto en la sección `Sprint 064 intake` de
   `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`. Canal B: cola vacía (la búsqueda `is:issue is:open` de la API
   pública da `total_count: 0`). Canal C: no comprobado, la API pública no lo muestra.

El sprint termina cuando cada hallazgo del canal A tiene un veredicto, los aceptados están corregidos o aplazados con
su motivo, y la función que avisa al host devuelve los ids corregidos.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | El Sprint 064 corrige los hallazgos de los hosts. Codex y Cursor (apéndice 064, filas 1 a 10) pasan al Sprint 067, que va justo después y antes del 065; las filas 11 a 15 van con ellos, sin orden decidido. Petición del humano del 2026-12-30 | Hacer todo en un sprint: las filas de Codex dependen de una instalación que el humano aún no ha autorizado | `grep -n "Sprint 067" docs/roadmaps/core/pipeline/021-030-program-queue.md` → exit 0 |
| D2 | Las citas se corrigen con líneas nuevas en `[Unreleased]`, con el id sin comillas invertidas | Editar `[4.46.0]` y `[4.47.0]`: son secciones selladas. Ampliar el patrón: no llega al host que se actualiza con el script antiguo | Test de R-03 |
| D3 | `scripts/check_changelog_tags.py` gana dos controles: en `[Unreleased]`, `host:` sin un id legible detrás sale con `2`; y cada fila del registro cuya última celda empieza por `Fixed in` exige una cita legible en `CHANGELOG.md`. Subconjunto declarado: no detecta una corrección que el registro no marca como `Fixed in` | Una instrucción en el workflow: es lo que falló en dos versiones seguidas | Test de R-03 |
| D4 | El boot separa la cola: lista las entradas sin veredicto y las aplazadas, y da solo el número de las clasificadas. Clave: `id` más artefacto, porque dos hosts pueden repetir un `id`. Si una clave tiene varias filas en el registro, vale la última del archivo | Cambiar el `status` en el host: el núcleo no escribe en un host | Test de R-04 |
| D5 | **`H-MCP-1` se corrige retirando el servidor `graphify` de `claude/mcp.json`**, y de los hosts cuya entrada, sin contar `description`, sea igual a una de las tres que creó el framework: las dos de la plantilla (con `-I` delante y sin él) y la que dejó una fusión antigua, con `-I` al final. Las dos últimas ejecutan fuera del sandbox un paquete `graphify/` que esté en la raíz del host; hoy la fusión las repara, y sin esta retirada quedarían. Cualquier otra entrada, como una con `env`, se conserva con un aviso, que añade que no está aislada cuando lanza `graphify.serve` y su primer argumento no es `-I`. `rules/graphify.md` dice que sus herramientas no son una vía de consulta del grafo; los hosts consultan con `scripts/graph_query.py`. Sustituye la condición de `KI-060-33` (apéndice 065, fila 6: esperar a `agents-graph`) | Fijar `mcp` en `requirements-core.txt`: `pip install --dry-run "mcp==2.3.0"` añade 27 paquetes a cada host para un servidor que el framework no usa | Tests de C-01 y C-02 |
| D6 | El instalador ya quita `disableAutoMode` antes de la fusión (`prune_retired_keys` de `scripts/install.py`) y deja `defaultMode: "auto"` sin su restricción. Cuando el host tiene las dos claves, quita también `auto` y lo imprime. Un `auto` sin `disableAutoMode` se conserva: no se distingue de una elección del humano, y ese es el límite para un host que ya pasó por `v4.43.0`: W-06 y W-05 lo dicen y dan el paso manual, borrar `defaultMode: "auto"` si el humano no lo eligió | Hacerlo en `scripts/merge_json.py`: cuando llega allí, la segunda clave ya no está. Quitar siempre `auto`: borraría una elección del humano | Test de C-03, por `merge_into` |
| D7 | `requirements*.txt` y `constraints*.txt` cuentan como código en la gramática de `Repro:`. El replay no instala paquetes: un test que depende de un paquete instalado usa `Repro: manual` | Instalar el manifiesto de cada lado: red y código de terceros dentro de un gate | Test de G-01 |
| D8 | Un commit `test(` con `Repro-repaired: <sha>` permite juzgar ese `fix(` con el test reparado: debe fallar en el padre y pasar en el `fix(`. Solo entonces la línea es `REPAIRED`, que no es violación | Aceptar el trailer sin ejecutar nada: sería una excepción sin prueba | Test de G-04 |
| D9 | Los scripts obligatorios de cada gate se declaran en `config/gate_commands.json`; `check_gate_log.py` exige que las notas de una ronda los nombren todos. QA: `check_fix_reproduces.py`, `check_remediation_chain.py` y `graph_battery.py`; Tester: `pytest`. Se compara el nombre del script, sin la ruta, así que valen las formas `scripts/` y `.agents/scripts/`. En el núcleo, desde el sprint 64; en un host, solo si `.agents-gate-log.json` (D10) le fija un sprint | Leerlos de la prosa de `agents/qa_agent.md`: no es un formato estable | Test de G-05 |
| D10 | Un host fija el sprint desde el que aplica cada regla en `<host-root>/.agents-gate-log.json`, que leen `check_gate_log.py` y `check_role_artifact.py` con la misma función; sin ese archivo siguen los números actuales y el mensaje de error nombra el archivo | Deducirlo de la versión instalada: el registro del sprint no guarda con qué versión empezó | Tests de G-06 y G-11 |
| D11 | La segunda etiqueta `remediation-regression` se cuenta por unidad cuando el registro usa la columna `Unit`, y por sprint cuando no. La regla de cadenas A-1 sigue por sprint, que es lo que cuenta su script | Contar siempre por sprint: detiene un bloque por el fallo de otro sin relación | `grep -n "per unit when" rules/qa_and_testing.md` → exit 0 |
| D12 | `S117-quality-audit-tree-sitter-segfault` se rechaza: 116 ejecuciones sobre 150 archivos TSX, ninguna terminada por señal, con `tree-sitter` 0.25.2, la versión fijada. El host tenía 0.26.0, que el framework no fija | Cambiar el recorrido del árbol sin un fallo reproducido | Registro, sección `Sprint 064 intake` |
| D13 | `S117-mcp-create-pr-interactive-form` necesita una medición en un host que solo puede hacer el humano. Con ella, W-03 corrige la guía; sin ella, W-03 no se ejecuta y la fila 37 del apéndice 065 sigue abierta | Escribir la guía a partir del informe del host: la regla del registro exige medir antes | Decisión registrada en `task_scope.md` |
| D14 | La vía base de consulta del grafo es `scripts/graph_query.py`, sin servidor MCP. `rules/graphify.md` gana una tabla que dice qué usar en cada necesidad: relaciones entre símbolos o archivos, contenido, texto literal, pregunta abierta y servidores MCP. `agents-graph` no entra en la base sin la medición de la fila 5 del apéndice 065. Petición del humano del 2026-12-30 | Dejar `graphify` como vía base: medido el 2026-12-30 con la herramienta `affected` (profundidad 1) frente a `graph_query.py dependents`, en caracteres: `upstream_intake.py` 2149 y 93, `_repro_grammar.py` 2551 y 89, `merge_json.py` 7903 y 78; sus 12 definiciones ocupan 8669. El servidor devuelve más datos, y no se midieron sesiones completas | `grep -n "Which graph route" rules/graphify.md` → exit 0; en la base, exit 1 |
| D15 | El aviso de retirada de `graphify` dice que el grafo se sigue generando con `scripts/graph_update.py` y consultando con `scripts/graph_query.py`, y que quien quiera el servidor lo registre con otro nombre y con `-I` como primer argumento | El aviso genérico `removed retired MCP server`: no dice cómo conservarlo | Test de C-01 |
| D16 | El chat lleva por título el sprint o el hotfix. Lo forma una función de `scripts/session_state.py`. `open-sprint` usa el número y el `current_sprint.name` que deja en el estado, sin mirar la rama, y lo imprime también cuando el sprint ya estaba abierto. El boot usa la rama del proyecto que contiene `docs/active_state.json`, que en un host no es la de `.agents`: en `ai-sprint/064`, `Sprint 064 · <nombre>` si el estado tiene ese sprint, y si no `Sprint 064`; en `hotfix/H-007`, `Hotfix H-007`; en otra rama, ninguno. Sin nombre en el estado, `Sprint 064`. El boot y `open-sprint` lo imprimen, y el agente lo aplica si su herramienta permite renombrar la sesión; si no, muestra el texto. En Cursor, la norma `01-chat-title.mdc` que escribe `scripts/cursor_adapter.py` pasa de pedir el nombre de la rama a pedir este mismo formato; varios sprints en un chat se unen con ` + ` (decisión del humano del 2026-12-30). Petición del humano del 2026-12-30; medido ese día en la app de escritorio: la sesión de este sprint quedó renombrada | Solo una instrucción escrita: cada agente inventaría su formato. Un gancho que cambie el título: no se ha medido si existe. Límite: un hotfix creado a mitad de sesión se nombra en el siguiente boot | Tests de T-01, T-02 y T-05 |

---

## Work

Orden: las oleadas van en serie. Dentro de una, el orden de las filas. Antes de R-01, la sección `Sprint 064 intake` del registro, ya escrita, se guarda en su propio commit.

### Wave 1 — circuito de vuelta

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| R-01 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify: en la sección 066, las filas corregidas en `v4.47.0` pasan a `Fixed in` con su commit | low | `doc_orchestrator` |
| R-02 | `CHANGELOG.md` | modify: D2, una línea en `[Unreleased]` con el id de cada fila del registro cuya última celda empieza por `Fixed in` | low | `doc_orchestrator` |
| R-03 | `scripts/check_changelog_tags.py` | modify: D3; paired `tests/test_check_changelog_tags.py` | medium | `implementer_agent` |
| R-04 | `scripts/upstream_intake.py` | modify: D4; paired `tests/test_upstream_intake.py` | medium | `implementer_agent` |

### Wave 2 — configuración que recibe el host

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| C-01 | `scripts/merge_json.py` | modify: D5, `graphify` entra en los servidores retirados con las tres formas de D5 y comparación de la entrada entera, y con los avisos de D5 y D15; paired `tests/test_merge_json.py` (`H-MCP-1`) | medium | `implementer_agent` |
| C-02 | `claude/mcp.json` | modify: D5, `mcpServers` queda como objeto vacío; paired `tests/test_mcp_template.py` (copia revisada vacía y mutaciones que no dependen de `graphify`) y los casos de `tests/test_merge_json.py` que leen la plantilla real | medium | `implementer_agent` |
| C-03 | `scripts/install.py` | modify: D6; paired `tests/test_install.py`, por `merge_into` (`S117-merge-keeps-retired-key`) | medium | `implementer_agent` |
| C-04 | `rules/graphify.md` | modify: D14, la tabla de vías; la línea del servidor de la plantilla dice que se retiró; una fila nueva, `Vendored MCP example`, avisa de que el ejemplo de `skills/graphify/SKILL.md` no lleva `-I` y de que un registro lo pone como primer argumento (esa skill es de un tercero y no se edita) | low | `doc_orchestrator` |
| C-05 | `rules/project_topology.md` | modify: la fila `N3` deja de apoyarse en el `-I` del servidor de la plantilla, que ya no existe, y dice que un host que lo registre conserve `-I` | low | `doc_orchestrator` |

### Wave 3 — controles de los gates

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| G-01 | `scripts/_repro_grammar.py` | modify: D7; paired `tests/test_repro_grammar.py` (`H-REPRO-1`) | medium | `implementer_agent` |
| G-02 | `scripts/check_fix_reproduces.py` | modify: imprime cuántos `fix(` del rango no juzgó y por qué; paired `tests/test_check_fix_reproduces.py` (`H-REPRO-1`) | low | `implementer_agent` |
| G-03 | `scripts/check_fix_reproduces.py` | modify: vitest se ejecuta en el directorio más cercano al test que tenga `package.json`, y toma y enlaza el `node_modules` de ese directorio; paired `tests/test_check_fix_reproduces.py` (`S116-R6-vitest-root`) | medium | `implementer_agent` |
| G-04 | `scripts/check_fix_reproduces.py` | modify: D8; paired `tests/test_check_fix_reproduces.py` (`S116-N2-R`) | high | `implementer_agent` |
| G-05 | `scripts/check_gate_log.py` | modify: D9, con `config/gate_commands.json` y el recuento de `README.md`; paired `tests/test_check_gate_log.py` (apéndice 065, fila 32) | medium | `implementer_agent` |
| G-06 | `scripts/check_gate_log.py` | modify: D10; paired `tests/test_check_gate_log.py` (`S117-gate-findings-id-tail-and-threshold`, parte 2) | medium | `implementer_agent` |
| G-07 | `scripts/check_readme_counts.py` | modify: solo cuenta como skill un directorio con `SKILL.md`; paired `tests/test_check_readme_counts.py` (`S118-readme-counts-pycache-skill-dirs`) | low | `implementer_agent` |
| G-08 | `rules/qa_and_testing.md` | modify: D8, D9, D10 y D11 (`S116-R7-scope`) | low | `doc_orchestrator` |
| G-09 | `scripts/check_sprint_refs.py` | modify: un id de hallazgo se lee entero, como ya hace `check_gate_log.py`; paired `tests/test_check_sprint_refs.py`. Defecto hallado al validar este plan | low | `implementer_agent` |
| G-10 | `rules/code_craft.md` | modify: la definición de código (D7), el directorio de vitest (G-03) y `REPAIRED` (D8) en la sección 6 | low | `doc_orchestrator` |
| G-11 | `scripts/check_role_artifact.py` | modify: D10, la regla de rondas usa el sprint que fija el host; paired `tests/test_check_role_artifact.py` | medium | `implementer_agent` |

### Wave 4 — procedimientos, título del chat y cola

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `workflows/pipeline_workflow.md` | modify: la Phase 5 dice que ni el botón de un IDE ni una frase genérica de continuar son la aprobación, y que esta cubre el plan y `task_scope.md` de un sprint (`S116-P5`) | low | `doc_orchestrator` |
| W-02 | `workflows/reconciliation_workflow.md` | modify: el commit del ledger toca solo los tres archivos exentos de `scripts/detect_drift.py`; otra edición va en un commit anterior (`S116-reconcile-ledger-only`) | low | `doc_orchestrator` |
| W-07 | `workflows/pipeline_workflow.md` | modify: la fila de la Phase 6 dice que, en el núcleo y con despacho en serie, la sesión principal ejecuta `bash tests/test_installer.sh` después del commit de cada unidad y no despacha la siguiente hasta que salga con `0`. Las unidades de texto que comparten un despacho cuentan como una: el test se ejecuta después del último commit del grupo. No hay lista de archivos: el test tarda 14 segundos (medido el 2026-12-30). Si falla una aserción que describe el comportamiento que el plan sustituye, `implementer_agent` la corrige en un commit `test(` propio; si falla otra, el asignado de la unidad corrige el cambio, y no el test, en un commit nuevo. Un lote en paralelo no cambia: su `make verify` del paso 4 ya ejecuta ese test (`KI-064-2`) | low | `doc_orchestrator` |
| W-08 | `workflows/start_workflow.md` | modify: D14, el paso `read_graph` deja de ofrecer `MCP/CLI`: genera con `scripts/graph_update.py` y consulta con `scripts/graph_query.py` (`KI-064-4`) | low | `doc_orchestrator` |
| W-03 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify: D13, solo con la medición del humano | low | `doc_orchestrator` |
| W-04 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify: D1, el apéndice 064 pasa a 067, y bajo el título antiguo queda una línea que lleva al nuevo, porque ADR-0041 y ADR-0042 lo nombran; su mención de `graphify` sigue a D5, y la fila 4 anota que un host de Cursor lo pierde sin aviso; estado de las filas 6 y 29 a 39 del apéndice 065 | low | `doc_orchestrator` |
| T-01 | `scripts/session_state.py` | modify: D16, la función del título y su línea en `open-sprint`; paired `tests/test_session_state.py` | low | `implementer_agent` |
| T-02 | `scripts/session_start.py` | modify: D16, la línea del título en el informe del boot; paired `tests/test_session_start.py` | low | `implementer_agent` |
| T-03 | `commands/start.md` | modify: D16, aplicar el título que imprime el boot | low | `doc_orchestrator` |
| T-04 | `workflows/pipeline_workflow.md` | modify: D16, la Phase 3 aplica el título que imprime `open-sprint` | low | `doc_orchestrator` |
| T-05 | `scripts/cursor_adapter.py` | modify: D16, la norma del título para Cursor usa el formato común; paired `tests/test_cursor_adapter.py` | low | `implementer_agent` |
| W-06 | `CHANGELOG.md` | modify: cita en `[Unreleased]` cada hallazgo corregido en este sprint; va antes de W-05, porque D3 la exige | low | `doc_orchestrator` |
| W-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify: cada hallazgo corregido aquí pasa a `Fixed in` con su commit | low | `doc_orchestrator` |

Radio medido con `python3 scripts/graph_query.py impact <file>`: `_repro_grammar.py` 16 archivos, `merge_json.py` 10,
`upstream_intake.py` 6, `install.py` 6, `check_gate_log.py` 4, `check_role_artifact.py` 1, `session_start.py` 0, `check_fix_reproduces.py`, `check_changelog_tags.py` y
`check_readme_counts.py` 1 cada uno. No se midió el de los archivos que no son scripts.

---

## Dependencies

None. D5 evita 27 paquetes.

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| Control de las citas `host:<id>` | script | `Makefile` `verify`, por `scripts/check_changelog_tags.py` |
| Cola del boot separada por veredicto | script | `scripts/session_start.py --boot` |
| Título de la sesión | script; lo aplica el agente con la herramienta de su harness | `scripts/session_start.py --boot` y `scripts/session_state.py open-sprint` |
| Scripts obligatorios por gate | script y `config/gate_commands.json` | `scripts/check_gate_log.py`, que ya invocan `scripts/check_role_artifact.py` y `scripts/check_plan_closure.py` |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 33 | Filas de las tablas Work: R 4, C 5, G 11, T 5, W 8 |
| Subagents dispatched | hasta 33 de ejecución, más las Phases 2 a 4 y dos gates por oleada | `agent_assignment.md` puede agrupar unidades de texto del mismo asignado |
| Prior session ratio | 2.5 en esta sesión, con 202621 tokens de contexto | `python3 scripts/session_cost.py --bound` |

La sesión se suspende al menos al final de cada oleada.

---

## Tests

"Función" indica una llamada directa a la función en la base, que no tiene código de salida.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Una cita con comillas invertidas en `[Unreleased]` se rechaza (R-03) | **Yes** | `python3 scripts/check_changelog_tags.py` → exit 0 con tres líneas mal citadas en `[4.47.0]`; `HOST_CITATION.findall` sobre esa sección → lista vacía, con seis ids escritos |
| Una fila `Fixed in` sin cita se rechaza (R-03) | **Yes** | El mismo comando → exit 0, y ningún `H-GRAPH` ni `H-STATE` aparece en `CHANGELOG.md` |
| La cola separa lo clasificado (R-04) | **Yes** | `python3 scripts/upstream_intake.py` → 29 entradas en una sola lista |
| Un host pierde el servidor `graphify` tal como se entregó y conserva uno modificado (C-01, C-02) | **Yes** | Entorno creado solo con `requirements-core.txt`: `python -I -m graphify.serve graphify-out/graph.json` → exit 1, `No module named 'mcp'`; control con `mcp` instalado, exit 0 |
| El aviso de retirada nombra los dos scripts, el registro con otro nombre y `-I` (C-01) | **Yes** | leído en `_retire_mcp_servers`: un solo texto para todos los servidores |
| La entrada con `-I` al final se retira (C-01, C-02) | **Yes**: hoy la fusión la sustituye por la entrada aislada, y el test pide que no quede ninguna | Directorio temporal con un `graphify/serve.py` local: `python -m graphify.serve g.json -I` ejecuta el archivo local; con `-I` delante, no |
| Una entrada conservada y sin aislar lo dice en su aviso (C-01) | **Yes** | leído en `_retire_mcp_servers`: el aviso de una entrada conservada no mira sus argumentos |
| Un host sin `mcp` genera y consulta el grafo (C-02) | **No** — protección | Host desechable con `.agents` como submódulo y sin `mcp`: `graph_update.py` creó `graph.json`; `graph_query.py impact backend/a.py` → exit 0, `backend/b.py` |
| Un host con `auto` y `disable` queda sin ninguna de las dos (C-03) | **Yes** | Función `merge_into` con la plantilla real, en un directorio temporal → queda `defaultMode: auto` y `disableAutoMode` desaparece |
| Un `auto` sin `disableAutoMode` se conserva (C-03) | **No** — protección | leído en `prune_retired_keys`: solo toca `disableAutoMode` |
| Un `fix(` que solo cambia `requirements.txt` se juzga (G-01) | **Yes** | Repositorio desechable, `check_fix_reproduces.py --range` → exit 0, `0 fix( commits in range`; control con un `.py`, `1 fix( commits`, `OK` |
| El rango dice cuántos `fix(` no juzgó (G-02) | **Yes** | La misma ejecución no lo dice |
| Vitest en un subdirectorio (G-03) | **Yes** | Función `vitest_problem` con el paquete en `web/` → `no node_modules` |
| Un `fix(` con el test reparado después da `REPAIRED` (G-04) | **Yes** | Repositorio desechable → exit 2, `FAILS_AT_COMMIT` |
| Un trailer cuyo test reparado pasa en el padre sigue siendo violación (G-04) | **No** — protección | leído en `judge`: la base no lee ese trailer y ya da la violación |
| Unas notas que solo nombran `true` se rechazan (G-05) | **Yes** | Función `remediation_findings` → ningún hallazgo; control sin notas, uno |
| Un host fija su primer sprint (G-06) | **Yes** | Constantes `NOTES_FROM`, `FINDINGS_FROM` y `ROUNDS_FROM` → 58, 60 y 62, sin otra fuente |
| El control de rondas de `check_role_artifact.py` usa el sprint del host (G-11) | **Yes** | leído en la línea 476: compara con la constante `ROUNDS_FROM` |
| `open-sprint` imprime el título al abrir y al repetir, con nombre y sin él, también en `main` (T-01) | **Yes** | `open-sprint --id 64 --name ...` ejecutado el 2026-12-30: ninguna línea de título |
| El boot da el título de la rama: sprint del estado, sprint que no está en el estado, hotfix, otra rama, y un host cuyo `.agents` está en otra rama (T-02) | **Yes** | `session_start.py --boot` ejecutado el 2026-12-30: ninguna línea de título |
| La norma de Cursor pide el formato común y no el nombre de la rama (T-05) | **Yes** | leído en `_write_chat_title_rule`: pide `ai-sprint/034` |
| Un directorio con solo bytecode no cuenta como skill (G-07) | **Yes** | Clon desechable → exit 2, 31 declaradas y 32 contadas; control sin él, exit 0 |
| El final de un id de host no se lee como un hallazgo propio (G-09) | **Yes** | `python3 scripts/check_sprint_refs.py --current-sprint` con el borrador de este plan, que citaba el id de la fila 32 → exit 2, pide una fila para sus cuatro últimos caracteres; sin esa cita, exit 0 |

---

## Verification

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| `python3 scripts/check_changelog_tags.py` | exit 0 | exit 0, `50 cited SHAs resolved` | Los tests de R-03 |
| `python3 scripts/verify_references.py` | exit 0 | exit 0 | no aplica: se espera un código de salida |
| `python3 scripts/check_sprint_refs.py --current-sprint` | exit 0 | exit 0 | El borrador con la cita de la fila 32: exit 2 |
| `python3 scripts/check_readme_counts.py` | exit 0 | exit 0, 31 skills | Clon con un directorio de solo bytecode: exit 2 |
| `python3 scripts/check_host_terms.py` | exit 0 | exit 0, `0 findings in 998 files` | no aplica: se espera un código de salida |
| `grep -n "graphify.serve" claude/mcp.json` | no output | una línea, la 8: es el defecto que quita C-02 | La misma orden en la base imprime la línea 8 |
| `grep -n "Vendored MCP example" rules/graphify.md` | exit 0 | exit 1: la regla no avisa del ejemplo | no aplica: se espera un código de salida |
| `grep -n "test_installer.sh" workflows/pipeline_workflow.md` | exit 0 | exit 1: el workflow no nombra el test (W-07) | no aplica: se espera un código de salida |
| `grep -n "graph_query.py" workflows/start_workflow.md` | exit 0 | exit 1: el paso no nombra la vía de consulta (W-08) | no aplica: se espera un código de salida |
| `grep -n "MCP/CLI" workflows/start_workflow.md` | no output | una línea, la 26: es el defecto que quita W-08 | La misma orden en la base imprime la línea 26 |
| `python3 scripts/upstream_intake.py` | exit 0; solo lista entradas sin veredicto o aplazadas, y el número de clasificadas | 29 entradas listadas | Los tests de R-04 |
| `python3 -c "import sys; sys.path.insert(0, 'scripts'); from pathlib import Path; from sync_agents_pin import shipped_host_ids as s; print(s(Path('.'), 'v4.46.0', 'HEAD'))"` | la lista con los ids de R-02 y W-06 | lista vacía: es el defecto. No prueba la actualización entera, que exige una etiqueta firmada por el humano | La misma orden de `v4.46.0` a `v4.47.0` da la lista vacía |
| `FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` | exit 0 | run at close: lento; antes de cada gate se ejecuta en cinco partes como máximo | no aplica: se espera un código de salida |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | Sección `Sprint 064 intake` y destino de cada hallazgo corregido |
| `CHANGELOG.md` | Citas legibles de lo corregido desde `v4.45.0` |
| `docs/roadmaps/core/pipeline/021-030-program-queue.md` | Codex y Cursor pasan al 067; filas del apéndice 065 |
| `rules/qa_and_testing.md`, `rules/graphify.md`, `rules/code_craft.md`, `rules/project_topology.md` | D5, D8 a D11, D14 |
| `workflows/pipeline_workflow.md`, `workflows/reconciliation_workflow.md`, `workflows/start_workflow.md` | Phase 5, Phase 6 y título del chat; Phase 3; paso `read_graph` |
| `docs/guides/GITHUB_ACCESS_GUIDE.md` | Solo con la medición de D13 |
| `commands/start.md` | Título del chat |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| Codex y Cursor, rotación de la clave de firma y política de actualización de harness (apéndice 064, filas 1 a 15) | Sprint 067 (D1); W-04 mueve las filas |
| Filas 1 a 5, 7 a 28 y 40 a 44 del apéndice 065, que no son hallazgos de un host | Siguen en el apéndice 065 |
| `F-055-N1`: procesos fuera del sandbox | Sigue abierto; ninguna unidad de este sprint lo cierra |
| Cambiar el `status` de las entradas en cada host | El núcleo no escribe en un host; lo hace el humano o la sesión del host tras actualizar |

---

## Abort criterion

1. **`Repro-repaired` (G-04).** Si un `fix(` cuyo test no reproduce el defecto obtiene `REPAIRED` en alguna prueba de
   un gate, se revierte y no se remedia una segunda vez.
2. **Retirada del servidor (C-01, C-02).** Si la fusión quita de un host un servidor que el humano había cambiado, o deja una de las tres formas de D5, se
   revierten las dos unidades y `H-MCP-1` vuelve al humano.
3. **Cualquier unidad.** Si dos rondas seguidas de Phase 7 abren un `S0`-`S2` en ella, se para y se replanifica con
   el humano.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | the human |
| **Date** | 2026-12-30 |
| **Plan commit at approval** | `4be76b69` (31 units); `0c2c5f6c` for the added units W-07 and W-08, approved by the human on 2026-12-30 |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
