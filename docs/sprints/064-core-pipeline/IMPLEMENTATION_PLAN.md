# Implementation Plan: Sprint 064 — host-findings-and-return-circuit

**Canonical path**: `docs/sprints/064-core-pipeline/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/064` · **Base**: `main` at `8016fcb5`
**Status**: `DRAFT`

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
su motivo, y una actualización de pin en un host desechable imprime los ids corregidos.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | El Sprint 064 corrige los hallazgos de los hosts. Codex y Cursor (apéndice 064, filas 1 a 10) pasan al Sprint 067, que va justo después y antes del 065; las filas 11 a 15 van con ellos, sin orden decidido. Petición del humano del 2026-12-30 | Hacer todo en un sprint: las filas de Codex dependen de una instalación que el humano aún no ha autorizado | `grep -n "Sprint 067" docs/roadmaps/core/pipeline/021-030-program-queue.md` → exit 0 |
| D2 | Las citas se corrigen con líneas nuevas en `[Unreleased]`, con el id sin comillas invertidas | Editar `[4.46.0]` y `[4.47.0]`: son secciones selladas. Ampliar el patrón: no llega al host que se actualiza con el script antiguo | Test de R-03 |
| D3 | `scripts/check_changelog_tags.py` gana dos controles: en `[Unreleased]`, `host:` sin un id legible detrás sale con `2`; y cada fila del registro cuya última celda empieza por `Fixed in` exige una cita legible en `CHANGELOG.md`. Subconjunto declarado: no detecta una corrección que el registro no marca como `Fixed in` | Una instrucción en el workflow: es lo que falló en dos versiones seguidas | Test de R-03 |
| D4 | El boot separa la cola: lista las entradas sin veredicto y las aplazadas, y da solo el número de las clasificadas. Clave: `id` más artefacto, porque dos hosts pueden repetir un `id` | Cambiar el `status` en el host: el núcleo no escribe en un host | Test de R-04 |
| D5 | **`H-MCP-1` se corrige retirando el servidor `graphify` de `claude/mcp.json`**, y de los hosts que lo tengan tal como se entregó. `rules/graphify.md` dice que sus herramientas no son una vía de consulta del grafo; los hosts consultan con `scripts/graph_query.py`. Sustituye la condición de `KI-060-33` (apéndice 065, fila 6: esperar a `agents-graph`) | Fijar `mcp` en `requirements-core.txt`: `pip install --dry-run "mcp==2.3.0"` añade 27 paquetes a cada host para un servidor que el framework no usa | Tests de C-01 y C-02 |
| D6 | De las claves contradictorias, `merge` quita `defaultMode: "auto"` solo cuando el host tiene también `disableAutoMode: "disable"`, y lo imprime. Nunca quita `disableAutoMode` | Quitar siempre los valores retirados: borraría un `auto` elegido por el humano, o una restricción | Test de C-03 |
| D7 | `requirements*.txt` y `constraints*.txt` cuentan como código en la gramática de `Repro:`. El replay no instala paquetes: un test que depende de un paquete instalado usa `Repro: manual` | Instalar el manifiesto de cada lado: red y código de terceros dentro de un gate | Test de G-01 |
| D8 | Un commit `test(` con `Repro-repaired: <sha>` permite juzgar ese `fix(` con el test reparado: debe fallar en el padre y pasar en el `fix(`. Solo entonces la línea es `REPAIRED`, que no es violación | Aceptar el trailer sin ejecutar nada: sería una excepción sin prueba | Test de G-04 |
| D9 | Los scripts obligatorios de cada gate se declaran en `config/gate_commands.json`; `check_gate_log.py` exige que las notas de una ronda los nombren todos. Desde el sprint 64 en el núcleo | Leerlos de la prosa de `agents/qa_agent.md`: no es un formato estable | Test de G-05 |
| D10 | Un host fija el sprint desde el que aplica cada regla en `<host-root>/.agents-gate-log.json`; sin ese archivo siguen los números actuales y el mensaje de error nombra el archivo | Deducirlo de la versión instalada: el registro del sprint no guarda con qué versión empezó | Test de G-06 |
| D11 | La segunda etiqueta `remediation-regression` se cuenta por unidad cuando el registro usa la columna `Unit`, y por sprint cuando no. La regla de cadenas A-1 sigue por sprint, que es lo que cuenta su script | Contar siempre por sprint: detiene un bloque por el fallo de otro sin relación | `grep -n "per unit when" rules/qa_and_testing.md` → exit 0 |
| D12 | `S117-quality-audit-tree-sitter-segfault` se rechaza: 116 ejecuciones sobre 150 archivos TSX, ninguna terminada por señal, con `tree-sitter` 0.25.2, la versión fijada. El host tenía 0.26.0, que el framework no fija | Cambiar el recorrido del árbol sin un fallo reproducido | Registro, sección `Sprint 064 intake` |
| D13 | `S117-mcp-create-pr-interactive-form` necesita una medición en un host que solo puede hacer el humano. Con ella, W-03 corrige la guía; sin ella, W-03 no se ejecuta y la fila 37 del apéndice 065 sigue abierta | Escribir la guía a partir del informe del host: la regla del registro exige medir antes | Decisión registrada en `task_scope.md` |
| D14 | La vía base de consulta del grafo es `scripts/graph_query.py`, sin servidor MCP. `rules/graphify.md` gana una tabla que dice qué usar en cada necesidad: relaciones entre símbolos o archivos, contenido, texto literal, pregunta abierta y servidores MCP. `agents-graph` no entra en la base sin la medición de la fila 5 del apéndice 065. Petición del humano del 2026-12-30 | Dejar `graphify` como vía base: medido el 2026-12-30 con la herramienta `affected` (profundidad 1) frente a `graph_query.py dependents`, en caracteres: `upstream_intake.py` 2149 y 93, `_repro_grammar.py` 2551 y 89, `merge_json.py` 7903 y 78; sus 12 definiciones ocupan 8669. El servidor devuelve más datos, y no se midieron sesiones completas | `grep -n "graph_query.py" rules/graphify.md` → exit 0 |
| D15 | El aviso de retirada de `graphify` dice que el grafo se sigue generando con `scripts/graph_update.py` y consultando con `scripts/graph_query.py`, y que quien quiera el servidor lo registre con otro nombre | El aviso genérico `removed retired MCP server`: no dice cómo conservarlo | Test de C-01 |

---

## Work

Orden: las oleadas van en serie. Dentro de una, el orden de las filas.

### Wave 1 — circuito de vuelta

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| R-01 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify: en la sección 066, las filas corregidas en `v4.47.0` pasan a `Fixed in` con su commit | low | `doc_orchestrator` |
| R-02 | `CHANGELOG.md` | modify: D2, una línea en `[Unreleased]` con cada id corregido desde `v4.45.0` | low | `doc_orchestrator` |
| R-03 | `scripts/check_changelog_tags.py` | modify: D3; paired `tests/test_check_changelog_tags.py` | medium | `implementer_agent` |
| R-04 | `scripts/upstream_intake.py` | modify: D4; paired `tests/test_upstream_intake.py` | medium | `implementer_agent` |

### Wave 2 — configuración que recibe el host

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| C-01 | `scripts/merge_json.py` | modify: D5, `graphify` entra en los servidores retirados con todas las formas que entregó la plantilla, y con el aviso de D15; paired `tests/test_merge_json.py` (`H-MCP-1`) | medium | `implementer_agent` |
| C-02 | `claude/mcp.json` | modify: D5, `mcpServers` queda como objeto vacío; paired `tests/test_merge_json.py`, los casos que leen la plantilla real | medium | `implementer_agent` |
| C-03 | `scripts/merge_json.py` | modify: D6; paired `tests/test_merge_json.py` (`S117-merge-keeps-retired-key`) | medium | `implementer_agent` |
| C-04 | `rules/graphify.md` | modify: D14, la tabla de vías; la línea del servidor de la plantilla dice que se retiró | low | `doc_orchestrator` |

### Wave 3 — controles de los gates

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| G-01 | `scripts/_repro_grammar.py` | modify: D7; paired `tests/test_repro_grammar.py` (`H-REPRO-1`) | medium | `implementer_agent` |
| G-02 | `scripts/check_fix_reproduces.py` | modify: imprime cuántos `fix(` del rango no juzgó y por qué; paired `tests/test_check_fix_reproduces.py` (`H-REPRO-1`) | low | `implementer_agent` |
| G-03 | `scripts/check_fix_reproduces.py` | modify: vitest se ejecuta en el directorio más cercano al test que tenga `package.json`; paired `tests/test_check_fix_reproduces.py` (`S116-R6-vitest-root`) | medium | `implementer_agent` |
| G-04 | `scripts/check_fix_reproduces.py` | modify: D8; paired `tests/test_check_fix_reproduces.py` (`S116-N2-R`) | high | `implementer_agent` |
| G-05 | `scripts/check_gate_log.py` | modify: D9, con `config/gate_commands.json` y el recuento de `README.md`; paired `tests/test_check_gate_log.py` (apéndice 065, fila 32) | medium | `implementer_agent` |
| G-06 | `scripts/check_gate_log.py` | modify: D10; paired `tests/test_check_gate_log.py` (`S117-gate-findings-id-tail-and-threshold`, parte 2) | medium | `implementer_agent` |
| G-07 | `scripts/check_readme_counts.py` | modify: solo cuenta como skill un directorio con `SKILL.md`; paired `tests/test_check_readme_counts.py` (`S118-readme-counts-pycache-skill-dirs`) | low | `implementer_agent` |
| G-08 | `rules/qa_and_testing.md` | modify: D8, D9, D10 y D11 (`S116-R7-scope`) | low | `doc_orchestrator` |
| G-09 | `scripts/check_sprint_refs.py` | modify: un id de hallazgo se lee entero, como ya hace `check_gate_log.py`; paired `tests/test_check_sprint_refs.py`. Defecto hallado al validar este plan | low | `implementer_agent` |

### Wave 4 — procedimientos y cola

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| W-01 | `workflows/pipeline_workflow.md` | modify: la Phase 5 dice que ni el botón de un IDE ni una frase genérica de continuar son la aprobación, y que esta cubre el plan y `task_scope.md` de un sprint (`S116-P5`) | low | `doc_orchestrator` |
| W-02 | `workflows/reconciliation_workflow.md` | modify: el commit del ledger toca solo los tres archivos exentos de `scripts/detect_drift.py`; otra edición va en un commit anterior (`S116-reconcile-ledger-only`) | low | `doc_orchestrator` |
| W-03 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify: D13, solo con la medición del humano | low | `doc_orchestrator` |
| W-04 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify: D1, el apéndice 064 pasa a 067 y su mención del servidor `graphify` sigue a D5; estado de las filas 6 y 29 a 39 del apéndice 065 | low | `doc_orchestrator` |
| W-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify: cada hallazgo corregido aquí pasa a `Fixed in` con su commit; sus citas entran en `[Unreleased]` al cierre | low | `doc_orchestrator` |

Radio medido con `python3 scripts/graph_query.py impact <file>`: `_repro_grammar.py` 16 archivos, `merge_json.py` 10,
`upstream_intake.py` 6, `check_gate_log.py` 4, `check_fix_reproduces.py`, `check_changelog_tags.py` y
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
| Scripts obligatorios por gate | script y `config/gate_commands.json` | `scripts/check_gate_log.py`, que ya invocan `scripts/check_role_artifact.py` y `scripts/check_plan_closure.py` |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 22 | Filas de las tablas Work: R 4, C 4, G 9, W 5 |
| Subagents dispatched | hasta 22 de ejecución, más las Phases 2 a 4 y dos gates por oleada | `agent_assignment.md` puede agrupar unidades de texto del mismo asignado |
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
| El aviso de retirada nombra los dos scripts y el registro con otro nombre (C-01) | **Yes** | leído en `_retire_mcp_servers`: un solo texto para todos los servidores |
| Un host sin `mcp` genera y consulta el grafo (C-02) | **No** — protección | Host desechable con `.agents` como submódulo y sin `mcp`: `graph_update.py` creó `graph.json`; `graph_query.py impact backend/a.py` → exit 0, `backend/b.py` |
| `merge` resuelve `auto` junto a `disable` (C-03) | **Yes** | Función `merge` → quedan las dos claves, y la plantilla no trae ninguna |
| `merge` conserva un `auto` sin `disableAutoMode` (C-03) | **No** — protección | leído en `_merge_value`: un valor escalar del host no se toca |
| Un `fix(` que solo cambia `requirements.txt` se juzga (G-01) | **Yes** | Repositorio desechable, `check_fix_reproduces.py --range` → exit 0, `0 fix( commits in range`; control con un `.py`, `1 fix( commits`, `OK` |
| El rango dice cuántos `fix(` no juzgó (G-02) | **Yes** | La misma ejecución no lo dice |
| Vitest en un subdirectorio (G-03) | **Yes** | Función `vitest_problem` con el paquete en `web/` → `no node_modules` |
| Un `fix(` con el test reparado después da `REPAIRED` (G-04) | **Yes** | Repositorio desechable → exit 2, `FAILS_AT_COMMIT` |
| Un trailer cuyo test reparado pasa en el padre sigue siendo violación (G-04) | **Yes** | unverified: el trailer no existe en la base |
| Unas notas que solo nombran `true` se rechazan (G-05) | **Yes** | Función `remediation_findings` → ningún hallazgo; control sin notas, uno |
| Un host fija su primer sprint (G-06) | **Yes** | Constantes `NOTES_FROM`, `FINDINGS_FROM` y `ROUNDS_FROM` → 58, 60 y 62, sin otra fuente |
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
| `python3 scripts/upstream_intake.py` | exit 0; solo lista entradas sin veredicto o aplazadas, y el número de clasificadas | 29 entradas listadas | Los tests de R-04 |
| Actualizar el pin de un host desechable desde `v4.46.0` al commit final, con una etiqueta de prueba | imprime `Ships host findings:` con los ids de R-02 y W-05 | run at close: necesita el commit final | La misma prueba hasta `v4.47.0` no imprime la línea |
| `FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` | exit 0 | run at close: lento; antes de cada gate se ejecuta en cinco partes como máximo | no aplica: se espera un código de salida |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | Sección `Sprint 064 intake` y destino de cada hallazgo corregido |
| `CHANGELOG.md` | Citas legibles de lo corregido desde `v4.45.0` |
| `docs/roadmaps/core/pipeline/021-030-program-queue.md` | Codex y Cursor pasan al 067; filas del apéndice 065 |
| `rules/qa_and_testing.md`, `rules/graphify.md` | D5, D8 a D11, D14 |
| `workflows/pipeline_workflow.md`, `workflows/reconciliation_workflow.md` | Phase 5 y Phase 3 |
| `docs/guides/GITHUB_ACCESS_GUIDE.md` | Solo con la medición de D13 |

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
2. **Retirada del servidor (C-01, C-02).** Si la fusión quita de un host un servidor que el humano había cambiado, se
   revierten las dos unidades y `H-MCP-1` vuelve al humano.
3. **Cualquier unidad.** Si dos rondas seguidas de Phase 7 abren un `S0`-`S2` en ella, se para y se replanifica con
   el humano.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | pending |
| **Date** | pending |
| **Plan commit at approval** | pending |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
