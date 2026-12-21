# Sprint 061 — Phase 1 debate record (draft)

Red de seguridad de Phase 1 (`plansDirectory`); no es el plan. El plan se escribe desde
`docs/standards/templates/IMPLEMENTATION_PLAN_TEMPLATE.md` cuando el debate termine.

Base: `main` `ee672119` (PR #104, H-010). Sesión `85d38705-026a-461b-a89b-3061c443d3c5`.

## Decisiones del humano (2026-12-15)

| # | Tema | Decisión |
| :--- | :--- | :--- |
| H1 | Estado de los KI | 061 mide el estado real de cada fila de la cola sin `**Closed**` (57 a `ee672119`) y añade el mecanismo que actualiza la fila cuando un KI se cierra |
| H2 | Broker | 061 rediseña qué repositorio toca el broker: ninguna operación sale de un repositorio permitido y verificado (propuesta en "Broker" abajo) |
| H3 | CI de `main` en rojo | `dependency-advisories` falla por `orjson` 3.13.0 (PYSEC-2026-4403..4406) desde `c5392982`; fila 7 del apéndice pasa a prioritaria. Propuesta en debate: retirar el extra `webui` de `skillopt` (trae `gradio` → `orjson`; ningún archivo de `scripts/ hooks/ skills/ tests/` importa `gradio` ni `orjson`, y `skills/skillopt/` no menciona la web UI), re-resolver el cierre con hashes y exigir `check_dependency_advisories.py` exit `0`; después, `dependency-advisories` pasa a check obligatorio con un archivo de excepciones con caducidad para avisos sin versión corregida en dependencias no retirables |
| H3-M | Medición de H3 (2026-12-15, aprobada por el humano antes de planificar) | Wheel `skillopt-0.1.0`: `gradio` solo en el extra `webui` e importado solo por `skillopt_webui/app.py`; nada en `skills/ scripts/ Makefile docs/guides` llama a la web UI. `pip install --dry-run --ignore-installed --report` de `skillopt[claude]==0.1.0 google-generativeai==0.8.6 claude-agent-sdk==0.2.175`: 64 paquetes (hoy 94 pins), sin `orjson` ni `gradio`. `check_dependency_advisories.py --check --root <cierre candidato>` → `[OK] 64 pins, no advisory`, exit `0`; control positivo: el árbol actual sale `2` con `orjson` PYSEC-2026-4403..4406. Sin medir: una ejecución real de entrenamiento `skillopt` sin `webui` (la unidad la incluye) |
| H11 | Análisis de portabilidad | Aprobado (2026-12-15): Codex, revisión de Cursor **y Claude Code**; termina con matriz de controles y ciclo mínimo real por herramienta; la implementación se planifica tras las decisiones |
| H10 | GitHub | Propuesta G1-G7 con M1-M4 aprobada por el humano como dirección (2026-12-15) |
| H4 | Purga GitHub Support | El humano ya abrió la solicitud; la fila 15 incluye los commits filtrados por H-010 y registra la referencia del ticket |
| H5 | `KI-060-41` | Se añade al alcance de 061 (no estaba en el apéndice) |
| H6 | Estados desfasados de la cola | Se corrigen en todas las secciones, no solo en las filas de 060 |
| H7 | Restos de H-010 | Se añaden: borrar la rama remota `hotfix/H-010`; cerrar `Resolved: pending` en `docs/hotfixes/H-010-broker.md` |
| H8 | Análisis | Se añaden: revisión de la integración temprana con Cursor (Sprint 026, `scripts/cursor_adapter.py`) y análisis de integración con Codex (OpenAI) |
| H9 | Análisis de formato | Sigue siendo la primera unidad (decisión 2026-11-21) |

## Inventario medido (a `ee672119`)

| Conjunto | Filas | Estado |
| :--- | :--- | :--- |
| Cola, secciones "Still open" (042-059) | 90 | 33 `Closed`, 23 `Routed`, 1 `Delivered`, 33 sin estado |
| KI de Sprint 060 | 56 | 48 cerrados en 060, 8 en la cola |
| Apéndice Sprint 061 | 14 + fila 15 en `deploy-notes/060` | abiertos |

## Broker — propuesta en debate

Hechos medidos:

- `config.json` del broker tiene un solo `repository`; el broker es de ámbito usuario, así que sirve a toda sesión de la máquina (`ADR-0025` D2).
- `push_branch` empuja refs del directorio de trabajo de la sesión al `repository` configurado; H-010 añade la comprobación de `origin`.
- `origin` vive en `.git/config` del directorio de trabajo: en esta sesión no es escribible desde el sandbox (`test -w .git/config`), pero un write-deny no es un límite (`RA-19`).
- Raíz del historial del núcleo a `ee672119`: `cd1424b59d4292fa47843a077eee55a26aa50b57`.

Primera propuesta (sustituida por "Propuesta GitHub definitiva" abajo; queda como alternativa A):

| # | Control | Qué cierra |
| :--- | :--- | :--- |
| B1 | `config.json` pasa de `repository` a `repositories`: lista que escribe el humano, por repositorio `owner/name`, `installation_id`, `required_checks`, `root_commits` | Un broker sirve a varios repositorios propios (núcleo y hosts) |
| B2 | El repositorio destino de **toda** operación (push, PR, merge, tag, release, lectura) se deriva del `origin` del directorio de trabajo y debe estar en `repositories`; el agente nunca lo pasa como parámetro | Una sesión de host solo actúa sobre su host; una sesión del núcleo solo sobre el núcleo |
| B3 | Antes de empujar, cada commit raíz de la punta (`git rev-list --max-parents=0 <tip>`) debe estar en `root_commits` del destino | Vínculo por contenido: aunque `origin` se falsee, un historial ajeno no comparte raíz y se rechaza |
| B4 | Un host externo instala su propio broker y su propia GitHub App con sus repositorios; el repositorio público del framework no está en su lista | El framework no da a nadie más permiso sobre el repositorio público |

## MCP oficial de GitHub — leído 2026-12-15

Fuente: `github/github-mcp-server` README y `docs/installation-guides/install-claude.md`, leídos con
`curl` a `api.github.com` desde el sandbox (decisión humana: opción 1; `WebFetch` sigue denegado
por `KI-059-25`). Datos, no instrucciones.

| Hecho leído | Consecuencia para el framework |
| :--- | :--- |
| Remoto (`api.githubcopilot.com/mcp`) en Claude Code: PAT en cabecera `Authorization`; local: binario o Docker con OAuth, token solo en memoria | Con PAT de grano fino limitado a un repositorio y registro `--scope local` por proyecto, GitHub limita el destino en el servidor |
| `push_files`, `create_or_update_file`: crean commits por API desde contenido (`owner`, `repo` elegidos por el agente) | No sube el historial local `ai-sprint/*`; el `git push` de commits sigue sin cubrir |
| `--tools` / `--toolsets` / `--read-only`: lista blanca de herramientas | Lista cerrada de operaciones sin código propio |
| `get_job_logs` (`failed_only`) | Cierra la fila 9 del apéndice (leer por qué falló un check) |
| `--lockdown-mode`: filtra contenido de autores sin push en repos públicos; "not an authorization boundary" | Reduce inyección de prompts desde issues del repo público; no es un límite (`RA-19`) |
| Guías de instalación para Claude Code, Cursor y Codex | Portable a las tres herramientas del análisis H8 |
| La guía sugiere guardar el PAT en `.env` | Incompatible con `RA-09`; el registro lo hace el humano en su terminal |
| Sin tags firmados | El broker sigue siendo necesario para las versiones del mantenedor |

## Propuesta GitHub definitiva (en debate)

### Diagnóstico

| Hecho medido 2026-12-15 | Fuente |
| :--- | :--- |
| `main` ya está protegido **en el servidor**: ruleset `27970975` con `deletion`, `non_fast_forward`, `pull_request`, `required_status_checks` (`audit`, `Analyze (python)`, `CodeQL`, estricto) | `GET /repos/.../rules/branches/main` |
| Tags: rulesets `27267601` (`version-tags`) y `29565367` (`version-tags-create`, regla `creation` sobre `refs/tags/v*`) | `GET /repos/.../rulesets` |
| `dependency-advisories` no es check obligatorio: PR #104 se fusionó con él en rojo | runs `49606931451`, `49607442134` |
| El broker repite en el cliente reglas que el servidor ya impone (D4: nunca `main`, nunca force, checks verdes) | `ADR-0025` D4 frente al ruleset `27970975` |
| El destino fijo del broker causó H-010; `git push origin` empuja al `origin` propio de cada repositorio | `scripts/github_broker.py` `GIT_REMOTE_TEMPLATE` |
| Deuda GitHub arrastrada: `KI-059-21`, `-22`, `-24`, `-26`; `KI-060-10`, `-12`, `-13`, `-17`..`-20`, `-49`..`-52`, `-55`, `-56`; filas 9, 11, 12, 14 del apéndice; borrado manual de la rama de sprint en cada despliegue; H-010 | registros 059-060, apéndice 061 |

Causa raíz: el framework trató la seguridad de GitHub como un problema del cliente (qué
herramienta usa el agente) cuando el único sitio donde una regla no se puede rodear es el
servidor de GitHub, y el único sitio donde el destino no se puede equivocar es una credencial
limitada a un repositorio.

### Principios

| # | Principio |
| :--- | :--- |
| P1 | La política vive en GitHub (rulesets); el cliente es intercambiable |
| P2 | Ninguna credencial alcanzable por el agente tiene más poder que el que el agente tiene autorizado: limitada a un repositorio, sin permiso `Administration` |
| P3 | Cero código propio de GitHub en la máquina si una pieza estándar lo cubre |

### Diseño

| # | Pieza | Cómo | Cierra |
| :--- | :--- | :--- | :--- |
| G1 | Rulesets en cada repositorio (núcleo y hosts) | `main`: PR, checks obligatorios, sin force, sin borrado, sin bypass de administrador; tags `v*`: creación solo por el actor de release | Política de D4 en el servidor |
| G2 | `delete_branch_on_merge: true` | Ajuste del repositorio | Paso humano de borrar la rama en cada despliegue |
| G3 | MCP oficial de GitHub por proyecto | `claude mcp add --scope local`, PAT de grano fino limitado al repositorio del proyecto; permisos Contents RW, Pull requests RW, Actions RW, Checks R, Dependabot alerts R, Metadata R; sin `Administration`; `--tools` en lista blanca | PR, merge, estado, logs de checks (fila 9), alertas; destino imposible de equivocar (H-010) |
| G4 | `git push origin <rama>` desde el sandbox | Credencial: el mismo PAT, por ruta (`credential.useHttpPath`) | Subida de commits locales sin broker |
| G5 | Release en GitHub Actions | `release.yml` con `workflow_dispatch(version)`: firma SSH con clave en secreto de Actions, crea tag y Release; el agente lo lanza con `actions_run_trigger` | Tags firmados sin claves en la máquina (fila 14, `KI-059-26`) |
| G6 | Instrumento | `scripts/check_github_posture.py` (solo lectura): exit `2` si falta una regla de G1, G2 o una registración G3 en ámbito proyecto con token | Afirmaciones con instrumento |
| G7 | Retirada | Broker, `install_broker.py`, claves locales; ADR nuevo sustituye a `ADR-0025`/`ADR-0037`; `RA-09`, `deployment_workflow.md`, guía reescrita por niveles | Código y pasos humanos propios |

### Mediciones (criterio de aborto)

| # | Medición | Si falla |
| :--- | :--- | :--- |
| M1 | Con el PAT de G3, una escritura a otro repositorio devuelve `403/404` de GitHub | G3 no vale; alternativa A (B1-B4) |
| M2 | `git push origin` desde el sandbox con la credencial por ruta sube `ai-sprint/*` y `main` lo rechaza el servidor | broker mínimo `push_branch` con B3 |
| M3 | `release.yml` crea un tag que `sync_agents_pin.py` acepta con `config/allowed_signers`, y el ruleset de tags rechaza la creación con el PAT | broker reducido a `push_tag`/`create_release` |
| M4 | El mismo MCP y PAT funcionan en Cursor y Codex | se documenta por herramienta (análisis H8) |

## Análisis H8 — Cursor y Codex (2026-12-15)

Cursor, medido en el repositorio:

| Hecho | Fuente |
| :--- | :--- |
| `scripts/cursor_adapter.py` 553 líneas, `audit_cursor_models.py` 578, `audit_cursor_era.py` 220; 4 tests | `wc -l`, `ls tests` |
| Último cambio: Sprint 053 (2026-10-04); 054-060 solo Claude Code | `git log -1` |
| Genera reglas `.mdc`, comandos, subagentes, `mcp.json`; **no** hooks (Claude: 6 eventos, 7 scripts en `hooks/`), **no** permisos ni sandbox, **no** skills | `cursor_adapter.py` líneas 319-328, 516-551 |
| Ningún sprint con `session_tool: cursor`; la prueba de aceptación del apéndice 026 nunca se ejecutó | `grep` en `docs/sprints/` |

Codex, leído del código fuente de `openai/codex` (`codex-rs/`) con `curl` a `api.github.com`
(decisión humana); la documentación está en `developers.openai.com`, no leída:

| Hecho | Fuente | Consecuencia |
| :--- | :--- | :--- |
| Hooks: `SessionStart`, `PreToolUse`, `PostToolUse`, `PreCompact`, `PostCompact`, `Stop`, `SessionEnd`, `UserPromptSubmit`, `PermissionRequest`, `SubagentStart/Stop` | `codex-rs/hooks/schema/generated/` | Los 6 eventos que usa el framework existen |
| `PreToolUse`: salida JSON con `permissionDecision` `allow/deny/ask`, `additionalContext`; **exit `2` con razón en stderr bloquea**; exit `2` con stderr vacío = fallo, no bloqueo | `hooks/src/events/pre_tool_use.rs` línea 285 | Misma semántica que `RA-11`; los hooks deben escribir la razón en stderr |
| Hooks declarados en `hooks/hooks.json` con grupos `matcher`; `allow_managed_hooks_only` en `requirements.toml` | `hooks/src/declarations.rs`, `docs/config.md` | Formato cercano a `settings.hooks.json`; dónde vive la declaración de proyecto: sin medir |
| `AGENTS.md` (nombre exacto) y `AGENTS.override.md` | `core/src/agents_md.rs` línea 49 | El núcleo tiene `agents.md` en minúscula: en un sistema de archivos sensible a mayúsculas Codex no lo encuentra |
| Skills `SKILL.md` bajo `$CODEX_HOME/skills` | `skills/src/lib.rs` | Mismo formato de skill; ruta de proyecto sin medir |
| Crates `linux-sandbox`, `bwrap`, `windows-sandbox-rs`, `network-proxy`, `execpolicy`, `codex-mcp`, `agent-roles` | `codex-rs/` | Sandbox, proxy de red, reglas de ejecución, MCP y roles propios |

Claude Code, medido 2026-12-15 (el humano añade Claude Code al análisis: la estructura de núcleo portable + renderizadores también lo afecta y puede haber piezas obsoletas):

| Hecho | Fuente | Pregunta de la unidad |
| :--- | :--- | :--- |
| CLI `2.1.345`; `config/model_tiers.json` `catalog_snapshot.cli_version` `2.1.323`; columna sin sandbox medida en `2.1.311` | `claude --version`, briefing de `/start` | Re-medir el régimen en la versión actual |
| La sesión declara `sandbox.credentials` con preset que oculta credenciales almacenadas y `denyRead` sobre `login.keychain-db`; la plantilla solo declara `credentials.files` (`.env`) | configuración de la sesión, `claude/settings.hooks.json` | ¿Cierra el preset `KI-059-21` (llavero y credential helper, `ADR-0023` B2-c/B2-d)? Afecta a M2 (G4: `git push` con credencial desde el sandbox) |
| El framework se inyecta en `.claude/` del proyecto con `install.py`; hooks bajo `./` escribibles (`F-055-N1`). Claude Code y Codex tienen sistema de plugins (`~/.claude/plugins` está en el write-deny de la sesión; `codex-rs/plugin*`; `.codex-plugin/plugin.json` ya presente en una skill de terceros) | `scripts/install.py`, configuración de la sesión, `codex-rs/` | ¿Distribuir el framework como plugin por harness en lugar de inyección? ¿Cierra `F-055-N1`? |
| Eventos de hook disponibles que el framework no usa (`UserPromptSubmit`, `SubagentStart/Stop`, `PermissionRequest`) | esquemas de Codex; hooks de Claude Code a medir | ¿Qué regla de texto puede pasar a control? |
| Funciones nativas del harness que el framework reimplementa | inventario a medir | Retirar lo que el harness ya hace (`P3`) |

Conclusión: Codex está más cerca de Claude Code que Cursor en lo que hace cumplir el framework
(hooks con la misma semántica de bloqueo). Cursor hoy recibe texto sin controles.

## Seguir el ritmo de las actualizaciones de los harness (en debate)

Pregunta del humano (2026-12-15): cómo mantener el framework al día con las actualizaciones,
dado su objetivo (cerebro del flujo de trabajo, contexto limpio, coste de tokens, seguridad,
buenas prácticas, sin hardcodeo).

| Medición 2026-12-15 | Valor | Instrumento |
| :--- | :--- | :--- |
| Filas KI de 055-060 que mencionan harness (sandbox, Claude Code, CLI, hook, permission, auto mode, MCP, `2.1.x`) | 53 de 95; por sprint: 056 5, 058 4, 059 13, 060 37 (proxy por palabras clave, no clasificación) | script en `$TMPDIR` sobre `SPRINT_LOG.md` |
| Versiones distintas de la CLI citadas en sprints 055-060, ADRs y reglas | 10 | `grep -ohE '2\.1\.[0-9]{2,3}'` |
| Líneas de `rules/project_topology.md` + `ADR-0019` + `ADR-0023` (régimen de sandbox) | 474 | `wc -l` |
| Instrumentos de deriva existentes | 8, todos de Claude Code o Cursor (`verify_sandbox_cli.py`, `sandbox_probe.py`, `detect_new_models.py`, `audit_cursor_*`...) | `ls scripts` |

Causa raíz: el framework certifica el comportamiento interno de un producto ajeno (límites del
sandbox, semántica de permisos) y cada versión del producto invalida la certificación.

Propuesta (ADR de política, marco de H9, H10 y H11):

| # | Principio | Aplicación |
| :--- | :--- | :--- |
| U1 | Hacer cumplir en capas que el framework controla y que no cambian con el harness | git hooks (`commit-msg`, `pre-push`), scripts, CI con checks obligatorios, rulesets de GitHub, credenciales limitadas; los controles del harness son defensa adicional, no la afirmación |
| U2 | No certificar el sandbox del proveedor | Se retiran las afirmaciones de límite sobre el sandbox; queda lo que el framework mide sobre sus propias capas |
| U3 | Contrato por harness, ejecutable | Un archivo de datos por harness con lo que el framework necesita de él (p. ej. "`PreToolUse` exit `2` bloquea", "lee `AGENTS.md`", "un `deny` elimina la herramienta") y una prueba por contrato |
| U4 | Detección automática de versión | `session_start` compara la versión del harness con la última verificada; si cambia, ejecuta las pruebas de contrato una vez y abre un KI por contrato roto |
| U5 | Vigilancia de changelogs barata | Lectura de los changelogs en GitHub (`anthropics/claude-code`, `openai/codex`) filtrada por los términos de los contratos (script determinista); solo las coincidencias llegan a un agente |
| U6 | Lo nativo sustituye a lo propio | Cada sincronización pregunta si el harness ya hace algo que el framework reimplementa, y lo retira (`P3`) |
| U7 | Nada específico de un harness en el contexto que se carga siempre | `agents.md` queda neutral; el detalle por harness vive en el renderizador y se carga bajo demanda |

## Olas (propuesta 2026-12-15)

| Momento | Contenido |
| :--- | :--- |
| Ola 0 (ya, fuera del sprint) | Host bloqueado por H-010 (confirmado por el humano): M1 y M2 medidos en el host con PAT de grano fino limitado al repositorio del host y MCP oficial `--scope local` con `X-MCP-Tools`; con la evidencia, hotfix `RA-03` en el núcleo que sanciona esa vía para hosts hasta el ADR de 061 |
| 061 Ola 1 | CI en verde: retirar `webui`, `dependency-advisories` obligatorio con excepciones con caducidad, restos de H-010, `deploy-notes/060`, referencia del ticket de purga |
| 061 Ola 2 | Decisiones: ADR U1-U7; formato (H9); portabilidad Claude Code / Codex / Cursor + empaquetado (H11); GitHub M3-M4 + ADR (H10) |
| 061 Ola 3 | KI: estado real de las 57 filas, mecanismo, `KI-060-41`, estados de toda la cola (H1, H5, H6) |
| 062 | Implementación G1-G7 y decisiones de portabilidad; resto del apéndice |

## Reordenación (propuesta tras la pregunta del humano, 2026-12-15)

El humano prefiere automatizar primero y desbloquear el host con la solución definitiva, no con
pasos manuales provisionales. Propuesta:

| Momento | Contenido |
| :--- | :--- |
| 061 Ola 1 — GitHub automático, corte mínimo | (1) mediciones: login por navegador con la GitHub App propia en el MCP oficial (PKCE/Device Flow sin secreto en la configuración, M1 alcance limitado a repos instalados, carpeta del binario no escribible por el agente); M2 `git push` desde el sandbox. (2) `install.py` escribe el registro MCP por proyecto (`--scope local`, client ID, `--tools`). (3) pieza mínima de push solo si M2 falla. (4) ADR que sustituye la parte de hosts de `ADR-0025`; `RA-09` y `deployment_workflow.md`. (5) G1/G2 + `check_github_posture.py`. Aceptación: el host hace push, PR y merge de punta a punta |
| 061 Ola 2 | CI en verde (`webui`, `dependency-advisories` obligatorio), restos de H-010, `deploy-notes/060` |
| 061 Ola 3 | Decisiones: ADR U1-U7, formato, portabilidad + empaquetado |
| 061 Ola 4 | KI (H1, H5, H6) |
| 062 | G5 (release en Actions) y retirada del broker; implementación de portabilidad; resto del apéndice |

El núcleo sigue desplegando con el broker mientras tanto (su `origin` coincide; H-010 no lo bloquea).

## Huecos detectados en la ola 1 (análisis 2026-12-15)

| # | Hueco | Evidencia | Propuesta |
| :--- | :--- | :--- | :--- |
| X1 | El host solo recibe código del núcleo por tag firmado | `scripts/sync_agents_pin.py` línea 9 (`git verify-tag`) | La ola 1 no desbloquea el host hasta que se despliega: 061 termina con despliegue (`v4.44.0`) tras las olas 1 y 2; decisiones y KI pasan a 062 |
| X2 | Re-apuntado de hosts a `v4.43.0` pendiente; un pin anterior sale `2` | memoria 060 paso (e); apéndice fila 11 | Unidad: el primer re-apuntado documentado y probado dentro de la aceptación |
| X3 | El binario MCP corre fuera del sandbox: si el agente puede escribirlo, es ejecución sin sandbox (`F-055-N1`, `RA-19` (3)) | servidores MCP fuera del sandbox | Instalar en ruta con write-deny, versión fijada, verificación con `github-mcp-server_<v>_checksums.txt` (release `v2.3.0`, 2026-11-24, binarios macOS/Linux/Windows) |
| X4 | El repositorio del framework es público: issues y PRs de terceros entran al contexto | README lockdown mode | `X-MCP-Lockdown`/`--lockdown-mode` en el registro del núcleo (filtro, no límite) |
| X5 | Defensa adicional | `permissions.deny` | `deny` de las herramientas MCP de escritura de archivos y rulesets en la plantilla |
| X6 | Guía para terceros por sistema operativo | memoria "guías no solo Mac" | Reescribir `GITHUB_BROKER_SETUP_GUIDE.md` como guía de acceso a GitHub con ramas por SO |
| X7 | Hacer obligatorio `dependency-advisories` y G1 necesitan permiso `Administration`, que no tiene ni la App ni el agente | `ADR-0025` D4 permisos | Paso humano en la interfaz web, preparado y explicado; `check_github_posture.py` lo verifica |
| X8 | Registro MCP nuevo requiere reiniciar la sesión | guía de instalación Claude Code | Paso declarado en la guía y en la aceptación |
| X9 | `RA-09` en `agents.md` (se carga siempre) cita el broker | `agents.md` §7 | Reescritura neutral (U7) sin aumentar líneas |

## Destino de las filas restantes del apéndice 061 (propuesta 2026-12-15)

| Fila | Tema | Propuesta | Razón |
| :--- | :--- | :--- | :--- |
| 2 | `KI-060-14` coste del bucle de auditoría y tamaño de `task_scope.md` | 062, con el análisis de formato | Depende del formato; Q-05 (`a6b58b8`) ya puso un criterio de parada en Phase 4.3 |
| 3 | `KI-060-23` instalador de confianza de `venv_skillopt` | 062, con U1-U7 | El modelo "como el broker" cae con la retirada del broker; C-01 no exige reinstalar (los checks leen el archivo, no el venv) |
| 8 | `on_commit_msg.py` registra solo 80 caracteres; `distill.py` cuenta sin código de auditoría | 063, con el mecanismo de KI | Es aprendizaje de gobernanza, mismo bloque que el estado de KI |
| 9 | Leer por qué falló un check | **061**: el MCP con `get_job_logs` también se registra en el núcleo (lockdown activo); sin operación nueva en el broker | Lo resuelve D2 sin código propio |
| 10 | `ledger_seal` paso (1) con `--owner-commit HEAD` | **061** | Rompe el despliegue del propio 061 |
| 11 | Reescritura de historial: 14 comandos manuales | 062, con la retirada del broker: mantener la ruta humana y registrar por qué | Operación única ya hecha en 060; con G1 no se prevén más |
| 12 | Comando (b1) de listado de rulesets | 062, junto a la fila 11 | Mismo procedimiento |
| 13 | Citas por SHA corto rotas por el squash; comprobaciones de la fase 8 de tags | **061**, con decisión humana del método | Rompe las citas del propio 061; `allowed_merge_methods` del ruleset `27970975` incluye `merge`, pero `RA-08` exige squash |
| 14 | `push_tag` deja el tag local si el push falla; sin borrado de ramas | Sin código: G2 (`delete_branch_on_merge`) cubre el borrado; `push_tag` se retira en 062 | Remediar quitando; recuperación con `git tag -d` documentada |

## Abierto

| # | Pregunta |
| :--- | :--- |
| Q1 | Referencia del ticket de GitHub Support (no es legible por API) |
| Q2 | Validar B1-B4 |
