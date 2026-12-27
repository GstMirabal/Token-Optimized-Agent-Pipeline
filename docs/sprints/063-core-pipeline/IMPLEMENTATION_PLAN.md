# Implementation Plan: Sprint 063 — host-findings-and-harness-policy

**Canonical path**: `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/063` · **Base**: `main` at `6889f52f`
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

Las mediciones de esta sección se hicieron el 2026-12-26 sobre `6889f52f`, en repositorios desechables.
Los comandos están en `Tests`.

1. **Este sprint parte de cinco defectos `S0` publicados en `v4.45.0` y cierra tres.** Los cinco se reprodujeron. No son todos
   los publicados: los demás que halló la auditoría están en la tabla KI de `SPRINT_LOG.md`, con su destino.
   - `KI-062-39`: unos archivos de git plantados hacen que el hook de commit ejecute un programa ajeno, en
     un host anidado o normal. Sigue abierto y sale al apéndice 066 (D2).
   - `KI-062-40`: tres comandos escriben o borran archivos fuera del proyecto a través de un enlace (S-03 a S-06).
   - RV-63-4, de la misma familia: el instalador escribe a través de un `.mcp.json` o unos ajustes enlazados
     (`KI-063-8`). Sigue abierto y sale al apéndice 066 (D15).
   - `KI-063-1`: el control de secretos no lee un archivo con nombre NFD (S-10).
   - `KI-063-2`: el control de secretos lee el sustituto que fija `git replace`, no lo que guarda el commit (S-10).
2. **Un host del mantenedor informó de cuatro defectos** por el canal A, con pin `v4.44.0`. Tres siguen
   presentes y uno quedó corregido en el 062. Los veredictos están en D4.
   El boot no los mostró: faltaba `.upstream_hosts.json` y lo dijo en una línea informativa. El canal B
   está vacío (la búsqueda `is:issue` de la API pública da `total_count: 0`). El canal C (avisos privados)
   no se comprobó: la API pública no lo muestra.
3. **Quedan siete defectos menores del 062** en el apéndice 063 (filas 6 a 8 y 11 a 14). Los seis de
   código se reprodujeron; el de la fila 6 es un texto que contradice al código.
4. **Falta la política sobre los harness** (U1-U7, `docs/plans/061_PHASE1_DEBATE.md`). Sin ella no se
   puede limpiar `agents.md` (20154 bytes con `wc -c agents.md`; objetivo 20000), ni decidir cómo se
   reparte el framework en Codex y Cursor, que es el trabajo del 064.

Al terminar: las escrituras a través de un enlace que nombran S-03 a S-06 no se reproducen, `KI-063-1` y
`KI-063-2` están cerrados, `KI-062-39` y las escrituras de `scripts/install.py` tienen sprint propio con su diseño escrito (D2, D15), los hallazgos del host tienen veredicto y corrección, y el
064 empieza con decisiones escritas.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Alcance: las filas 1 a 3, 5 a 8 y 10 a 14 del apéndice 063 y los hallazgos del host. Orden: seguridad, host, defectos, política, análisis. La fila 4 (rotación de la clave) pasa al 064 (humano, 2026-12-26) y la fila 9 al 066 (D2) | El orden del apéndice, con la política primero: deja las escrituras a través de un enlace publicadas mientras se escribe un ADR. La fila 4 ahora: el host que informó tenía el pin `v4.44.0`, y la rotación exige que los hosts usen antes `v4.45.0` | n/a: decisión de alcance |
| D2 | `KI-062-39` sale a un sprint propio, apéndice 066, que escribe C-01. Orden propuesto: 063, 066, 064; el humano lo confirma al aprobar el plan. Alcanza a un host anidado (`.git` plantado) y a un host normal (`.git/commondir` plantado, o un repositorio bare en la raíz sin `.git/HEAD`); si el sandbox deja al agente escribir esos archivos es `not measured`. Cuatro rondas de auditoría abrieron defectos `S0`-`S2` en su diseño, y el humano fijó el 2026-12-26 que un `S0`-`S2` en la ronda 4 lo sacaba de este sprint. El defecto sigue abierto y publicado hasta entonces. `docs/sprints/063-core-pipeline/COMMIT_HOOK_ISOLATION_DRAFT.md` guarda el diseño corregido y el prototipo | Seguir remediando aquí: retrasa las demás unidades. Fijar solo `core.fsmonitor=false`: cierra un vector suelto (`RA-19` (2)) | `rg -c "^## Appendix — Sprint 066" docs/roadmaps/core/pipeline/021-030-program-queue.md` → 1 (en la base, exit 1) |
| D3 | Las escrituras y los borrados de `cursor_adapter.py`, `session_start.py` y `loop_guard.py` pasan por `hooks/safe_write.py`, que gana una función de borrado. Efecto aceptado: un archivo de `.cursor/` o un lock del bridge de solo lectura se reemplaza, porque `safe_write` renombra sobre el destino; en la base la instalación falla ante un archivo de `.cursor/` y lo conserva; un lock ya lo reemplaza, y solo el refresco del lock en el boot lo conserva | Comprobar `is_symlink()` antes de escribir: el enlace puede cambiar entre la comprobación y la escritura | `rg -n -e "write_text" -e "\.unlink\(" scripts/cursor_adapter.py scripts/loop_guard.py scripts/session_start.py` → exit 1; `tests/test_hook_writes.py` → exit 0 |
| D4 | Veredictos: `H-GRAPH-1` accept, `H-GRAPH-3` accept, `H-STATE-1` accept, `H-GRAPH-2` merge con `RV-62-68`, corregido en `2e907e3e` | Aceptar los cuatro: `H-GRAPH-2` ya no se reproduce | Los tests de H-01, H-03 y H-04 → exit 0 |
| D5 | En un host, Gate 1 exige `graph_battery.py` solo si el diff cambia el pin de `.agents`. Si no, informa de su exit code y no rechaza. El cambio de pin se mide con `git diff --quiet <base>..HEAD -- .agents` (exit 1: cambió). El boot avisa cuando falta el grafo del submódulo e imprime el comando para el humano | Pasar la batería al grafo del host: sus 14 casos nombran archivos del framework. El resto de `KI-062-21` sigue en el 065 | El test de H-01 → exit 0 |
| D6 | Una búsqueda que el hook bloqueó no cuenta como infracción: el `tool_result` de su mismo `tool_use_id` tiene `is_error` y empieza por el prefijo con el que Claude Code presenta el rechazo de ese hook. El prefijo se toma de una muestra real | Buscar el texto del hook en cualquier parte del resultado: perdonaría una búsqueda que se ejecutó y lo citaba. Una excepción humana en cada cierre: el hook hizo su trabajo y la transcripción no se puede corregir | El test de H-03 → exit 0 |
| D7 | Control de dependencias. `pyproject.toml`: `tomllib` lee `build-system.requires`, `project.dependencies`, `project.optional-dependencies`, `dependency-groups`, las tablas de dependencias de `tool.poetry` y, desde el 2026-12-27 (humano; medido: la regla de línea ya las detecta), `tool.uv.dev-dependencies`, `tool.pdm.dev-dependencies` y `tool.hatch.envs.*.dependencies`; con TOML inválido o sin `tomllib` (Python anterior a 3.11) se usa la regla de línea actual. Requisitos: solo un `.txt`, `.in` o `.pip` llamado con `requirements` en su nombre o situado en un directorio `requirements`; nombra la línea que tiene la forma de PEP 508 (nombre, extras opcionales y después fin de línea, operador, `;`, `@`, `(`, una opción `--` o comentario). Los nombres se normalizan (PEP 503) y se comparan sobre el conjunto de los manifiestos. Los demás archivos conservan la regla actual. Las líneas que empiezan por `-` y las direcciones sin nombre siguen siendo pases silenciosos declarados | Aplicarlo a toda ruta que contenga `requirements`: rechazaría texto de `docs/requirements.md`. Recuperar el parser de `642da04c`: QG5-1 lo retiró con los cuatro defectos que nombra la fila 8 del apéndice 063. Una dependencia nueva para leer requisitos | Los tests de I-05 e I-06 → exit 0 |
| D8 | ADR-0041 fija U1-U7. Este sprint ejecuta U2 y U7 para lo que toca `agents.md`. U3 (contratos por harness), U4 (detección de versión), U5 (vigilancia de cambios) y U6 (retirar lo que ya es nativo) reciben una fila cada uno en el apéndice 064 (C-01). ADR-0041 enmienda `ADR-0019` (sección 2.1 y las filas "Per CLI version" y "Attack validation" de la 3.1) y `ADR-0023` (sección 2.1): los resultados medidos quedan como registro con fecha y no sostienen una afirmación de límite vigente; `make sandbox-probe` se repite en cada versión de la CLI hasta que U3 y U4 lo sustituyan (humano, 2026-12-27). Desde la ronda 2 de Gate 1 enmienda también `ADR-0025`: el alcance de sus afirmaciones de límite (R2-2; humano, 2026-12-27) | Implementar U3-U6 aquí: dependen del resultado del bloque A. Acotar U2 a `agents.md` y `rules/`: la política y los dos ADR dirían cosas distintas | `rg -c "ADR-0041 U[3-6]" docs/roadmaps/core/pipeline/021-030-program-queue.md` → 4 (en la base, exit 1) |
| D9 | Regla de versión para un binario fijado (ADR-0041): la más reciente que no sea prerelease y tenga 7 días o más. El 2026-12-26 es `v2.4.1`; `v2.4.2` cumple el 2026-12-29 | La última sin espera: una versión maliciosa suele descubrirse en los primeros días. El mínimo de 1 día de `agents.md §8` es para paquetes de `pnpm` y no cambia | `scripts/install_github_mcp.py` verifica el checksum fijado |
| D10 | `agents.md` conserva las filas `RA-09`, `RA-18` y `RA-19` con su número, reducidas a la regla y su puntero. La prohibición de `sandbox.excludedCommands` se queda, porque es la regla misma. Límite: 20000 bytes, comprobado en `scripts/verify_references.py` | Borrar las filas: los números no se reutilizan (`RA-04`) y hay documentos que los citan. Un script nuevo: `make verify` ya ejecuta este | `python3 scripts/verify_references.py` → exit 0 |
| D11 | El análisis de Claude Code, Codex y Cursor es un informe con una matriz de controles, y cada celda cita un comando o una fuente. Codex no está instalado en esta máquina y tampoco hay CLI de Cursor en el `PATH`: lo que exige ejecutarlos se escribe `not measured`, con el criterio que lo cerraría | Afirmar el comportamiento a partir de la documentación: es la causa de los defectos de Cursor registrados en 061. Instalar Codex sin preguntar: es una descarga que decide el humano | La revisión de A-01 en Gate 1 |
| D12 | ADR-0042 decide el reparto (plugin o inyección con `install.py`), el registro del MCP en Cursor y Codex, y si el plugin cierra `F-055-N1` | Decidirlo antes de A-01: no hay medición. Implementarlo aquí: es el 064 | `python3 scripts/verify_references.py` → exit 0 |
| D13 | Toda llamada a git de `hooks/on_commit.py` lleva `--no-replace-objects -c core.precomposeUnicode=false`. La segunda opción cierra `KI-063-1`: con el valor `true`, el de `git init` en macOS, git convierte el nombre NFD que recibe y no lo encuentra en el índice; el hook le devuelve los nombres de archivo que git imprimió, y el destino de un enlace se compara byte a byte. La primera cierra `KI-063-2`: `git replace` sustituye el contenido que lee el control, no el que guarda el commit. `scripts/check_remediation_chain.py` lleva las mismas opciones (I-03) (humano, 2026-12-26) | Fijarlas por variables de entorno: un `git -c` heredado anula la de `core.precomposeUnicode`. Llevarlas al apéndice 066: deja los dos huecos publicados | El test de S-10 → exit 0. Medido en una copia el 2026-12-26, con el secreto en el índice: nombre NFD con el valor `true`, exit 0 sin el cambio y exit 2 con él; blob sustituido, exit 0 y exit 2; nombre ASCII, exit 2 en los dos; cambio sin secreto, exit 0 en los dos |
| D14 | Límite de la auditoría (humano, 2026-12-26). Desde la ronda 7, un defecto de cualquier archivo del framework que ya existe en la base y que ninguna fila del plan introduce ni afirma cerrar recibe un KI con destino apéndice 066, que escribe C-01, y no retiene el bucle: es una excepción a la cláusula (b) del bucle de Phase 4.3. Un `S1` derivado exige además que el humano acepte no corregirlo antes de la fusión. El auditor lo mide y lo registra con su severidad, y el humano ve la lista completa antes de aprobar. Un `S0` abierto sigue bloqueando la fusión y el despliegue (`rules/qa_and_testing.md` sección 4). La regla no prevé excepciones: con la aprobación se pide al humano una para `KI-062-39` y `KI-063-3` a `KI-063-8`, todos `S0` | Remediar aquí cada defecto antiguo: las rondas 5 a 8 abrieron al menos uno cada una | `task_scope.md`, tabla de derivados de cada ronda desde la 7 |
| D15 | Las escrituras de `scripts/install.py` a través de un enlace (`KI-063-6`, `KI-063-7` y `KI-063-8`) se resuelven juntas en el apéndice 066 (humano, 2026-12-26). Las rondas 9 a 12 abrieron cada una un `S0`-`S2` en la unidad que cambiaba solo las escrituras de JSON (S-08, retirada), porque falta decidir qué hace la instalación completa cuando rechaza un archivo. El defecto sigue abierto y publicado hasta entonces. `docs/sprints/063-core-pipeline/INSTALLER_LINK_WRITES_DRAFT.md` guarda los requisitos y lo medido | Corregir la unidad otra vez: retrasa las demás y deja abiertas las otras escrituras del mismo archivo | `rg -c "INSTALLER_LINK_WRITES_DRAFT" docs/roadmaps/core/pipeline/021-030-program-queue.md` → 1 o más (en la base, exit 1) |

---

## Work

Cada commit `fix(` lleva el test nombrado en su misma fila. Las filas que comparten archivo se ejecutan en serie.

### N — Registro del despliegue anterior

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| N-01 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify — cherry-pick de `492950ee` y `d023f3e9` de la rama local `deploy-notes/062`, un commit cada uno; antes de C-02 | low | `git_sync_agent` |
| N-02 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — cherry-pick de `770c83f8` de la misma rama; antes de C-01 | low | `git_sync_agent` |

### S — Control de secretos y escrituras a través de un enlace

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| S-10 | `hooks/on_commit.py` | modify — D13: las siete llamadas a git llevan las dos opciones; tests en `tests/test_on_commit.py`: un nombre NFD ya presente en `HEAD` con los dos valores de la configuración y con el valor `true` heredado, un blob en el índice sustituido con `git replace`, un control con nombre ASCII, y una aserción, válida en cualquier sistema, de que cada llamada a git del hook lleva las dos opciones; adapta `test_a_failing_index_query_still_audits_the_skill`, `test_a_failing_blob_read_does_not_pass_the_skill` y `test_a_failing_index_entry_query_is_refused` sin quitar ninguna aserción, y cada uno comprueba que su sustituto de `subprocess.run` se alcanzó | high | `implementer_agent` |
| S-03 | `hooks/safe_write.py` | modify — D3: función de borrado que no sigue enlaces: si el último componente es un enlace, borra el enlace y no su destino; si lo es un directorio anterior, lanza `Refused`; tests de los dos casos en `tests/test_safe_write.py` | high | `implementer_agent` |
| S-04 | `scripts/cursor_adapter.py` | modify — D3: escrituras y borrados con `safe_write`; un enlace en `.cursor/`, `rules/`, `commands/` o `agents/` se rechaza: un `Refused` no escribe ni borra por esa ruta, el resto del espejo se escribe e `install_cursor_bridge` devuelve los componentes rechazados y, si hay alguno, no imprime la línea `Cursor bridge written`; ningún directorio de `.cursor/` se crea con `mkdir`, que sigue enlaces: los crea `safe_write`; el módulo añade la raíz del framework a `sys.path` para importar `hooks`; tests en `tests/test_cursor_adapter.py` con `.cursor/rules` enlazado, `.cursor` enlazado a una carpeta vacía (nada creado en el destino), y `.cursor` y `.cursor/rules` como enlaces rotos (se devuelven como rechazados, sin excepción); actualiza el censo de `tests/test_hook_writes.py`, donde `cursor_adapter.py` no conserva más `.mkdir` que el de la raíz del proyecto, situado en la función de escritura que usan las demás, porque seis tests actuales las llaman con una raíz que no existe; después de S-03 | high | `implementer_agent` |
| S-11 | `scripts/install.py` | modify — D3: `main` e `install_nucleus` nombran con `_refuse_host_file` cada componente que devuelve `install_cursor_bridge`, de modo que la instalación sigue, instala los hooks de git, devuelve `HOST_FILE_REFUSED` y no escribe locks; no cambia las escrituras del propio `install.py` (D15); test en `tests/test_install.py` con `.cursor/rules` enlazado, en un host y en el núcleo: exit `HOST_FILE_REFUSED`, los tres hooks de git instalados y nada creado, cambiado ni borrado en el destino del enlace; después de S-04 | medium | `implementer_agent` |
| S-05 | `scripts/session_start.py` | modify — D3: el lock del bridge se escribe con `safe_write` y un `Refused` devuelve 0, como el permiso denegado, y su mensaje nombra el lock, dice que es un enlace o que no es un archivo regular y pide borrarlo; en un host, si `.cursor/` o uno de sus subdirectorios `rules/`, `commands/` o `agents/` es un enlace (`Path.is_symlink()`, sin mirar si el destino existe ni de qué tipo es), `_cursor_withheld_note` devuelve antes de contar archivos un aviso que dice que la instalación no se ejecutó, nombra el enlace y pide borrarlo, sin afirmar que se borre nada; así el boot no reescribe `.cursor/mcp.json`; tests en `tests/test_session_start.py`: el lock enlazado, y el aviso con un espejo desactualizado en dieciséis casos: cada uno de `.cursor`, `rules/`, `commands/` y `agents/` como enlace roto, como enlace a un archivo, como enlace a una carpeta sin archivos ajenos y como enlace a una carpeta con un archivo que `_cursor_prunable_files` lista; cada caso comprueba que el aviso nombra el enlace, pide borrarlo y no afirma que se borre nada, que la instalación no se ejecuta y que `.cursor/mcp.json` queda sin cambios cuando existe; `test_refresh_bridge_lock_survives_permission_error` y `test_refresh_bridge_lock_denied_for_cursor_names_the_installer` simulan la denegación en `safe_write` en vez de en `Path.write_text`, sin quitar ninguna aserción; actualiza el censo de `tests/test_hook_writes.py`; después de S-11 | medium | `implementer_agent` |
| S-06 | `scripts/loop_guard.py` | modify — D3: el ancla se escribe con `safe_write`; test en `tests/test_loop_guard.py`; después de S-03 | medium | `implementer_agent` |
| S-07 | `docs/sprints/063-core-pipeline/SANDBOX_ENUMERATION.md` | create — `V1` sigue abierto (con las seis vías de las rondas 1 y 2 y su destino, apéndice 066); estado de las tres escrituras de `KI-062-40` tras las demás unidades del bloque; las de `scripts/install.py` siguen abiertas con destino apéndice 066 (D15); la medición pendiente: si el sandbox deja crear `<raíz>/.git` en un host anidado (sesión real lanzada por el humano) o `not measured`. Sin afirmar un límite (`RA-19`) | medium | `doc_orchestrator` |

### H — Hallazgos del host

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| H-01 | `scripts/session_probe.py` | modify — D5: en un host, `probe_graph` mira también `.agents/graphify-out/graph.json` e imprime el comando de reconstrucción; test en `tests/test_session_probe.py` | medium | `implementer_agent` |
| H-02 | `agents/qa_agent.md` | modify — D5: condición de `graph_integrity_check` en un host | low | `doc_orchestrator` |
| H-03 | `scripts/check_graph_usage.py` | modify — D6; test en `tests/test_check_graph_usage.py` con búsqueda bloqueada, búsqueda fallida por otra causa y búsqueda ejecutada. La sesión principal produce antes la muestra real de D6 | medium | `implementer_agent` |
| H-04 | `scripts/session_state.py` | modify — `open-sprint` elimina `slug` al cambiar de sprint, como `name`; test en `tests/test_session_state.py` | low | `implementer_agent` |
| H-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify — los cuatro veredictos de D4 con su comando y su exit code, sin nombrar el host (`RA-15`) | low | `doc_orchestrator` |
| H-06 | `scripts/upstream_intake.py` | modify — sin registro, el boot imprime `⚠️ no host registered: host queue NOT read`; exit code igual; test en `tests/test_upstream_intake.py` | low | `implementer_agent` |
| H-07 | `workflows/pipeline_workflow.md` | modify — D5: la misma condición en el tercer control de Gate 1 de la fila de Phase 7; regenera `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md`; con H-02 | low | `doc_orchestrator` |

### I — Defectos del apéndice

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| I-01 | `scripts/merge_json.py` | modify — fila 11: `prune_shipped_hooks` retira los comandos de `DEPRECATED_HOOK_COMMANDS` también en los eventos que la plantilla no define; test en `tests/test_merge_json.py` y en `tests/test_install.py` a través del instalador. Cambiada por el humano el 2026-12-27: llamar a `prune_deprecated_hooks` desde `merge_into` hace fallar reinstalaciones que en la base funcionan, como la de `"hooks": null` | medium | `implementer_agent` |
| I-02 | `scripts/install.py` | modify — fila 12: `_append_to_host_file` añade el salto de línea que falta, también para `@agents.md` en el núcleo; test en `tests/test_install.py`; después de I-01 | low | `implementer_agent` |
| I-03 | `scripts/check_remediation_chain.py` | modify — fila 13: los nombres se leen con `-z`, no del texto del diff; su llamada a git lleva las dos opciones de D13; test en `tests/test_check_remediation_chain.py` con nombre simple, espacio, acento, comilla y un nombre NFD con el valor `true` en el repositorio, y una aserción de que la llamada lleva las dos opciones | medium | `implementer_agent` |
| I-04 | `scripts/graph_first_guard.py` | modify — fila 14: busca el grafo también en la raíz del proyecto (`CLAUDE_PROJECT_DIR`): el núcleo ejecuta una copia instalada sin `cd`; test en `tests/test_graph_first_guard.py`. La fila lo llama recordatorio, pero el hook sale con `2` y bloquea | medium | `implementer_agent` |
| I-05 | `hooks/on_commit.py` | modify — fila 7, D7: `pyproject.toml`; test en `tests/test_on_commit.py` | high | `implementer_agent` |
| I-06 | `hooks/on_commit.py` | modify — fila 8, D7: archivos de requisitos; test en `tests/test_on_commit.py` con las líneas de los cuatro defectos que nombra la fila 8 del apéndice 063; después de I-05 | high | `implementer_agent` |
| I-07 | `workflows/start_workflow.md` | modify — fila 6: `session_lock_check` describe la toma del lock a los 30 minutos, como `state_claim`; regenera `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | low | `doc_orchestrator` |

### P — Política

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| P-01 | `docs/decisions/ADR-0041-harness-policy.md` | create — D8 y D9, desde `ADR_TEMPLATE.md`. Líneas de acompañamiento: `Amended by ADR-0041` en las tres cláusulas de `ADR-0019` y en la fila RECORDED de `ADR-0023` que nombra D8, sin otro cambio en esos archivos | medium | `doc_orchestrator` |
| P-02 | `config/github_mcp.json` | modify — D9: `version`, `checksums_file` y `checksums_sha256` cambian juntos. La sesión principal lee antes las notas de las versiones intermedias y lista las herramientas de la versión nueva con una petición MCP `tools/list` al binario, descargado con permiso del humano y verificado con su checksum, o con el `README.md` de ese tag. Compara la lista con la de `v2.3.0`: una herramienta nueva que escriba y que `--tools` o `permissions.deny` dejen pasar detiene la unidad; después de P-01. Medido el 2026-12-27 con `tools/list` y los argumentos fijados: `v2.3.0` da 54 herramientas y `v2.4.1` da 55; la única nueva es `update_issue_status`, que escribe. El humano la acepta (2026-12-27): `issue_write`, ya disponible en `v2.3.0`, también cambia el estado de un issue. Con `--toolsets=all`, ningún esquema de las dos versiones (94 y 96 herramientas) nombra `delete_branch_on_merge`; control: `ruleset` aparece en 2 | medium | `implementer_agent` |
| P-03 | `config/model_tiers.json` | modify — fila 5: mide a qué modelo resuelve el alias `haiku` y corrige `context_limits.haiku`; si no se puede medir, el valor lo dice | low | `implementer_agent` |
| P-04 | `rules/project_topology.md` | modify — recibe el detalle de `RA-09` y `RA-19` que hoy solo esté en `agents.md`; antes de P-05 | medium | `rule_validator` |
| P-05 | `agents.md` | modify — D10: tamaño menor o igual a 20000 bytes. El detalle de `RA-18` ya está en `workflows/pipeline_workflow.md` Phase 1 | medium | `rule_validator` |
| P-06 | `scripts/verify_references.py` | modify — D10: límite de tamaño de `agents.md`; test en `tests/test_verify_references.py`; después de P-05 | low | `implementer_agent` |
| P-07 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | modify — líneas 16, 21, 61 y 118: quita el número de versión y cita `config/github_mcp.json`; la afirmación sobre `delete_branch_on_merge` se conserva solo si P-02 la midió en la versión nueva; después de P-02 | low | `doc_orchestrator` |
| P-08 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify — línea 107: quita el número de versión y cita `config/github_mcp.json`; la afirmación sobre `delete_branch_on_merge` se conserva solo si P-02 la midió en la versión nueva; después de P-02 | low | `doc_orchestrator` |
| P-09 | `workflows/repository_hardening_workflow.md` | modify — línea 242; regenera `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md`: quita el número de versión y cita `config/github_mcp.json`; la afirmación sobre `delete_branch_on_merge` se conserva solo si P-02 la midió en la versión nueva; después de P-02 | low | `doc_orchestrator` |

### A — Análisis y decisión para el 064

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| A-01 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md` | create — D11: matriz de controles por harness, inventario de lo que el harness ya hace (U6) y plugin frente a inyección | medium | `doc_orchestrator` |
| A-02 | `docs/decisions/ADR-0042-harness-distribution.md` | create — D12, después de A-01; el humano decide antes de escribirlo | high | `doc_orchestrator` |

### C — Registro

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| C-01 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — estado medido del apéndice 063; apéndice 066 nuevo con `KI-062-39` y sus dos alcances (D2), el enlace a `COMMIT_HOOK_ISOLATION_DRAFT.md`, una fila para las llamadas a git de `scripts/submodule_purity.py`, una para `KI-063-3`, `KI-063-4` y `KI-063-5` cada uno, una para `KI-063-6`, `KI-063-7` y `KI-063-8` juntos (D15), que enlaza `INSTALLER_LINK_WRITES_DRAFT.md` y pide enumerar todas las escrituras de `scripts/install.py`, no solo las medidas, y una por cada otro KI que derive D14; el apéndice dice que el 066 se ejecuta después del 063 y antes del 064; al 064: rotación de la clave, U3 a U6 y las consecuencias de ADR-0042 | low | `orchestrator` |
| C-02 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify — estado de los diez KI de las filas 5 a 14 del apéndice 063: nueve con el commit que cierra cada uno, y `KI-062-39` abierto con destino apéndice 066 | low | `orchestrator` |

---

## Dependencies

| Package | Version | Why the standard library and the existing dependencies do not suffice |
| :--- | :--- | :--- |
| None | n/a | El sprint no añade paquetes. `tomllib` es de la librería estándar. P-02 cambia la versión de un binario ya fijado |

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| Límite de tamaño de `agents.md` en `scripts/verify_references.py` | script | `Makefile` `verify` |

Las demás unidades cambian mecanismos que ya tienen invocador.

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 36 | Filas de las tablas Work: N 2, S 7, H 7, I 7, P 9, A 2, C 2 |
| Subagents dispatched | hasta 36 de ejecución, más Phases 2 a 4 y los dos gates de Phase 7 | `agent_assignment.md` puede agrupar unidades de texto del mismo asignado |
| Prior session ratio | 4.4, 2.7, 2.7, 2.7 y 2.1 en los cinco ciclos de la sesión `08c88657`; pico 365838 tokens | `python3 scripts/session_cost.py --from-anchor --json` |

Puntos de suspensión: después de S, después de H e I, y después de P.

---

## Tests

"Host desechable" es un repositorio nuevo con el núcleo en `6889f52f` como submódulo `.agents`.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Un secreto en un archivo de nombre NFD se rechaza (S-10) | **Yes** | `on_commit.py` con `core.precomposeUnicode=true`, el nombre NFD ya en `HEAD` y el secreto en el índice con `git add -u` → exit 0; controles: valor `false` → exit 2, nombre ASCII → exit 2 |
| Un secreto en un blob sustituido con `git replace` se rechaza (S-10) | **Yes** | `on_commit.py` con el secreto en el índice y `git replace <blob del índice> <blob de HEAD>` → exit 0; control sin la sustitución: exit 2 |
| La cadena de remediación lee un archivo de nombre NFD (I-03) | **Yes** | `check_remediation_chain.py` con una cadena que pasa por un nombre NFD y el valor `true` → `chains: 0`, exit 0 (auditoría, ronda 6). La causa: `git -c core.precomposeUnicode=true blame --porcelain -L 1,1 HEAD -- <nombre NFD>` → exit 128, `no such path`; control con `false`: exit 0 |
| La instalación de Cursor no escribe ni borra por un enlace en `.cursor/` (S-03, S-04, S-11) | **Yes** | `python3 .agents/scripts/install.py --target cursor` con `.cursor/rules` enlazado fuera → exit 0, el `.mdc` ajeno borrado y 13 archivos escritos fuera |
| El lock del bridge no sigue un enlace (S-05) | **Yes** | `session_start._refresh_bridge_lock` con `.bridge_claude.lock` enlazado → devuelve 0 y el destino contiene el id del commit |
| `loop_guard.py start` no sigue un enlace (S-06) | **Yes** | `python3 scripts/loop_guard.py start --max-iterations 2 --success x` con el ancla enlazada → exit 0 y el destino reescrito |
| El boot avisa de que falta el grafo del submódulo (H-01) | **Yes** | Host desechable con grafo propio: `session_probe.probe_graph()` → `None`; `python3 .agents/scripts/graph_battery.py` → exit 2, `graph missing` |
| Una búsqueda bloqueada no es una infracción (H-03) | **Yes** | `check_graph_usage.first_violation` con búsqueda bloqueada y consulta posterior → infracción; control con la consulta primero → `None` |
| `open-sprint` elimina el `slug` anterior (H-04) | **Yes** | `python3 .agents/scripts/session_state.py open-sprint --id 3` → exit 0 y `slug` sigue con el valor antiguo |
| `graph_query.py` lee el grafo del host (`H-GRAPH-2`) | **No** | `python3 .agents/scripts/graph_query.py impact backend/a.py` sin `--root` → exit 0 con la respuesta correcta |
| El boot dice que la cola no se leyó (H-06) | **Yes** | `python3 scripts/session_start.py --boot` sin `.upstream_hosts.json` → `no .upstream_hosts.json registered`, sin aviso |
| La reinstalación retira el hook `SubagentStop` antiguo (I-01) | **Yes** | `install.py --target claude` sobre un `settings.json` con esa entrada → exit 0 y la entrada sigue |
| El import no se pega a la última línea (I-02) | **Yes** | `CLAUDE.md` sin salto de línea final → `last line without newline@.agents/agents.md` |
| Los nombres de archivo se leen bien (I-03) | **Yes** | `removed_ranges` con cuatro archivos → tres entradas: `plain.py` dos veces y `with space.py` con un tabulador al final |
| El control del grafo actúa en un subdirectorio (I-04) | **Yes** | `graph_first_guard.py` con `grep -rn foo .` → exit 2 en la raíz y exit 0 en el subdirectorio |
| Dependencias en `pyproject.toml` (I-05) | **Yes** | `_package_names` → vacío con `"requests[socks]>=2",`, con `"requests @ https://x/y.whl",` y con un marcador; `{'dependencies'}` con `dependencies = ["requests"]` |
| Dependencias en requisitos (I-06) | **Yes** | `_package_names` → vacío con `requests` y con `requests[socks]>=2`; control `requests>=2` → `{'requests'}` |
| `agents.md` supera el límite y nada lo detecta (P-05, P-06) | **Yes** | `wc -c agents.md` → 20154; `make verify` → exit 0 |
| Suite completa | **No** | `make verify` → exit 0; 3294 passed, 2 skipped |

---

## Verification

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| `make verify` | exit 0 | exit 0 en la base | n/a: el resultado esperado no es silencio |
| `FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` | exit 0 | exit 0 en la base, dentro de `make verify`: 3294 passed, 2 skipped | n/a: el resultado esperado no es silencio |
| `rg -n -e "write_text" -e "\.unlink\(" scripts/cursor_adapter.py scripts/loop_guard.py scripts/session_start.py` | no output, exit 1 | exit 0, 10 líneas | El propio comando en la base: 10 líneas |
| `rg -c "ADR-0041 U[3-6]" docs/roadmaps/core/pipeline/021-030-program-queue.md` | 4 | exit 1, sin salida | n/a: el resultado esperado no es silencio |
| `rg -n "SwitchMode" agents.md` | no output, exit 1 | exit 0, una línea | El propio comando en la base: línea 166 |
| `rg -n "v2\.3\.0" docs/architecture docs/guides workflows config` | no output, exit 1; si se aplica el criterio de aborto 2, solo la línea de `config/github_mcp.json` | exit 0, siete líneas | El propio comando en la base: siete líneas |
| `wc -c agents.md` | 20000 o menos | 20154 | n/a: el resultado esperado no es silencio |
| `python3 scripts/graph_battery.py` | exit 0 | exit 0, 14 casos y 0 aristas invertidas | n/a: el resultado esperado no es silencio |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/sprints/063-core-pipeline/COMMIT_HOOK_ISOLATION_DRAFT.md` | Nuevo, ya escrito: diseño para el apéndice 066 |
| `docs/sprints/063-core-pipeline/INSTALLER_LINK_WRITES_DRAFT.md` | Nuevo, ya escrito: requisitos y mediciones para el apéndice 066 (D15) |
| `docs/decisions/ADR-0041-harness-policy.md` | Nuevo: U1-U7 y la regla de versión |
| `docs/decisions/ADR-0019-sandbox-regime.md`, `docs/decisions/ADR-0023-sandbox-boundary-result.md`, `docs/decisions/ADR-0025-github-app-broker.md` | Solo la línea `Amended by ADR-0041` en las cláusulas que nombra D8 |
| `docs/decisions/ADR-0042-harness-distribution.md` | Nuevo: reparto del framework por harness |
| `docs/audits/HARNESS_PORTABILITY_AUDIT.md` | Nuevo: matriz de controles |
| `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | Cuatro veredictos |
| `docs/sprints/063-core-pipeline/SANDBOX_ENUMERATION.md` | Nuevo: estado de los vectores del 062 |
| `agents.md`, `rules/project_topology.md` | Filas `RA-09`, `RA-18` y `RA-19` neutrales; el detalle en la regla |
| `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md`, `docs/guides/GITHUB_ACCESS_GUIDE.md`, `workflows/repository_hardening_workflow.md` | La versión del binario se lee de `config/github_mcp.json`, así que otra subida no los cambia |
| `agents/qa_agent.md` | Condición de `graph_integrity_check` en un host |
| `workflows/start_workflow.md`, `workflows/pipeline_workflow.md`, `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | `session_lock_check`; condición de la batería en Phase 7; la guía se regenera |
| `docs/roadmaps/core/pipeline/021-030-program-queue.md`, `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | Estados y destinos |
| `CHANGELOG.md` | Phase 8: los hallazgos corregidos; qué debe ejecutar cada host tras subir el pin; en el núcleo, el humano reinstala la copia del hook del grafo; el binario del MCP se reinstala |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| `KI-062-39`: el hook de commit ejecuta un programa plantado, en un host anidado o normal (fila 9) | D2: apéndice 066, que escribe C-01 |
| `KI-063-3` y `KI-063-4`: el control de secretos deja pasar formas comunes de asignación y nombres de archivo prohibidos en mayúsculas | D14: apéndice 066, que escribe C-01 |
| `KI-063-5`: el control del push forzado de `hooks/on_push.py` se elude con `git replace --graft` o `.git/info/grafts` | D14: apéndice 066, que escribe C-01 (humano, 2026-12-26) |
| `KI-063-6`: `scripts/install.py` escribe fuera del proyecto por un enlace en `.claude/agents`, `.claude/commands/agents` o un hook de git | D15: apéndice 066, que escribe C-01 (humano, 2026-12-26) |
| `KI-063-7`: `scripts/install.py` escribe fuera del proyecto por un `.claude` o un `.claude/skills` enlazado, y `remove_retired_skills` borra por él | D15: apéndice 066, que escribe C-01, con `KI-063-6` |
| `KI-063-8`: `scripts/install.py` escribe fuera del proyecto por un `.mcp.json` o un `.claude/settings.json` enlazado | D15: apéndice 066, que escribe C-01, con `KI-063-6` |
| `KI-063-9` (`S2`): `test_a_child_process_past_the_time_limit_is_killed` de `tests/test_on_commit.py` falla a veces en la suite completa, sin cambios en el código | D14: apéndice 066, que escribe C-01 |
| `KI-063-10` (`S2`): `bridge_stale` de `scripts/bridge_state.py` lanza `PermissionError`, en vez de dar un aviso, si el `.cursor` de un host no tiene permiso de búsqueda | D14: apéndice 066, que escribe C-01 |
| `KI-063-11` (`S2`): el boot del núcleo actualiza `.bridge_claude.lock` y dice `content fresh` sin comparar `.claude/settings.json` con `claude/settings.hooks.json` | D14: apéndice 066, que escribe C-01 (humano, 2026-12-27) |
| `KI-063-12` (`S3`): `scripts/loop_guard.py`, `scripts/session_start.py`, `scripts/cursor_adapter.py` y `scripts/install.py` importan el `hooks/safe_write.py` del host si su raíz está en `PYTHONPATH` y su `hooks/` tiene `__init__.py` | D14: apéndice 066, que escribe C-01 (humano, 2026-12-27) |
| `KI-063-13` (`S2`): `scripts/check_graph_usage.py` detiene el cierre por búsquedas anteriores al registro del hook | D14: apéndice 066, que escribe C-01 (humano, 2026-12-27). Excepción humana: las 17 transcripciones medidas en `7d1bfcb1`, con búsquedas anteriores a 2026-12-27T06:47:43Z, no detienen el cierre del Sprint 063; otra infracción sí |
| `KI-063-14` (`S3`): dos avisos de `scripts/session_probe.py` proponen `graphify update .`, que `agents.md` prohíbe | D14: apéndice 066, que escribe C-01 (humano, 2026-12-27) |
| `KI-063-15` (`S2`): `scripts/check_remediation_chain.py` sale con 2 si un commit `fix(` del rango cambia el pin de un submódulo | D14: apéndice 066, que escribe C-01 (humano, 2026-12-27) |
| `KI-063-16` (`S2`): el hook graph-first rechaza la búsqueda de un subagente que ya consultó el grafo | D14: apéndice 066, que escribe C-01 (humano, 2026-12-27); la causa se mide allí |
| `KI-062-32` y `KI-062-33` (`S2`): el control de dependencias no ve nombres con extras, marcador o URL, ni un nombre sin versión | Criterio de aborto 1: apéndice 066, fila 15 (humano, 2026-12-27) |
| Rotación de la clave de firma (fila 4) | D1: apéndice 064, que escribe C-01 |
| Implementar U3 a U6 | D8: apéndice 064, que escribe C-01 |
| Implementar ADR-0042 en Codex y Cursor | Apéndice 064, filas 1 y 2 |
| `KI-062-20`, `KI-062-22` y `KI-062-31` (Cursor) | Ya están en el apéndice 064. S-04 cambia cómo se escribe `.cursor/mcp.json`, no qué servidores conserva |
| Resto de `KI-062-21` (grafo en `graph_mcp.py` y raíz de la batería) | Apéndice 065; aquí solo la parte de D5 |
| Campo `status` del outbox del host | Lo actualiza el host (`docs/guides/SELF_IMPROVEMENT_GUIDE.md`, paso 4) |
| `F-055-N1` | Sigue abierto; ADR-0042 dice si el plugin lo cierra |
| Las llamadas a git de `scripts/submodule_purity.py` | Apéndice 066, fila que escribe C-01. Consultan `.agents`, cuyo directorio git la plantilla deniega al agente. S-07 lo registra sin afirmar un límite |

---

## Abort criterion

1. **Control de dependencias.** Si una ronda de Phase 7 abre un `S0`-`S2` en I-05 o I-06, la unidad se
   revierte y su fila pasa al 064. No se remedia una segunda vez.
   **Aplicado el 2026-12-27** (humano): la ronda 1 de Gate 1 abrió un `S2` en I-05. I-05 e I-06, construida
   sobre ella, quedan revertidas (`ba06b7aa`, `e7a5bb17`). Su destino es el apéndice 066, fila 15, y no el
   064, porque el 066 ya cambia `hooks/on_commit.py`. Dejan de aplicarse D7, las filas I-05 e I-06 y sus dos
   filas de Tests. `KI-062-32` y `KI-062-33` siguen abiertos, así que C-02 cierra siete KI, no nueve.
2. **Binario del MCP.** Si el checksum no coincide o falta una herramienta de la lista, P-02 no se
   aplica y el pin sigue en `v2.3.0`.
3. **Análisis.** Si A-01 no permite decidir el reparto, A-02 no se escribe y el 064 empieza por la
   medición que falte.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | GstMirabal (human, in chat) |
| **Date** | 2026-12-27 |
| **Plan commit at approval** | `575331fb` |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
