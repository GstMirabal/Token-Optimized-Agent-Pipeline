# Implementation Plan: Sprint 066 — open-s0-and-gate-defects

**Canonical path**: `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/066` · **Base**: `main` at `d8feaa60`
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

Mediciones del 2026-12-27 sobre `d8feaa60`, en repositorios desechables. El resultado de cada una está en
`Tests`, columna `Observed at base`.

1. **Hay siete defectos `S0` publicados en `v4.46.0`**: `KI-062-39` y `KI-063-3` a `KI-063-8`. La excepción
   humana que permitió desplegar con ellos abiertos cubría solo el Sprint 063. De `KI-063-3` a `KI-063-8` se
   reprodujeron todos en la base. `KI-062-39` está medido en el borrador del 063
   (`docs/sprints/063-core-pipeline/COMMIT_HOOK_ISOLATION_DRAFT.md`) y no se repitió aquí.
2. **Hay diez defectos menores** en las filas 7 a 15 del apéndice 066 de
   `docs/roadmaps/core/pipeline/021-030-program-queue.md`: `KI-063-9` a `KI-063-16`, `KI-062-32` y `KI-062-33`.
3. **Esta planificación halló dos defectos nuevos**:
   - `KI-066-1` (`S2`): la etiqueta `host-finding` no existe en el repositorio de GitHub (la página de
     etiquetas lista 11 y ninguna es esa). `.github/workflows/host-finding-intake.yml` solo actúa sobre
     issues con esa etiqueta, así que el canal B no filtra ninguno.
   - `KI-066-2` (`S2`): `scripts/submodule_purity.py` responde "clean" con exit 0 cuando `git` falla, aunque
     `.agents` tenga archivos ajenos.
4. **Intake**. Canal A: las cuatro entradas que lista el boot (`H-GRAPH-1`, `H-GRAPH-2`, `H-GRAPH-3`,
   `H-STATE-1`) ya tienen veredicto del Sprint 063 en `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`. Canal B:
   cola vacía, 0 issues abiertos, leído en la página pública de issues.

El sprint termina cuando los siete `S0` están cerrados con un test que falla en la base, y cada defecto
menor está cerrado o tiene un destino escrito.

---

## Design

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Alcance: las 15 filas del apéndice 066 más `KI-066-1` y `KI-066-2`. Tres oleadas, cada una con sus dos gates: hooks, instalador, gates y boot | Dos sprints: la parte de seguridad ya bloquea el despliegue, y las filas 7, 11, 13 y 14 estorban a los gates de este mismo sprint | `python3 scripts/check_task_scope.py --current-sprint` → exit 0 |
| D2 | `KI-062-39` se cierra en el hook: `hooks/git_data.py` consulta el repositorio con un directorio git temporal sin su configuración (borrador del 063, reglas 1 a 7). Así el cierre no depende de quién escribió los archivos plantados | Rechazar layouts de `.git`: las rondas 1 y 2 del 063 hallaron layouts que lo evitan. Medir más el sandbox: solo dice quién puede escribir los archivos, y el programa se ejecuta igual | Tests de S-02 y S-03 → exit 0 |
| D3 | `scripts/submodule_purity.py` usa el mismo aislamiento, aplicado a `.agents`, y un fallo de `git` sale con 2. Cambia la regla 5 del borrador, que lo dejaba fuera | Medir si el agente puede escribir el directorio git de `.agents`: el defecto está en ejecutar lo que nombra su configuración. Medido: `git status` da la misma salida aislado, con sus dos formas de llamada | Tests de S-05 → exit 0 |
| D4 | `hooks/on_push.py` compara la historia guardada: `git --no-replace-objects -c core.commitGraph=false`, con `GIT_GRAFT_FILE` en el dispositivo nulo | Rechazar el push si existe `.git/info/grafts` o un `refs/replace`: bloquea usos legítimos de ambos | Tests de S-06 → exit 0 |
| D5 | El control de secretos gana una forma: nombre con palabra secreta, entre comillas o no, con prefijo (`const`, `export`, `self.`, `cfg[...]`, argumento con nombre), seguido de `=` o `:` y de un literal **entre comillas**. Sin comillas solo se acepta `export NOMBRE=valor` | Aceptar valores sin comillas en cualquier forma: marca `password: process.env.DB_PASSWORD`, que es el patrón correcto | Tests de S-08 → exit 0, y el criterio de aborto 2 |
| D6 | Las dos unidades de dependencias parten de `4860e3c9` y `c8e8bfc4`. Una tabla de `pyproject.toml` que el código no conoce pasa por la regla de líneas de `v4.45.0`, y nunca en silencio | Ampliar la lista fija de tablas: es la causa del `S2` que revirtió la unidad en el 063 | Un test por tabla y por forma de la fila 15 → exit 0 |
| D7 | El instalador anota cada destino rechazado y sigue con los demás pasos. Al final sale con `HOST_FILE_REFUSED` y no escribe el lock. Una lectura rechazada cuenta como desconocida, no como ausente, en el control de `sandbox.excludedCommands` | Parar en el primer rechazo: deja sin instalar los hooks de git (RV-63-66, RV-63-69). Tratarlo como ausente: el control pasa (RV-63-64) | Tests de I-03 a I-05 → exit 0 |
| D8 | El trabajo del instalador empieza por una enumeración de todas sus escrituras, borrados y enlaces (I-01). Las unidades I-03 a I-05 cubren todas sus filas | Empezar por los casos medidos: cuatro rondas del 063 hallaron cada vez uno más | `tests/test_hook_writes.py`: `scripts/install.py` queda sin escrituras fuera de `hooks/safe_write.py`, salvo las que I-01 justifique |
| D9 | El instalador guarda en `.agent_state/` la fecha en que registra el hook del grafo por primera vez, y no la cambia al reinstalar. `check_graph_usage.py` juzga desde esa fecha; sin ella, juzga como hoy | Usar la fecha de `.claude/settings.json`: cada reinstalación perdonaría las búsquedas anteriores | Tests de I-06 y B-08 → exit 0 |
| D10 | En un subagente, la guarda del grafo lee `<sesión>/subagents/agent-<agent_id>.jsonl`. La documentación de Claude Code dice que un hook recibe `agent_id` dentro de un subagente y que `transcript_path` es el de la sesión principal. Si ese archivo falta, deniega | Buscar la consulta en los dos transcripts: deja pasar al subagente que no consultó | Payload real capturado (H2) y tests de B-11 → exit 0 |
| D11 | El boot del núcleo compara `.claude/settings.json` con lo que el instalador escribiría. Si falta algo, sigue el camino de reinstalación que ya existe, que en el sandbox imprime un aviso | Comparar los archivos enteros: el humano puede tener claves propias | Tests de B-03 → exit 0 |

---

## Work

Una fila es un commit. Las unidades que cambian el mismo archivo van en serie. Orden obligatorio además de ese:
S-02 antes de S-03 y S-05; I-01 e I-02 antes de I-03; I-03 antes de I-08; I-06 antes de B-08; H2, B-09 y B-11
en ese orden; B-08 antes de B-11.

### Oleada 1 — hooks

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| S-01 | `tests/test_on_commit.py` | modify: el test del límite de tiempo espera a que el `git` falso escriba `git.pid` (`KI-063-9`) | low | `implementer_agent` |
| S-02 | `hooks/git_data.py` | create: el entorno aislado de D2, con `tests/test_git_data.py`, que lleva los casos del prototipo y un blob ausente de un clon parcial; censo de `tests/test_hook_writes.py` si sus escrituras entran en él (`KI-062-39`) | high | `implementer_agent` |
| S-03 | `hooks/on_commit.py` | modify: cada consulta a git usa S-02; pasa ese entorno a la comprobación de cadenas; censo de `tests/test_hook_writes.py`; paired `tests/test_on_commit.py` (`KI-062-39`) | high | `implementer_agent` |
| S-04 | `scripts/check_remediation_chain.py` | modify: omite los submódulos y funciona desde un subdirectorio; paired `tests/test_check_remediation_chain.py` (`KI-063-15`) | medium | `implementer_agent` |
| S-05 | `scripts/submodule_purity.py` | modify: D3; paired `tests/test_submodule_purity.py` (fila 2, `KI-066-2`) | high | `implementer_agent` |
| S-06 | `hooks/on_push.py` | modify: D4; paired `tests/test_on_push.py` (`KI-063-5`) | high | `implementer_agent` |
| S-07 | `hooks/on_commit.py` | modify: los nombres de archivo prohibidos se comparan sin mayúsculas; paired `tests/test_on_commit.py` (`KI-063-4`) | medium | `implementer_agent` |
| S-08 | `hooks/on_commit.py` | modify: D5; paired `tests/test_on_commit.py` (`KI-063-3`) | high | `implementer_agent` |
| S-09 | `hooks/on_commit.py` | modify: tablas de `pyproject.toml`, D6; paired `tests/test_on_commit.py` (`KI-062-33`) | medium | `implementer_agent` |
| S-10 | `hooks/on_commit.py` | modify: archivos de requirements, D6; paired `tests/test_on_commit.py` (`KI-062-32`) | medium | `implementer_agent` |

### Oleada 2 — instalador

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| I-01 | `docs/sprints/066-core-pipeline/INSTALLER_WRITE_ENUMERATION.md` | create: cada escritura, borrado y enlace de `scripts/install.py`, con su función y la unidad que la cubre (D8) | medium | `doc_orchestrator` |
| I-02 | `hooks/safe_write.py` | modify: crear un directorio y crear un enlace sin seguir enlaces; paired `tests/test_safe_write.py` | high | `implementer_agent` |
| I-03 | `scripts/install.py` | modify: lecturas y escrituras de JSON, y el registro de rechazos de D7; censo de `tests/test_hook_writes.py`; crea su test, `tests/test_install_links.py` (`KI-063-8`) | high | `implementer_agent` |
| I-04 | `scripts/install.py` | modify: los tres hooks de git; censo de `tests/test_hook_writes.py`; paired `tests/test_install_links.py` (`KI-063-6`) | high | `implementer_agent` |
| I-05 | `scripts/install.py` | modify: enlaces del bridge y borrado de skills retiradas; censo de `tests/test_hook_writes.py`; paired `tests/test_install_links.py` (`KI-063-6`, `KI-063-7`) | high | `implementer_agent` |
| I-06 | `scripts/install.py` | modify: fecha de registro de D9; censo de `tests/test_hook_writes.py`; paired `tests/test_install.py` (`KI-063-13`) | medium | `implementer_agent` |
| I-07 | `scripts/install.py` | modify: importa el `hooks/safe_write.py` del framework antes que el del host; paired `tests/test_install.py` (`KI-063-12`) | low | `implementer_agent` |
| I-08 | `scripts/session_start.py` | modify: los dos mensajes de `HOST_FILE_REFUSED` dicen que la instalación puede estar incompleta; paired `tests/test_session_protocol.py` (requisito 8 del borrador del instalador) | low | `implementer_agent` |

### Oleada 3 — gates y boot

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| B-01 | `scripts/session_start.py` | modify: orden de importación, como I-07; paired `tests/test_session_protocol.py` (`KI-063-12`) | low | `implementer_agent` |
| B-02 | `scripts/bridge_state.py` | modify: un `.cursor` sin permiso da un aviso y no un traceback; paired `tests/test_bridge_state.py` (`KI-063-10`) | low | `implementer_agent` |
| B-03 | `scripts/bridge_state.py` | modify: D11; paired `tests/test_bridge_state.py` (`KI-063-11`) | medium | `implementer_agent` |
| B-04 | `scripts/loop_guard.py` | modify: orden de importación, como I-07; paired `tests/test_loop_guard.py` (`KI-063-12`) | low | `implementer_agent` |
| B-05 | `scripts/cursor_adapter.py` | modify: orden de importación, como I-07; paired `tests/test_cursor_adapter.py` (`KI-063-12`) | low | `implementer_agent` |
| B-06 | `scripts/session_probe.py` | modify: los dos avisos proponen `scripts/graph_update.py`; paired `tests/test_session_probe.py` (`KI-063-14`) | low | `implementer_agent` |
| B-07 | `workflows/start_workflow.md` | modify: la fila `read_graph` nombra `scripts/graph_update.py`; la sesión principal regenera `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` con `scripts/map_workflows.py` (`KI-063-14`) | low | `doc_orchestrator` |
| B-08 | `scripts/check_graph_usage.py` | modify: usa la fecha de I-06; paired `tests/test_check_graph_usage.py` (`KI-063-13`) | medium | `implementer_agent` |
| B-09 | `docs/sprints/066-core-pipeline/HOOK_PAYLOAD_RECORD.md` | create: los campos del payload que recibe un hook en la sesión principal y en un subagente, sin contenido de prompts. Necesita el paso H2 | low | `doc_orchestrator` |
| B-10 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify: al cierre, estado de las 15 filas del apéndice 066 y una fila en el 065 para `KI-066-3` | low | `doc_orchestrator` |
| B-11 | `scripts/graph_first_guard.py` | modify: D10, después de B-09; paired `tests/test_graph_first_guard.py` (`KI-063-16`) | medium | `implementer_agent` |

### Pasos humanos

| # | Paso | Por qué no lo hace el agente | Cuándo |
| :--- | :--- | :--- | :--- |
| H1 | Crear la etiqueta `host-finding` en GitHub (`KI-066-1`). Hecho cuando la página de etiquetas la lista | El broker no tiene esa operación y la red del sandbox no llega a la API de GitHub | En cualquier momento |
| H2 | Ejecutar una sesión `claude -p` en un proyecto desechable, que `implementer_agent` prepara fuera del repositorio y sin commit, cuyo hook guarda los nombres de los campos que recibe | Una sesión del agente no puede iniciar otra fuera del sandbox | Antes de B-09 |
| H3 | Tras el despliegue, reinstalar la copia del hook del grafo y el bridge del núcleo, y reiniciar Claude Code | `.claude/settings.json` y esa copia no se pueden escribir desde el sandbox | Tras el despliegue |

---

## Dependencies

| Package | Version | Why the standard library and the existing dependencies do not suffice |
| :--- | :--- | :--- |
| None | — | `tomllib`, de la biblioteca estándar, lee `pyproject.toml` |

---

## Mechanisms

| Mechanism | Deterministic or agent judgment | Invoker (`RA-16`) |
| :--- | :--- | :--- |
| Consulta aislada de git (`hooks/git_data.py`) | script | `hooks/on_commit.py`, `scripts/submodule_purity.py` |
| Fecha de registro del hook del grafo | script | La escribe `scripts/install.py`; la lee `scripts/check_graph_usage.py` (`workflows/close_workflow.md`) |
| Comparación de los ajustes del núcleo | script | `scripts/session_start.py --boot`, por `scripts/bridge_state.py` |

---

## Cost

| Field | Value | Reproduce |
| :--- | :--- | :--- |
| Delegation | `native` | `docs/active_state.json` `delegation_mode` |
| Work units | 29 | Filas de las tablas Work: S 10, I 8, B 11 |
| Subagents dispatched | hasta 29 de ejecución, más las Phases 2 a 4 y dos gates por oleada | `agent_assignment.md` puede agrupar unidades de texto del mismo asignado |
| Prior session ratio | 2.7 en esta sesión, con 218340 tokens de contexto | `python3 scripts/session_cost.py --bound` |

La sesión se suspende al menos al final de cada oleada; `task_scope.md` fija los puntos.

---

## Tests

"Función" indica una llamada directa a la función en la base, que no tiene código de salida.

| Check | Fails against the current tree? | Observed at base |
| :--- | :--- | :--- |
| Un programa plantado no se ejecuta en el commit (S-02, S-03) | **Yes** | unverified en esta sesión: medido en el 063 con el prototipo del borrador, siete ataques en los que el programa se ejecuta con git normal; S-02 repite esos casos como tests |
| La comprobación de cadenas acepta un cambio de pin y un subdirectorio (S-04) | **Yes** | `check_remediation_chain.py --range <base>..HEAD` → exit 2 en los dos casos, `no such path`; control sin ellos, exit 0 |
| Un programa nombrado por la configuración de `.agents` no se ejecuta (S-05) | **Yes** | `python3 .agents/scripts/submodule_purity.py` con `core.fsmonitor` plantado → el programa se ejecuta |
| `submodule_purity.py` no aprueba cuando git falla (S-05) | **Yes** | La misma orden, con un archivo ajeno y la configuración rota → exit 0, "clean"; control sin romperla, exit 2 |
| El push que reescribe `main` se rechaza con `replace` y con `grafts` (S-06) | **Yes** | `hooks/on_push.py` → exit 0 en los dos; control, exit 1. Con D4, `merge-base` da 1 en los dos y 0 en un avance normal |
| `server.PEM`, `x.KEY`, `Secrets.json`, `CREDENTIALS.JSON` y `prod.ENV` se rechazan (S-07) | **Yes** | Función `is_forbidden_secret_file` → False en los cinco; control `server.pem`, True |
| Las formas comunes de un secreto se detectan (S-08) | **Yes** | Función `find_hardcoded_secret` → no detecta ninguna de las diez formas probadas; control `API_KEY = "..."`, detectada |
| Dependencias en `pyproject.toml` (S-09) | **Yes** | `PACKAGE_NAME` sobre una línea con extras, con URL y con marcador → ningún nombre; sobre la lista en una línea → `dependencies` |
| Dependencias en requirements (S-10) | **Yes** | `PACKAGE_NAME` sobre `requests` y `requests[socks]>=2` → ningún nombre; control `requests>=2` → `requests` |
| El instalador no escribe a través de un enlace (I-03 a I-05) | **Yes** | `install.py --target claude` → exit 0 en los siete casos; entradas creadas fuera: `.mcp.json` 1, `.claude/settings.json` 1, `.claude` 62, `.claude/skills` 30, `.claude/agents` 14, `.claude/commands/agents` 13, hook `pre-push` 1; control sin enlace, 0 |
| Con un destino rechazado se instalan los demás hooks de git y se quita la exclusión de `with_env.py` (I-03 a I-05) | **No** — protección de la base que D7 conserva | unverified: la base no rechaza ningún destino, así que el caso no existe en ella |
| Un módulo del host no sustituye al del framework (I-07, B-01, B-04, B-05) | **Yes** | Los cuatro scripts con `PYTHONPATH` en la raíz del host → cargan el módulo del host; sin `PYTHONPATH`, el del framework |
| Un `.cursor` sin permiso no rompe el boot (B-02) | **Yes** | Función `bridge_stale` → `PermissionError` |
| El boot detecta ajustes del núcleo incompletos (B-03) | **Yes** | Función `bridge_stale` con `.claude/settings.json` igual a `{}` → False |
| Las búsquedas anteriores al registro del hook no paran el cierre (B-08) | **Yes** | unverified en esta sesión: el cierre del 063 dio exit 2 con 17 transcripts (`KI-063-13`) |
| La guarda del grafo juzga al subagente por su propio transcript (B-11) | **Yes** | unverified en esta sesión: Gate 2 del 063 midió exit 0 con el transcript principal y exit 2 con el del subagente (`KI-063-16`) |
| El test del límite de tiempo es estable (S-01) | **Yes** | unverified: es intermitente; la auditoría del 063 lo vio fallar en 2 de 5 ejecuciones. Hecho cuando pasa con un retardo forzado antes de escribir `git.pid` |

---

## Verification

| Command | Expected | Dry run | Positive control |
| :--- | :--- | :--- | :--- |
| `FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` | exit 0 | run at close: la suite completa es lenta (3444 tests en el cierre del 063) | n/a: comprueba un exit |
| `make verify` | exit 0 | run at close: incluye la suite completa | n/a: comprueba un exit |
| `python3 scripts/graph_battery.py` | exit 0 | exit 0 | n/a: comprueba un exit |
| `python3 scripts/check_host_terms.py` | exit 0 | exit 0 | n/a: comprueba un exit |
| `grep -n "graphify update \." scripts/session_probe.py` | no output | dos líneas, 125 y 136: el defecto sigue presente | La misma orden en la base da esas dos líneas |
| `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | exit 0 | run at close: la rama no tiene todavía commits `fix(` | n/a: comprueba un exit |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/sprints/066-core-pipeline/INSTALLER_WRITE_ENUMERATION.md` | Nuevo (I-01) |
| `docs/sprints/066-core-pipeline/HOOK_PAYLOAD_RECORD.md` | Nuevo (B-09) |
| `workflows/start_workflow.md` | Fila `read_graph` (B-07) |
| `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | Regenerado con B-07 |
| `docs/roadmaps/core/pipeline/021-030-program-queue.md` | Estado de las filas del apéndice 066 y fila nueva en el 065 (B-10) |
| `README.md` | Recuento de scripts, si `check_readme_counts.py` lo pide |
| `CHANGELOG.md` | Entrada `[Unreleased]` en el cierre |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| `F-055-N1`: puntos de ejecución fuera del sandbox que el agente puede escribir | Sigue abierto en `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`. D2 y D3 quitan una vía y no lo cierran |
| Escrituras que I-01 encuentre en otros scripts que el instalador llama | Se anotan como `KI` con destino en el apéndice 064 |
| Codex y Cursor | Apéndice 064, el sprint siguiente |
| `KI-066-3`: tres `SKILL.md` sin procedimiento escrito | Ninguna unidad usa esas skills. Apéndice 065; B-10 añade la fila |

---

## Abort criterion

1. **Aislamiento (S-02, S-03, S-05).** Se retira si el hook lista otras rutas o lee otro contenido que el que
   guarda `git commit`, o si un programa plantado se ejecuta. `KI-062-39` seguiría abierto como `S0` y el
   humano decide si se despliega.
2. **Secretos (S-08).** Antes del commit, la forma nueva se ejecuta sobre todos los archivos con seguimiento del
   núcleo. Si marca una línea legítima que no se puede excluir sin perder una de las diez formas de `Tests`, se
   retira la parte que la marca y su forma queda anotada como `KI`.
3. **Dependencias (S-09, S-10).** Si una ronda de Phase 7 abre un `S0`-`S2` en ellas, se revierten y no se
   remedian una segunda vez.
4. **Instalador (I-03 a I-05).** Si dos rondas seguidas de Phase 7 abren un `S0`-`S2` en la misma unidad, se
   para y se replanifica con el humano.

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
