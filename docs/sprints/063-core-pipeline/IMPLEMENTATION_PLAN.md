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

1. **Dos `S0` están publicados en `v4.45.0`.** En un host cuya raíz está por debajo de la raíz de su
   repositorio, un archivo `.git` plantado hace que el hook de commit ejecute un programa ajeno
   (`KI-062-39`). Tres comandos escriben o borran archivos fuera del proyecto a través de un enlace
   (`KI-062-40`). Los dos se reprodujeron. La auditoría de reglas encontró un tercero de la misma familia:
   el instalador escribe a través de un `.mcp.json` enlazado (S-08).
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

Al terminar: los dos `S0` no se reproducen, los hallazgos del host tienen veredicto y corrección, y el
064 empieza con decisiones escritas.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Alcance: las filas 1 a 3 y 5 a 14 del apéndice 063 y los hallazgos del host. Orden: seguridad, host, defectos, política, análisis. La fila 4 (rotación de la clave) pasa al 064 (humano, 2026-12-26) | El orden del apéndice, con la política primero: deja dos `S0` publicados mientras se escribe un ADR. La fila 4 ahora: el host que informó tenía el pin `v4.44.0`, y la rotación exige que los hosts usen antes `v4.45.0` | n/a: decisión de alcance |
| D2 | `hooks/on_commit.py` lee el repositorio como datos. `git rev-parse` y `git symbolic-ref` localizan el directorio git, el índice, los objetos, la rama y su commit: una llamada por valor, y un valor con un salto de línea se rechaza. Las demás consultas usan un directorio git temporal sin la configuración del repositorio, creado con `GIT_DEFAULT_REF_FORMAT=files`, con copia del índice, los objetos por `GIT_OBJECT_DIRECTORY` y `core.precomposeUnicode=false`. `git symbolic-ref` y `git update-ref` escriben en él la rama actual y su commit; con `HEAD` separado, solo el commit. Así las consultas no leen la configuración, los hooks ni los filtros del repositorio. Tres diferencias con git son del diseño: un objeto que falta en un clon parcial rechaza el commit, porque descargarlo exige obedecer la configuración; `submodule.<nombre>.ignore` no se lee; `info/grafts` no se lee. `scripts/check_remediation_chain.py` recibe ese entorno; `scripts/submodule_purity.py` no, porque consulta `.agents`. Si un paso falla, el commit se rechaza. Un host anidado sigue permitido | Juzgar el `.git` de la raíz y rechazar los hosts anidados: las rondas 1 y 2 lo esquivaron por seis vías y rechazaba configuraciones legítimas. Fijar `core.fsmonitor=false` o `GIT_DIR`: cierra vectores sueltos (`RA-19` (2)), y `diff.external` y `textconv` siguen | El test de S-09 → exit 0. Prototipo del 2026-12-26: misma salida en 14 configuraciones legítimas, `symbolic-ref` incluido; el contenido de un archivo con nombre NFD se lee con los dos valores de `core.precomposeUnicode`; un `core.worktree` con saltos de línea se rechaza; en 6 ataques el programa se ejecuta sin aislar y no se ejecuta aislado; 114 ms por entorno creado |
| D3 | Las escrituras y los borrados de `cursor_adapter.py`, `session_start.py` y `loop_guard.py`, y las escrituras de JSON de `install.py` (`.mcp.json` y los ajustes), pasan por `hooks/safe_write.py`, que gana una función de borrado | Comprobar `is_symlink()` antes de escribir: el enlace puede cambiar entre la comprobación y la escritura | `rg -n -e "write_text" -e "\.unlink\(" scripts/cursor_adapter.py scripts/loop_guard.py scripts/session_start.py` → exit 1; `tests/test_hook_writes.py` → exit 0 |
| D4 | Veredictos: `H-GRAPH-1` accept, `H-GRAPH-3` accept, `H-STATE-1` accept, `H-GRAPH-2` merge con `RV-62-68`, corregido en `2e907e3e` | Aceptar los cuatro: `H-GRAPH-2` ya no se reproduce | Los tests de H-01, H-03 y H-04 → exit 0 |
| D5 | En un host, Gate 1 exige `graph_battery.py` solo si el diff cambia el pin de `.agents`. Si no, informa de su exit code y no rechaza. El cambio de pin se mide con `git diff --quiet <base>..HEAD -- .agents` (exit 1: cambió). El boot avisa cuando falta el grafo del submódulo e imprime el comando para el humano | Pasar la batería al grafo del host: sus 14 casos nombran archivos del framework. El resto de `KI-062-21` sigue en el 065 | El test de H-01 → exit 0 |
| D6 | Una búsqueda que el hook bloqueó no cuenta como infracción: el `tool_result` de su mismo `tool_use_id` tiene `is_error` y empieza por el prefijo con el que Claude Code presenta el rechazo de ese hook. El prefijo se toma de una muestra real | Buscar el texto del hook en cualquier parte del resultado: perdonaría una búsqueda que se ejecutó y lo citaba. Una excepción humana en cada cierre: el hook hizo su trabajo y la transcripción no se puede corregir | El test de H-03 → exit 0 |
| D7 | Control de dependencias. `pyproject.toml`: `tomllib` lee `build-system.requires`, `project.dependencies`, `project.optional-dependencies`, `dependency-groups` y las tablas de dependencias de `tool.poetry`; con TOML inválido o sin `tomllib` (Python anterior a 3.11) se usa la regla de línea actual. Requisitos: solo un `.txt`, `.in` o `.pip` llamado con `requirements` en su nombre o situado en un directorio `requirements`; nombra la línea que tiene la forma de PEP 508 (nombre, extras opcionales y después fin de línea, operador, `;`, `@`, `(`, una opción `--` o comentario). Los nombres se normalizan (PEP 503) y se comparan sobre el conjunto de los manifiestos. Los demás archivos conservan la regla actual. Las líneas que empiezan por `-` y las direcciones sin nombre siguen siendo pases silenciosos declarados | Aplicarlo a toda ruta que contenga `requirements`: rechazaría texto de `docs/requirements.md`. Recuperar el parser de `642da04c`: QG5-1 lo retiró con los cuatro defectos que nombra la fila 8 del apéndice 063. Una dependencia nueva para leer requisitos | Los tests de I-05 e I-06 → exit 0 |
| D8 | ADR-0041 fija U1-U7. Este sprint ejecuta U2 y U7 para lo que toca `agents.md`. U3 (contratos por harness), U4 (detección de versión), U5 (vigilancia de cambios) y U6 (retirar lo que ya es nativo) reciben una fila cada uno en el apéndice 064 (C-01) | Implementar U3-U6 aquí: dependen del resultado del bloque A | `rg -c "ADR-0041 U[3-6]" docs/roadmaps/core/pipeline/021-030-program-queue.md` → 4 (en la base, exit 1) |
| D9 | Regla de versión para un binario fijado (ADR-0041): la más reciente que no sea prerelease y tenga 7 días o más. El 2026-12-26 es `v2.4.1`; `v2.4.2` cumple el 2026-12-29 | La última sin espera: una versión maliciosa suele descubrirse en los primeros días. El mínimo de 1 día de `agents.md §8` es para paquetes de `pnpm` y no cambia | `scripts/install_github_mcp.py` verifica el checksum fijado |
| D10 | `agents.md` conserva las filas `RA-09`, `RA-18` y `RA-19` con su número, reducidas a la regla y su puntero. La prohibición de `sandbox.excludedCommands` se queda, porque es la regla misma. Límite: 20000 bytes, comprobado en `scripts/verify_references.py` | Borrar las filas: los números no se reutilizan (`RA-04`) y hay documentos que los citan. Un script nuevo: `make verify` ya ejecuta este | `python3 scripts/verify_references.py` → exit 0 |
| D11 | El análisis de Claude Code, Codex y Cursor es un informe con una matriz de controles, y cada celda cita un comando o una fuente. Codex no está instalado en esta máquina y tampoco hay CLI de Cursor en el `PATH`: lo que exige ejecutarlos se escribe `not measured`, con el criterio que lo cerraría | Afirmar el comportamiento a partir de la documentación: es la causa de los defectos de Cursor registrados en 061. Instalar Codex sin preguntar: es una descarga que decide el humano | La revisión de A-01 en Gate 1 |
| D12 | ADR-0042 decide el reparto (plugin o inyección con `install.py`), el registro del MCP en Cursor y Codex, y si el plugin cierra `F-055-N1` | Decidirlo antes de A-01: no hay medición. Implementarlo aquí: es el 064 | `python3 scripts/verify_references.py` → exit 0 |

---

## Work

Cada commit `fix(` lleva el test nombrado en su misma fila. Las filas que comparten archivo se ejecutan en serie.

### N — Registro del despliegue anterior

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| N-01 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify — cherry-pick de `492950ee` y `d023f3e9` de la rama local `deploy-notes/062`, un commit cada uno; antes de C-02 | low | `git_sync_agent` |
| N-02 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — cherry-pick de `770c83f8` de la misma rama; antes de C-01 | low | `git_sync_agent` |

### S — Los dos `S0`

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| S-09 | `hooks/git_data.py` | create — D2: el entorno aislado; test en `tests/test_git_data.py` con las 14 configuraciones, los 6 ataques, los dos casos NFD y el salto de línea del prototipo, y las tres diferencias de D2 (en el clon parcial, un objeto ausente → rechazo) | high | `implementer_agent` |
| S-02 | `hooks/on_commit.py` | modify — D2: toda consulta a git pasa por `hooks/git_data.py`; test en `tests/test_on_commit.py` con archivo `.git`, directorio `.git`, `commondir` y repositorio bare plantados, con `diff.external` en la configuración, con un secreto en un archivo de nombre NFD y con un `core.worktree` con saltos de línea; adapta en ese archivo los siete tests de la cadena de remediación que sustituyen `subprocess.run`, sin quitar ninguna aserción; añade las escrituras de `hooks/git_data.py` al censo de `tests/test_hook_writes.py`; después de S-09 | high | `implementer_agent` |
| S-03 | `hooks/safe_write.py` | modify — D3: función de borrado que no sigue enlaces; test en `tests/test_safe_write.py` | high | `implementer_agent` |
| S-08 | `scripts/install.py` | modify — D3: `_write_json` escribe con `safe_write`, conserva la negativa a un destino sin permiso de escritura y convierte un `Refused` en un mensaje con el archivo; las lecturas de `.mcp.json` y de los ajustes no siguen enlaces; test en `tests/test_install.py`; `tests/test_install_permission.py` y `tests/test_install_with_env_render.py` pasan sin editarlos; actualiza el censo de `tests/test_hook_writes.py`; después de S-03 | high | `implementer_agent` |
| S-04 | `scripts/cursor_adapter.py` | modify — D3: escrituras y borrados con `safe_write`; un enlace en `.cursor/`, `rules/`, `commands/` o `agents/` se rechaza y se nombra; test en `tests/test_cursor_adapter.py`; actualiza el censo de `tests/test_hook_writes.py`; después de S-03 | high | `implementer_agent` |
| S-05 | `scripts/session_start.py` | modify — D3: el lock del bridge se escribe con `safe_write` y un `Refused` se trata como el permiso denegado; test en `tests/test_session_start.py`; actualiza el censo de `tests/test_hook_writes.py`; después de S-03 | medium | `implementer_agent` |
| S-06 | `scripts/loop_guard.py` | modify — D3: el ancla se escribe con `safe_write`; test en `tests/test_loop_guard.py`; después de S-03 | medium | `implementer_agent` |
| S-07 | `docs/sprints/063-core-pipeline/SANDBOX_ENUMERATION.md` | create — estado de `V1` (con las seis vías de las rondas 1 y 2) y de las cuatro escrituras tras las demás unidades del bloque, y la medición pendiente: si el sandbox deja crear `<raíz>/.git` en un host anidado (sesión real lanzada por el humano) o `not measured`. Sin afirmar un límite (`RA-19`) | medium | `doc_orchestrator` |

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
| I-01 | `scripts/install.py` | modify — fila 11: `merge_into` llama a `prune_deprecated_hooks`; test en `tests/test_install.py` a través del instalador; después de S-08 | medium | `implementer_agent` |
| I-02 | `scripts/install.py` | modify — fila 12: `_append_to_host_file` añade el salto de línea que falta, también para `@agents.md` en el núcleo; test en `tests/test_install.py`; después de I-01 | low | `implementer_agent` |
| I-03 | `scripts/check_remediation_chain.py` | modify — fila 13: los nombres se leen con `-z`, no del texto del diff; test en `tests/test_check_remediation_chain.py` con nombre simple, espacio, acento y comilla | medium | `implementer_agent` |
| I-04 | `scripts/graph_first_guard.py` | modify — fila 14: busca el grafo también en la raíz del proyecto (`CLAUDE_PROJECT_DIR`): el núcleo ejecuta una copia instalada sin `cd`; test en `tests/test_graph_first_guard.py`. La fila lo llama recordatorio, pero el hook sale con `2` y bloquea | medium | `implementer_agent` |
| I-05 | `hooks/on_commit.py` | modify — fila 7, D7: `pyproject.toml`; test en `tests/test_on_commit.py`; después de S-02 | high | `implementer_agent` |
| I-06 | `hooks/on_commit.py` | modify — fila 8, D7: archivos de requisitos; test en `tests/test_on_commit.py` con las líneas de los cuatro defectos que nombra la fila 8 del apéndice 063; después de I-05 | high | `implementer_agent` |
| I-07 | `workflows/start_workflow.md` | modify — fila 6: `session_lock_check` describe la toma del lock a los 30 minutos, como `state_claim`; regenera `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | low | `doc_orchestrator` |

### P — Política

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| P-01 | `docs/decisions/ADR-0041-harness-policy.md` | create — D8 y D9, desde `ADR_TEMPLATE.md` | medium | `doc_orchestrator` |
| P-02 | `config/github_mcp.json` | modify — D9: `version`, `checksums_file` y `checksums_sha256` cambian juntos. La sesión principal lee antes las notas de las versiones intermedias y lista las herramientas de la versión nueva con una petición MCP `tools/list` al binario, descargado con permiso del humano y verificado con su checksum, o con el `README.md` de ese tag. Compara la lista con la de `v2.3.0`: una herramienta nueva que escriba y que `--tools` o `permissions.deny` dejen pasar detiene la unidad; después de P-01 | medium | `implementer_agent` |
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
| C-01 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — estado medido del apéndice 063; al 064: rotación de la clave, U3 a U6 y las consecuencias de ADR-0042 | low | `orchestrator` |
| C-02 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify — estado de los diez KI que este sprint trata, con el commit que cierra cada uno | low | `orchestrator` |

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
| `hooks/git_data.py` | módulo | `hooks/on_commit.py` |

Las demás unidades cambian mecanismos que ya tienen invocador.

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 37 | Filas de las tablas Work: N 2, S 8, H 7, I 7, P 9, A 2, C 2 |
| Subagents dispatched | hasta 37 de ejecución, más Phases 2 a 4 y los dos gates de Phase 7 | `agent_assignment.md` puede agrupar unidades de texto del mismo asignado |
| Prior session ratio | 4.4, 2.7, 2.7, 2.7 y 2.1 en los cinco ciclos de la sesión `08c88657`; pico 365838 tokens | `python3 scripts/session_cost.py --from-anchor --json` |

Puntos de suspensión: después de S, después de H e I, y después de P.

---

## Tests

"Host desechable" es un repositorio nuevo con el núcleo en `6889f52f` como submódulo `.agents`.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Un `.git` plantado en un host anidado no ejecuta su programa (S-09, S-02) | **Yes** | `on_commit.py` con un `.git` que apunta a un directorio con `core.fsmonitor` → exit 0 y el programa se ejecutó; control sin el archivo plantado: no se ejecutó. Lo mismo con un directorio `.git`, un repositorio bare en la raíz, un espacio final en `gitdir:` y un `.git/commondir` (auditoría, rondas 1 y 2) |
| Un secreto en un archivo de nombre NFD se rechaza (S-02) | **Yes** | `on_commit.py` con `core.precomposeUnicode=true` y el archivo en el índice → exit 0; control con `false`: exit 2 (auditoría, ronda 3) |
| Un `core.worktree` con saltos de línea no desvía el control a otro repositorio (S-09, S-02) | **No** | `on_commit.py` → exit 2 en la base; el riesgo es de la implementación de D2 (auditoría, ronda 3) |
| El control de `task_scope.md` sigue conociendo la rama (S-02) | **No** | `tests/test_code_craft_gates.py` y `tests/test_template_sandbox.py` lo exigen y pasan dentro de `make verify` |
| Un host anidado puede hacer commits (S-02) | **No** | `tests/test_template_sandbox.py` lo exige y pasa dentro de `make verify` |
| La instalación de Cursor no escribe ni borra por un enlace (S-03, S-04) | **Yes** | `python3 .agents/scripts/install.py --target cursor` con `.cursor/rules` enlazado fuera → exit 0, el `.mdc` ajeno borrado y 13 archivos escritos fuera |
| El instalador no escribe por un `.mcp.json` enlazado (S-08) | **Yes** | `python3 .agents/scripts/install.py --target claude` con `.mcp.json` como enlace a una ruta que no existe → exit 0 y el archivo creado fuera del proyecto |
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
| `rg -n "v2\.3\.0" docs/architecture docs/guides workflows config` | no output, exit 1; si se aplica el criterio de aborto 3, solo la línea de `config/github_mcp.json` | exit 0, siete líneas | El propio comando en la base: siete líneas |
| `wc -c agents.md` | 20000 o menos | 20154 | n/a: el resultado esperado no es silencio |
| `python3 scripts/graph_battery.py` | exit 0 | exit 0, 14 casos y 0 aristas invertidas | n/a: el resultado esperado no es silencio |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/decisions/ADR-0041-harness-policy.md` | Nuevo: U1-U7 y la regla de versión |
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
| Rotación de la clave de firma (fila 4) | D1: apéndice 064, que escribe C-01 |
| Implementar U3 a U6 | D8: apéndice 064, que escribe C-01 |
| Implementar ADR-0042 en Codex y Cursor | Apéndice 064, filas 1 y 2 |
| `KI-062-20`, `KI-062-22` y `KI-062-31` (Cursor) | Ya están en el apéndice 064. S-04 cambia cómo se escribe `.cursor/mcp.json`, no qué servidores conserva |
| Resto de `KI-062-21` (grafo en `graph_mcp.py` y raíz de la batería) | Apéndice 065; aquí solo la parte de D5 |
| Campo `status` del outbox del host | Lo actualiza el host (`docs/guides/SELF_IMPROVEMENT_GUIDE.md`, paso 4) |
| `F-055-N1` | Sigue abierto; ADR-0042 dice si el plugin lo cierra |
| Las llamadas a git de `scripts/submodule_purity.py` | Consultan `.agents`, cuyo directorio git la plantilla deniega al agente. S-07 lo registra sin afirmar un límite |

---

## Abort criterion

1. **Lectura distinta.** Si con el entorno de S-09 una consulta del hook da otra salida que git en una
   configuración legítima, salvo las tres diferencias que D2 declara, o un programa plantado se ejecuta,
   S-02 y S-09 se revierten y `KI-062-39` vuelve al humano. Decisión del humano del 2026-12-26: si la
   ronda 4 de auditoría abre un `S0`-`S2` en D2, S-02 o S-09, las dos salen a un sprint propio.
2. **Control de dependencias.** Si una ronda de Phase 7 abre un `S0`-`S2` en I-05 o I-06, la unidad se
   revierte y su fila pasa al 064. No se remedia una segunda vez.
3. **Binario del MCP.** Si el checksum no coincide o falta una herramienta de la lista, P-02 no se
   aplica y el pin sigue en `v2.3.0`.
4. **Análisis.** Si A-01 no permite decidir el reparto, A-02 no se escribe y el 064 empieza por la
   medición que falte.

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
