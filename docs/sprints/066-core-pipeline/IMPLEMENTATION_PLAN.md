# Implementation Plan: Sprint 066 — open-s0-and-gate-defects

**Canonical path**: `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md`
**Branch**: `ai-sprint/066` · **Base**: `main` at `d8feaa60`
**Status**: `EXECUTING` (approved by the human on 2026-12-27). Enmienda 1 (D14, B-13 a B-19): aprobada por el humano el 2026-12-28. Enmienda 2 (D15, S-13, S-15, S-16, I-10): aprobada por el humano el 2026-12-28. Enmienda 3 (D16 a D20, S-17 a S-20 y B-20): tres series de tres rondas de auditoría, cada una con su replanificación del humano el 2026-12-28 (D17; D18 y D20; los tests de S-18); aprobada por el humano el 2026-12-28, con los límites `KI-066-14` y `KI-066-19`. Enmienda 4 (D21, D22, S-21 a S-25; sale B-20), tras el rechazo de QA Gate 1 en la ronda 1 de la oleada 1: aprobada por el humano el 2026-12-28, con el límite `KI-066-15` y las seis cadenas de D22; RV-66-117 corregido sin otra ronda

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
5. **Intake de un segundo host, 2026-12-27, con la oleada 1 empezada**: 20 hallazgos, con su veredicto en la sección
   `Sprint 066 intake` del mismo registro. Cinco son gates que aprueban en silencio (`S1`) y entran aquí (B-13 a B-15). La auditoría halló el primero también en `scripts/check_sprint_refs.py` (B-17).

El sprint termina cuando los siete `S0` están cerrados con un test que falla en la base, y cada defecto
menor está cerrado o tiene un destino escrito.

---

## Design

Las diez formas de secreto a las que se refieren D5, `Tests` y el criterio de aborto 2, con `V` como valor: `const apiKey = "V"`,
`export const API_KEY = "V"`, `{"api_key": "V"}`, `"api_key": "V",` en su propia línea, `{"password": "V"}`, `cfg["api_key"] = "V"`,
`connect(password="V")`, `self.password = "V"`, `api-key = "V"` y `export API_KEY=V`.

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | Alcance: las 15 filas del apéndice 066 más `KI-066-1`, `KI-066-2`, `KI-066-7`, `KI-066-10`, `KI-066-12` y `KI-066-16` a `KI-066-18`; `KI-062-32`, `KI-062-33` y `KI-066-15` salen al apéndice 065 (D21); `KI-066-8`, `KI-066-9` y `KI-066-11` quedan como límite (D15), y también `KI-066-14` y `KI-066-19` (D16, D21), aceptados por el humano el 2026-12-28, y `KI-066-20`, aceptado ese día con destino en el apéndice 065; `KI-066-3` a `KI-066-6`, `KI-066-13`, `KI-066-21` y `KI-066-22` salen al apéndice 065. Tres oleadas, cada una con sus dos gates: hooks, instalador, gates y boot | Dos sprints: la parte de seguridad ya bloquea el despliegue, y las filas 7, 11, 13 y 14 estorban a los gates de este mismo sprint | `python3 scripts/check_task_scope.py --current-sprint` → exit 0 |
| D2 | `KI-062-39` se cierra en el hook: `hooks/git_data.py` consulta el repositorio con un directorio git temporal sin su configuración (borrador del 063, reglas 1 a 7). Así el cierre no depende de quién escribió los archivos plantados | Rechazar layouts de `.git`: las rondas 1 y 2 del 063 hallaron layouts que lo evitan. Medir más el sandbox: solo dice quién puede escribir los archivos, y el programa se ejecuta igual | Tests de S-02 y S-03 → exit 0 |
| D3 | `scripts/submodule_purity.py` usa el mismo aislamiento, aplicado a `.agents`, y un fallo de `git` sale con 2. Lee de la configuración real `core.filemode`, `core.ignorecase`, `core.symlinks` y `core.autocrlf`, los pasa como valores y copia `info/exclude`. Cambia la regla 5 del borrador, que lo dejaba fuera | Aislar sin esos valores: con `core.filemode=false` o una entrada en `info/exclude`, la consulta aislada ve cambios que no existen y el hook rechazaría cada commit del host (RV-66-4). Medir si el agente puede escribir el directorio git de `.agents`: el defecto está en ejecutar lo que nombra su configuración | Tests de S-05, uno por valor → exit 0 |
| D4 | `hooks/on_push.py` compara la historia guardada: `git --no-replace-objects -c core.commitGraph=false`, con `GIT_GRAFT_FILE` en el dispositivo nulo | Rechazar el push si existe `.git/info/grafts` o un `refs/replace`: bloquea usos legítimos de ambos | Tests de S-06 → exit 0 |
| D5 | El control de secretos gana una forma: nombre con palabra secreta, entre comillas o no, con prefijo (`const`, `export`, `self.`, `cfg[...]`, argumento con nombre), seguido de `=` o `:` y de un literal **entre comillas**. Sin comillas solo se acepta `export NOMBRE=valor`. No se aplica a archivos `.md`, que conservan las formas actuales. Medido con un prototipo sobre los archivos con seguimiento: 5 líneas marcadas, todas en `.md`. Residuo declarado: un secreto en una de estas formas dentro de un `.md` pasa, como hoy | Aplicarla también a `.md`: marca `CHANGELOG.md` y rechazaría cada cierre (RV-66-7). Aceptar valores sin comillas en cualquier forma: marca `password: process.env.DB_PASSWORD`, que es el patrón correcto | Tests de S-08 → exit 0, y el criterio de aborto 2 |
| D6 | **Retirada por D21.** Las dos unidades de dependencias parten de `4860e3c9` y `c8e8bfc4`, con un cambio: los nombres de un `pyproject.toml` son los de la regla de líneas de `v4.45.0` sobre todo el archivo, unidos a los de las tablas TOML conocidas. Así una tabla desconocida se trata como en `v4.45.0`. Residuo declarado: en una tabla desconocida, una entrada que la regla de líneas no sabe nombrar, como `"requests[socks]>=2"`, pasa | Sustituir la regla de líneas cuando el archivo se lee como TOML, como hacía `4860e3c9`: es la causa del `S2` que revirtió la unidad en el 063 | Un test por tabla y por forma de la fila 15 → exit 0 |
| D7 | El instalador anota cada destino rechazado, ejecuta todos los pasos que no dependen de él, sale con `HOST_FILE_REFUSED` (4) y no escribe el lock. Si el rechazado es un archivo de ajustes que el control de `sandbox.excludedCommands` debía leer, el mensaje dice que sus exclusiones no se comprobaron. Si un archivo legible tiene una exclusión del host, se mantiene la base: exit 2 y nada escrito. I-03 a I-05 están hechas cuando se cumplen los requisitos 2 a 7 de `docs/sprints/063-core-pipeline/INSTALLER_LINK_WRITES_DRAFT.md` | Parar en el primer rechazo: deja sin instalar los hooks de git (RV-63-66, RV-63-69). Tratarlo como ausente: el control pasa con exit 0 (RV-63-64) | Tests de I-03 a I-05 → exit 0; `tests/test_install_permission.py` y `tests/test_install_with_env_render.py` pasan sin editarse |
| D8 | El trabajo del instalador empieza por una enumeración de todas sus escrituras, borrados y enlaces (I-01). Las unidades I-03 a I-05 cubren todas sus filas | Empezar por los casos medidos: cuatro rondas del 063 hallaron cada vez uno más | `tests/test_hook_writes.py`: `scripts/install.py` queda sin escrituras fuera de `hooks/safe_write.py`, salvo las que I-01 justifique |
| D9 | El instalador guarda en `.agent_state/` la fecha en que registra el hook del grafo por primera vez, y no la cambia al reinstalar. `check_graph_usage.py` juzga desde la más tardía entre esa fecha y su límite actual, sale con 2 si la fecha es futura e imprime la que usó. Sin fecha, juzga como hoy. Residuo declarado: el agente puede escribir ese archivo, y la fecha impresa es lo que permite verlo en el cierre. Corregido tras R3-1, aprobado por el humano el 2026-12-28: si la fecha no se puede guardar, el instalador no registra el hook del grafo en esa pasada, instala lo demás y sale con `HOST_FILE_REFUSED` (4); la instalación siguiente registra los dos | Usar la fecha de `.claude/settings.json`: cada reinstalación perdonaría las búsquedas anteriores | Tests de I-06 y B-08 → exit 0 |
| D10 | En un subagente, la guarda del grafo lee `<sesión>/subagents/agent-<agent_id>.jsonl`. La documentación de Claude Code dice que un hook recibe `agent_id` dentro de un subagente y que `transcript_path` es el de la sesión principal. Si ese archivo falta, deniega | Buscar la consulta en los dos transcripts: deja pasar al subagente que no consultó | Payload real capturado (H2) y tests de B-11 → exit 0 |
| D11 | El boot del núcleo compara `.claude/settings.json` con lo que el instalador escribiría. Si falta algo, sigue el camino de reinstalación que ya existe, que en el sandbox imprime un aviso | Comparar los archivos enteros: el humano puede tener claves propias | Tests de B-03 → exit 0 |
| D12 | `scripts/upstream_outbox.py`, que revisa el texto antes de publicarlo en un issue, conserva sus dos patrones sin filtros y añade el detector del hook con sus filtros, llamado sin ruta: las formas de `secret_forms_for(None)`, que incluyen la de D5. Un hallazgo que la marca eximiría en un commit cuenta aquí como hallazgo | Dejar solo sus dos patrones: la forma de D5 no protegería los issues públicos (RV-66-8). Cambiarlos por el detector: sus filtros dejarían pasar lo que hoy se rechaza | Tests de S-11 → exit 0 |
| D13 | La enumeración que exige `RA-19` tras un `S0` se repite en B-12: cada llamada a `git` y cada escritura de los módulos que alcanza un hook. Medido: `status`, `diff` y `ls-files` ejecutan `core.fsmonitor`, y `log` ejecuta `gpg.program` si `log.showSignature` está activo y el commit lleva firma. Las llamadas a `git log` y `git show -s` que ningún hook ejecuta quedan en `KI-066-5`, con destino en el apéndice 065 | Limitarse a las vías medidas: lo prohíbe `RA-19`. Corregir aquí solo `session_state.py`: deja las demás llamadas con el mismo defecto (RV-66-20) | B-12 lista cada llamada con su resultado. Si un hook ejecuta una de `KI-066-5`, o aparece un `S0`, su corrección entra en este sprint salvo decisión humana |
| D14 | Cuatro controles dejan de aprobar en silencio. **Ids de unidad**: `check_task_scope.py` (`PLAN_ROW`) y `check_sprint_refs.py` (`UNIT`, `UNIT_ID`) leen una letra, un guion, uno o más dígitos y una letra final opcional; en `check_task_scope.py` los ids de `task_scope.md` siguen sin filtro, como hoy. En `check_sprint_refs.py`, la parte de cada archivo que se compara con el plan acaba en el siguiente título `## `: en `agent_assignment.md` empieza en `## Staffing` y en `task_scope.md` en `## Work`. Así no se leen como unidades los grupos `K-<n>` de `## Dispatch groups` (RV-66-42) ni los hallazgos `F-<n>` de una sección posterior (RV-66-49). **Unidades en el registro de gates**: `check_gate_log.py` admite una columna `Unit` en la tabla de gates (la que tiene `Gate` y `Verdict`), situada después de `Verdict`; antes de `Verdict` es un aviso, porque la detección de filas comentadas lee las tres primeras celdas. Si está, las rondas y las notas se juzgan por gate y unidad, y los hallazgos por unidad y ronda, porque su tabla no tiene gate; `Remediation notes` y `Gate findings` deben llevarla también, y son avisos una celda `Unit` vacía y un id repetido en `Gate findings`. Si no está, esas reglas quedan como hoy. **Ids de hallazgo**: se comparan enteros, con la columna y sin ella. **Reproducción**: si los tests pasan en el padre (exit 0), `check_fix_reproduces.py` da `PASSES_ON_PARENT`, como hoy; un `error` de preparación en el padre y un exit distinto de 1 dan `WRONG_FAILURE`, como hoy; a esas reglas se añade una: con exit 1, el informe junit del padre debe leerse y tener al menos un test con `failure`, o el resultado es `WRONG_FAILURE` | Leer la unidad del texto de `Notes`: no tiene forma fija. Exigir la columna siempre: rechazaría los registros ya escritos. Filtrar los ids de `task_scope.md`: dejaría de avisar de uno con otra forma (RV-66-33). Un veredicto nuevo para el padre sin tests: `WRONG_FAILURE` ya dice que el fallo no es el del defecto | Tests de B-13, B-14, B-15 y B-17 → exit 0 |
| D15 | **Límite de los tres hooks nativos de git**: evitan errores; no detienen a quien escribe la orden de git, su entorno o los archivos de `.git/`. Aceptado por el humano el 2026-12-28 para la orden, su entorno y el objeto de commit sobrescrito (`KI-066-8`), y para `PYTHONPATH` en los hooks de Claude Code (`KI-066-9`). Aceptado por el humano el 2026-12-28 con la aprobación de esta enmienda: el resto de `.git/`, como `core.hooksPath` en su configuración (`KI-066-11`), y que `hooks/on_push.py` siga permitiendo borrar `main`, lo que seguido de su creación la reescribe. El docstring de los tres hooks lleva esta frase: `This native git hook catches mistakes. It does not stop whoever writes the git command, its environment or the files of .git/: --no-verify skips it.` En `hooks/on_commit.py` la frase habla de su ejecución como `pre-commit`, no de la de `PreToolUse`. Los tres docstrings, y los textos de `scripts/install.py` sobre esos hooks, dejan de decir que cubren todas las vías, todos los commits o todas las herramientas. El límite no retira D2 a D4. Además se corrige: **Líneas** (`KI-066-7`): `hooks/on_push.py` separa cada línea por sus tres últimos espacios, porque un nombre de ref no puede llevarlos y la expresión de origen sí; rechaza la línea que no tenga cuatro campos o cuyos dos ids no sean 40 o 64 dígitos hexadecimales; un id de 40 o de 64 ceros es la ref ausente. **Clon parcial** (`KI-066-7`): su consulta lleva `GIT_NO_LAZY_FETCH=1`. **Nombres prohibidos** (`KI-066-10`): `is_forbidden_secret_file` quita del final del nombre todos los puntos y caracteres de espacio (`str.isspace`) antes de compararlo, y rechaza también los que son exactamente `.pem` o `.key`; un cambio preparado con estado `D` de un archivo prohibido se permite, y cualquier otro estado se rechaza como hoy | Ignorar la línea que no se entiende: es el defecto. Enumerar en el límite cada vía medida: las rondas 1 y 2 hallaron otra cada vez. Aislar Python con `-I` en los hooks: `BASH_ENV` termina el hook antes de que Python arranque, y `--no-verify` se lo salta (`docs/decisions/ADR-0041-harness-policy.md:98`). Seguir rechazando el borrado: obliga a usar `--no-verify` para quitar un secreto del repositorio. Comprobar cada objeto con `git fsck`: coste por push sin medir, para un ataque que exige escribir en `.git/objects` | Tests de S-13, S-15, S-16 e I-10 → exit 0 |
| D16 | En un archivo `.json` (también `.json.example`), la forma entre comillas de D5 (`QUOTED_SECRET`) no marca un valor que sea una frase (`KI-066-12`). Es una frase el valor que cumple las cuatro condiciones, sobre su texto tal como está escrito en el archivo: (1) dos o más palabras separadas por un solo U+0020, sin ninguno al principio ni al final; (2) ningún otro carácter de espacio (`str.isspace`); (3) ninguna cifra (`str.isdigit`) y ningún `=`; (4) la primera palabra, sin distinguir mayúsculas y sin `:` al final, no es `bearer`, `basic` ni `token`. Las demás formas y los demás archivos quedan como en S-08, y también `secret_forms_for(None)`, que usa S-11. **Límite (`KI-066-14`, `S0`)**: en un `.json`, esa forma deja pasar todo valor que cumpla las cuatro condiciones, sea o no un secreto; por ejemplo, una contraseña hecha solo de palabras, `abcd efgh ijkl mnop` o un token sin cifras junto a otra palabra. Aceptado por el humano el 2026-12-28 con la aprobación de esta enmienda. **Se sigue rechazando** todo texto que S-08 marca y que no cumple alguna; por ejemplo, `Contraseña`, `Use at least 12 characters` o `Token expired`. Para esos sirve la marca de excepción dentro de una cadena de la misma línea, como `"//": "# secret-scan: allow <motivo>"`; en otra línea no sirve. El mensaje de rechazo aconseja hoy añadir la marca como comentario, lo que rompe un JSON: para un `.json` y un `.json.example`, después de nombrar la clave y el archivo, pasa a decir `If this is a false positive, add , "//": "# secret-scan: allow <reason>" right after that value, on the same line; if that object already has "//", use another key, such as "//2"; in an array of strings, put the marker inside the string. The reason is required and starts with a letter or a digit. The waiver is printed on every commit.` | Usar solo esa marca, sin regla: cambia el archivo de datos, un formateador la separa de su línea, y exime todos los valores de la línea, que en un JSON minificado es el archivo entero. Ignorar todo valor con un espacio, o toda frase sin una palabra de 12 o más caracteres con cifra: dejan pasar `Bearer` con un token corto o sin cifras, un token partido y una cadena de conexión (RV-66-70). Aplicarlo a todos los archivos: en los que admiten comentarios ya sirve la marca. Eximir los `.json` enteros: pierde `{"api_key": "V"}`, una de las diez formas | Tests de S-17 → exit 0 |
| D17 | Una excepción (`ALLOW_MARKER` de `hooks/on_commit.py`) exige un motivo, en todos los archivos: detrás de `allow` van uno o más U+0020 y después una letra o una cifra (`str.isalnum`); si no, no exime. El hook la anuncia con el nombre de la clave, el archivo y el número de línea, y **no imprime el motivo ni ningún otro texto de esa línea** (`KI-066-16`). El motivo se lee en el archivo | Imprimir el motivo hasta la primera comilla, o solo hasta el primer carácter que no sea letra, cifra o puntuación simple: en un CSV o un texto plano nada separa el motivo del valor siguiente, y se imprime (RV-66-83). No admitir la marca en JSON: un texto como `Contraseña` solo entraría con `--no-verify` | Tests de S-17 → exit 0 |
| D18 | **Retirada por D21.** El control de dependencias de `hooks/on_commit.py` lee también, como archivo de requirements, todo archivo `.txt`, `.in` o `.pip` que cumpla una de estas tres condiciones, sin distinguir mayúsculas (`str.casefold`): (1) su nombre contiene `requirements` o `constraints`; (2) una de sus carpetas se llama exactamente `requirements`, `constraints` o `reqs`; (3) es un `.in` con un solo sufijo y no se llama `Makefile.in`, `MANIFEST.in` ni `configure.in`. `_is_requirements_file` aplica esa regla, y `_is_manifest` reconoce lo que reconoce hoy más lo que ella acepta, siempre fuera de las carpetas de `VENDORED` (`KI-066-15`). Los archivos que no se pueden decodificar (`_manifest_text` → None) se tratan como hoy: con un sufijo de `TEXT_MANIFEST_SUFFIXES` rechazan el commit y con otro sufijo se omiten. Única excepción nueva: se omite también un `.in` si ninguna entrada de `MANIFESTS` está en su ruta, que es la regla de hoy, y las condiciones 1 y 2 no lo aceptan; así ningún archivo que hoy se rechaza por esto pasa. **Límite (`KI-066-19`, `S1`)**: cualquier otro archivo que declare dependencias pasa sin revisar y sin aviso, por ejemplo `dev.txt` fuera de esas carpetas, `setup.py`, `setup.cfg`, `Pipfile`, `go.mod` o `Cargo.toml`, y también un `.in` omitido por no poder decodificarse; el docstring de `_is_manifest` lo dice. Aceptado por el humano el 2026-12-28 con la aprobación de esta enmienda. **Rechazos de más**: un texto que no declara dependencias pide una línea `Dependency:` si su ruta cumple una condición, por ejemplo una plantilla `.in` con otro nombre, o prosa en `docs/constraints.txt` o en un `.txt` dentro de `reqs/`; y un archivo que las condiciones 1 o 2 leen por primera vez y que no se puede decodificar, como un `reqs/blob.txt` binario, rechaza el commit aunque lleve esa línea | Quitar la distinción de mayúsculas de toda la lista: `docs/X_REQUIREMENTS.md` pasaría a leerse como dependencias. Decidir por el contenido del archivo: una lista de palabras en un `.txt` parecería una lista de paquetes. Dejarlo en el 065: es un `S1` y la regla pide corregirlo antes de fusionar | Tests de S-18 → exit 0 |
| D19 | `scripts/upstream_outbox.py` revisa `recurs` como los demás campos de texto: un hallazgo en él hace fallar `check` y `export`, y un `recurs` nulo no se revisa (`KI-066-17`). Quedan sin revisar `id`, `pin`, `channel` y `status`, que tienen una forma cerrada o no se publican; el docstring lo dice | Exigir que `recurs` tenga la forma de un id: rechazaría avisos que hoy son válidos | Tests de S-19 → exit 0 |
| D20 | `get_staged_files` de `hooks/on_commit.py` pide la lista a git con `--ignore-submodules=none`, así que un gitlink añadido o movido figura en ella aunque un `.gitmodules` diga que se ignore (`KI-066-18`) | Aceptarlo como límite: es un `S1`, y `.gitmodules` es un archivo versionado, no el entorno de quien escribe la orden. Leer `.gitmodules` en el hook: repite lo que git ya hace con esa opción | Tests de S-20 → exit 0 |
| D21 | **Se revierten S-09, S-10 y S-18** (`23dfa3cd`, `e0e8be14`, `6ea50607`), una unidad por commit y en orden inverso, y el control de dependencias de `hooks/on_commit.py` vuelve a ser el anterior a S-09. QA Gate 1, ronda 1, halló que deja pasar sin línea `Dependency:` dos casos que la base rechaza: R1-1 (S-18) y R1-2 (S-09), los dos `S1`. El criterio de aborto 3 lo exige para S-09 y S-10; S-18 lee los archivos con funciones de S-10 y R1-1 es suyo. S-24 deja un test con los casos de R1-1 y R1-2, para que un tercer intento no los repita. **Límite aceptado por el humano el 2026-12-28 con la aprobación de esta enmienda (`KI-066-15`, `S1`)**: el control no lee `constraints.txt`, `base.in`, `reqs/dev.txt` ni `Requirements.txt`, además de los archivos de `KI-066-19`, y no avisa; ya era así en `d8feaa60`. Vuelven a estar abiertos `KI-062-32` y `KI-062-33` (`S2`). Los tres van al apéndice 065. Sale B-20: la frase de `rules/code_craft.md` que iba a corregir vuelve a ser cierta. S-25 corrige el docstring de `hooks/git_data.py` (R1-4). **Tipo de commit**: S-21 a S-23 llevan `revert(hooks): ... #066`, S-24 `test(hooks): ... #066` y S-25 `docs(hooks): ... #066`; ninguno lleva `fix(`: en S-21 a S-23 añadiría enlaces a las cadenas de D22. **Registro**: al anotar S-21 en `SPRINT_LOG.md`, `KI-066-15` pasa de cerrado a abierto con destino en el apéndice 065, y el límite de `KI-066-19` pasa a ser el de D21 | Corregir R1-1 y R1-2: lo prohíbe el criterio 3, y los intentos del 062 y del 063 también se retiraron en su Phase 7. Revertir solo S-09: S-10 y S-18 están escritas sobre ella | Con S-23 hecha, `_is_manifest`, `newly_added_dependencies`, `_manifest_text`, `_staged_manifest_text` y `_staged_manifest_sides` tienen el mismo texto que en `23dfa3cd^`, y ninguna otra función del archivo cambia respecto a `157166cf`, salvo las que se eliminan; tests de S-24 → exit 0 |
| D22 | **Parada A-1** (R1-3): `check_remediation_chain.py --range d8feaa60..HEAD` sale con 2 desde S-10 (`chains: 2`) y da `chains: 6` desde S-19; se siguió sin registrarlo. El humano aceptó el 2026-12-28, con la aprobación de esta enmienda, esas seis cadenas y ninguna más: S-03 con S-05; S-06 con S-13; S-07 con S-15; S-08 con S-17; S-09 con S-10 y S-18; S-11 con S-19. Desde ahora la sesión principal ejecuta esa orden después de cada commit `fix(` y compara su salida con esta lista: una cadena nueva, o un commit nuevo en una de las seis, para la oleada, se anota en `SPRINT_LOG.md` y se lleva al humano. QA aplica la misma comparación: el exit 2 con solo estas seis no es una parada nueva. Ocurrió en la oleada 2: el humano aceptó el 2026-12-28 una séptima cadena, I-03 (`5809c9c5`) con I-04 (`2c5962fa`), I-05 (`d3506279`) e I-10 (`cf3ec485`), y ninguna más. Desde ese día la lista tiene siete cadenas y el exit 2 con solo esas siete no es una parada nueva. El humano aceptó el 2026-12-28 que la séptima crezca con los commits `fix(` de QG3-1 y QG3-2 (`task_scope.md`), las correcciones de R3-1 y R3-2, y con ningún otro. El humano aceptó el 2026-12-29 que la séptima crezca con el commit `fix(` de QG4-1, la corrección de T2-1, y una octava cadena, I-08 (`bde352a5`) con el commit `fix(` de QG4-2, la corrección de R4-1, y ninguna más. El humano aceptó ese mismo día una novena, B-14 (`1f4e0ad9`) con el commit `fix(` de QG6-4 (`KI-066-27`), y ninguna más | Aceptar por adelantado las cadenas de las oleadas 2 y 3: anula la regla A-1. Cambiar la regla para que no cuente las unidades del plan: es una decisión de diseño fuera de este sprint | La orden da `chains: 6` y los commits de esta lista después de S-25, y `chains: 7` con la séptima después de I-08 |
| D23 | **Replanificación de I-05 por el criterio de aborto 4** (T2-1 y R5-1, rondas seguidas), aprobada por el humano el 2026-12-29. Donde no se pueden crear enlaces, el instalador lee el origen completo de la copia antes de crear nada en el destino. Si un origen no se puede leer, no deja copia parcial y repetir la instalación crea la entrada completa. La unidad es QG5-1 (`task_scope.md`); la séptima cadena de D22 crece con su commit `fix(`, y con ningún otro. El humano aceptó el 2026-12-29 que crezca también con el commit `fix(` de QG6-1, la corrección de T3-2. QG5-2 borra de `workflows/start_workflow.md` el exit 3 atribuido a todo destino (R5-2). **Límite aceptado (`KI-066-23`)**: si falla una escritura a mitad de la copia, la copia parcial se queda, como en `d8feaa60` | Quitar solo el mensaje falso: la entrada seguiría incompleta después de repetir la instalación | El test de QG5-1 instala con un origen ilegible, corrige sus permisos, repite y compara la copia con el origen → exit 0 |

---

## Work

Una fila es un commit. Las unidades que cambian el mismo archivo van en serie. Orden obligatorio además de ese:
S-02 antes de S-03 y S-05; I-01 e I-02 antes de I-03; I-03 antes de I-08; I-06 antes de B-08; H2, B-09 y B-11
en ese orden; B-08 antes de B-11; S-08 antes de S-11; S-10 antes de S-15; S-13 y S-15 antes de S-16; S-15 antes de S-17; S-17 antes de S-18; S-18 antes de S-20; S-11 antes de S-19; I-04 antes de I-10; B-01 antes de B-05; B-14 antes de B-16, B-18 y B-19; S-12 antes de S-21, S-21 antes de S-22, S-22 antes de S-23, S-23 antes de S-24; B-12 después de todas las demás salvo B-10,
que es la última.

### Oleada 1 — hooks

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| S-01 | `tests/test_on_commit.py` | modify: el test del límite de tiempo usa un límite de 5 s y un `git` falso que tarda 1 s en escribir `git.pid`; conserva sus tres comprobaciones (`KI-063-9`) | low | `implementer_agent` |
| S-02 | `hooks/git_data.py` | create: el entorno aislado de D2, con `tests/test_git_data.py`, que lleva los casos del prototipo, un blob ausente de un clon parcial, `git commit -a` y un commit parcial; censo de `tests/test_hook_writes.py` si sus escrituras entran en él (`KI-062-39`) | high | `implementer_agent` |
| S-03 | `hooks/on_commit.py` | modify: cada consulta a git usa S-02; pasa ese entorno a la comprobación de cadenas; importa los módulos del framework antes que un `hooks/` del host, con un test con `PYTHONPATH`; censo de `tests/test_hook_writes.py`; paired `tests/test_on_commit.py` (`KI-062-39`) | high | `implementer_agent` |
| S-04 | `scripts/check_remediation_chain.py` | modify: omite los submódulos y funciona desde un subdirectorio; paired `tests/test_check_remediation_chain.py` (`KI-063-15`) | medium | `implementer_agent` |
| S-05 | `scripts/submodule_purity.py` | modify: D3; importa los módulos del framework antes que un `hooks/` del host, con un test con `PYTHONPATH`; paired `tests/test_submodule_purity.py` (fila 2, `KI-066-2`) | high | `implementer_agent` |
| S-06 | `hooks/on_push.py` | modify: D4; paired `tests/test_on_push.py` (`KI-063-5`) | high | `implementer_agent` |
| S-07 | `hooks/on_commit.py` | modify: los nombres de archivo prohibidos se comparan sin mayúsculas; paired `tests/test_on_commit.py` (`KI-063-4`) | medium | `implementer_agent` |
| S-08 | `hooks/on_commit.py` | modify: D5; paired `tests/test_on_commit.py` (`KI-063-3`) | high | `implementer_agent` |
| S-09 | `hooks/on_commit.py` | modify: **revertida por S-23**; tablas de `pyproject.toml`, D6; paired `tests/test_on_commit.py` (`KI-062-33`) | medium | `implementer_agent` |
| S-10 | `hooks/on_commit.py` | modify: **revertida por S-22**; archivos de requirements, D6; paired `tests/test_on_commit.py` (`KI-062-32`) | medium | `implementer_agent` |
| S-11 | `scripts/upstream_outbox.py` | modify: D12; paired `tests/test_upstream_outbox.py` | medium | `implementer_agent` |
| S-13 | `hooks/on_push.py` | modify: D15 (líneas, ids de 64 dígitos, clon parcial y la frase del límite en el docstring, sin `covers every tool path`); paired `tests/test_on_push.py` (`KI-066-7`) | high | `implementer_agent` |
| S-15 | `hooks/on_commit.py` | modify: D15 (nombres prohibidos sin sufijo o con puntos o espacios al final, borrado permitido y la frase del límite en el docstring, sin `every commit path` ni `covers them`); paired `tests/test_on_commit.py` (`KI-066-10`) | medium | `implementer_agent` |
| S-16 | `hooks/on_commit_msg.py` | modify: solo el docstring: la frase del límite de D15, sin afirmar que cubre todas las vías ni que cierra el hueco de cobertura. Añade a `tests/test_code_craft_gates.py` un test que lee el docstring de cada uno de los tres hooks, une sus espacios y saltos de línea, y exige la frase completa de D15 y la ausencia de `covers every tool path` (`on_push.py`), `every commit path` y `covers them` (`on_commit.py`), y `every path` y `coverage` (`on_commit_msg.py`). Hecho cuando ese archivo de tests pasa | low | `implementer_agent` |
| S-17 | `hooks/on_commit.py` | modify: D16; el docstring de la función que aplica la regla da sus cuatro condiciones y dice que en un `.json` pasa todo valor que las cumpla; el mensaje de rechazo de `_scan_file_for_secrets` para un `.json` es el de D16, y en los demás archivos solo se le añade que el motivo empieza por una letra o una cifra; D17 en `ALLOW_MARKER` y `announce_waivers`; cambia la expectativa `rotated by CI` de `test_the_waiver_announcement_names_the_finding_it_suppressed` por el número de línea; paired `tests/test_on_commit.py` (`KI-066-12`, `KI-066-16`) | medium | `implementer_agent` |
| S-18 | `hooks/on_commit.py` | modify: **revertida por S-21**; D18; el docstring de `_is_manifest` dice qué archivos lee y su límite, el de `_is_requirements_file` da las tres condiciones, y los `Raises` de `newly_added_dependencies` y `_staged_manifest_text`, el `Returns` de esta y el comentario de `TEXT_MANIFEST_SUFFIXES` nombran la excepción del `.in`; las siete listas de D18 (sufijos, palabras del nombre, carpetas, plantillas, `MANIFESTS`, `VENDORED` y `TEXT_MANIFEST_SUFFIXES`) son constantes del módulo, y el código las lee en cada llamada; en `test_another_manifest_does_not_read_a_bare_name` sale el caso `REQUIREMENTS/base.txt`, que pasa a leerse; paired `tests/test_on_commit.py` (`KI-066-15`) | medium | `implementer_agent` |
| S-19 | `scripts/upstream_outbox.py` | modify: D19; el docstring del módulo deja de nombrar `recurs` entre lo que no se revisa; paired `tests/test_upstream_outbox.py` (`KI-066-17`) | low | `implementer_agent` |
| S-20 | `hooks/on_commit.py` | modify: D20; paired `tests/test_on_commit.py` (`KI-066-18`) | low | `implementer_agent` |
| S-12 | `hooks/state_mirror.py` | modify: importa el framework antes que un `hooks/` del host, con un test con `PYTHONPATH`; paired `tests/test_state_mirror.py` (`KI-063-12`, RV-66-21) | low | `implementer_agent` |
| S-21 | `hooks/on_commit.py` | modify: revierte `6ea50607` (S-18) y sus tests en `tests/test_on_commit.py` (D21). Hecho cuando `tests/test_on_commit.py` pasa | medium | `implementer_agent` |
| S-22 | `hooks/on_commit.py` | modify: revierte `e0e8be14` (S-10) y sus tests en `tests/test_on_commit.py`; conserva los tests de las unidades posteriores (D21). Hecho cuando `tests/test_on_commit.py` pasa | medium | `implementer_agent` |
| S-23 | `hooks/on_commit.py` | modify: revierte `23dfa3cd` (S-09) y sus tests en `tests/test_on_commit.py`; conserva los tests de las unidades posteriores (D21). Hecho cuando se cumple la primera parte del `Check` de D21 y pasan `tests/test_on_commit.py`, `tests/test_code_craft_gates.py` y `tests/test_upstream_outbox.py` | medium | `implementer_agent` |
| S-24 | `tests/test_on_commit.py` | modify: añade los casos de R1-1 y R1-2 de `Tests`; ningún cambio en el hook. Hecho cuando pasan, y fallan con el `hooks/on_commit.py` de `157166cf` | low | `implementer_agent` |
| S-25 | `hooks/git_data.py` | modify: solo el docstring del módulo: donde dice que `core.fsmonitor` se exceptúa, pasa a decir que las consultas fijan `core.fsmonitor` en `false`, y que un valor de `GIT_CONFIG_PARAMETERS`, la variable que escribe `git -c`, sustituye a ese `false` y su programa se ejecuta (R1-4). Hecho cuando lo dice, `tests/test_git_data.py` pasa y el resto del archivo no cambia | low | `implementer_agent` |

### Oleada 2 — instalador

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| I-01 | `docs/sprints/066-core-pipeline/INSTALLER_WRITE_ENUMERATION.md` | create: cada escritura, borrado y enlace de `scripts/install.py`, con su función y la unidad que la cubre (D8). Hecho cuando tienen su fila cada llamada que el censo de `tests/test_hook_writes.py` reconoce en ese archivo, cada escritura o borrado que hace por `hooks/safe_write.py` y cada programa que inicia y que escribe | medium | `doc_orchestrator` |
| I-02 | `hooks/safe_write.py` | modify: crear un directorio y un enlace sin seguir enlaces, y un permiso opcional para un archivo nuevo. Hecho cuando cada operación tiene un test con un enlace en el último componente y otro en un directorio intermedio; paired `tests/test_safe_write.py` | high | `implementer_agent` |
| I-03 | `scripts/install.py` | modify: lecturas y escrituras de JSON, y el registro de rechazos de D7; censo de `tests/test_hook_writes.py`; crea su test, `tests/test_install_links.py` (`KI-063-8`) | high | `implementer_agent` |
| I-04 | `scripts/install.py` | modify: los tres hooks de git. Hecho cuando son ejecutables y un commit con un secreto se rechaza a través de ellos; censo de `tests/test_hook_writes.py`; paired `tests/test_install_links.py` (`KI-063-6`) | high | `implementer_agent` |
| I-05 | `scripts/install.py` | modify: enlaces del bridge y borrado de skills retiradas; censo de `tests/test_hook_writes.py`; paired `tests/test_install_links.py` (`KI-063-6`, `KI-063-7`) | high | `implementer_agent` |
| I-06 | `scripts/install.py` | modify: fecha de registro de D9; censo de `tests/test_hook_writes.py`; paired `tests/test_install.py` (`KI-063-13`) | medium | `implementer_agent` |
| I-07 | `scripts/install.py` | modify: importa el `hooks/safe_write.py` del framework antes que el del host; paired `tests/test_install.py` (`KI-063-12`) | low | `implementer_agent` |
| I-10 | `scripts/install.py` | modify: solo textos sobre los tres hooks (docstrings, comentario que se escribe en el hook y mensajes impresos): sin `every commit`, `every other path`, `any tool`, `every tool` ni `must cover`; el aviso de `pre-push` imprime la ruta de `script_path`. Hecho cuando pasa un test que une los espacios, los saltos de línea y las marcas `#` de comentario de los docstrings de `install_git_commit_msg`, `install_git_pre_commit`, `install_git_pre_push` e `install_host_git_hooks`, del texto de los tres hooks que escriben y de lo que imprimen, y no halla ninguna de esas expresiones, y otro test que llama a `install_git_pre_push` con `script_path="hooks/on_push.py"` sobre un `pre-push` ajeno y exige `python3 hooks/on_push.py "$@"` en lo que imprime; paired `tests/test_install_links.py` (RV-66-59, RV-66-62) | low | `implementer_agent` |
| I-08 | `scripts/session_start.py` | modify: los dos mensajes de `HOST_FILE_REFUSED` dicen que la instalación puede estar incompleta; paired `tests/test_session_protocol.py` (requisito 8 del borrador del instalador) | low | `implementer_agent` |

### Oleada 3 — gates y boot

| # | File | Operation | Risk | Assignee (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| B-01 | `scripts/session_start.py` | modify: importa el framework antes que el host, con la ruta añadida antes del primer import que carga `hooks` (hoy el de `cursor_adapter`); paired `tests/test_session_protocol.py` (`KI-063-12`) | low | `implementer_agent` |
| B-02 | `scripts/session_start.py` | modify: un `.cursor` sin permiso da un aviso en el triage del bridge y no un traceback; paired `tests/test_session_protocol.py` (`KI-063-10`) | low | `implementer_agent` |
| B-03 | `scripts/bridge_state.py` | modify: D11; el fixture del bridge completo gana su `settings.json` y no se quita ninguna comprobación; paired `tests/test_bridge_state.py` (`KI-063-11`) | medium | `implementer_agent` |
| B-04 | `scripts/loop_guard.py` | modify: orden de importación, como I-07; paired `tests/test_loop_guard.py` (`KI-063-12`) | low | `implementer_agent` |
| B-05 | `scripts/cursor_adapter.py` | modify: orden de importación, como I-07; paired `tests/test_cursor_adapter.py` (`KI-063-12`) | low | `implementer_agent` |
| B-06 | `scripts/session_probe.py` | modify: los dos avisos proponen `scripts/graph_update.py`; paired `tests/test_session_probe.py` (`KI-063-14`) | low | `implementer_agent` |
| B-07 | `workflows/start_workflow.md` | modify: la fila `read_graph` nombra `scripts/graph_update.py`; la sesión principal regenera `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` con `scripts/map_workflows.py`. Hecho cuando `map_workflows.py --check` sale con 0 y la fila no contiene `graphify update` (`KI-063-14`) | low | `doc_orchestrator` |
| B-08 | `scripts/check_graph_usage.py` | modify: usa la fecha de I-06; paired `tests/test_check_graph_usage.py` (`KI-063-13`) | medium | `implementer_agent` |
| B-09 | `docs/sprints/066-core-pipeline/HOOK_PAYLOAD_RECORD.md` | create: los datos que guarda H2, sin contenido de prompts. Hecho cuando tiene los campos de la sesión principal y los de un subagente, y los tres booleanos del subagente | low | `doc_orchestrator` |
| B-10 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify: al cierre, estado de las 15 filas del apéndice 066 y una fila en el 065 por cada uno de `KI-062-32`, `KI-062-33`, `KI-066-3` a `KI-066-6`, `KI-066-13`, `KI-066-15`, `KI-066-20`, `KI-066-21`, `KI-066-22`, `KI-066-24` y `KI-066-29`; la fila de los dos primeros y de `KI-066-15` nombra R1-1, R1-2 y los commits revertidos; y por cada defecto de la sección `Sprint 066 intake` del registro de hosts con destino en el 065 (los que llevan `merge-into` comparten fila). Hecho cuando cada fila del 066 nombra su commit o su destino y el 065 tiene todas esas filas | low | `doc_orchestrator` |
| B-11 | `scripts/graph_first_guard.py` | modify: D10, después de B-09; paired `tests/test_graph_first_guard.py` (`KI-063-16`) | medium | `implementer_agent` |
| B-13 | `scripts/check_task_scope.py` | modify: D14; paired `tests/test_check_task_scope.py` (`S117-task-scope-one-digit-ids`) | medium | `implementer_agent` |
| B-14 | `scripts/check_gate_log.py` | modify: D14; paired `tests/test_check_gate_log.py` (`S117-gate-round-sequence-per-unit`, `S116-M6` y la parte 1 de `S117-gate-findings-id-tail-and-threshold`) | high | `implementer_agent` |
| B-15 | `scripts/check_fix_reproduces.py` | modify: D14; paired `tests/test_check_fix_reproduces.py` (`S116-N2`) | medium | `implementer_agent` |
| B-17 | `scripts/check_sprint_refs.py` | modify: ids de unidad de D14 y fin de la parte de `agent_assignment.md` y de `task_scope.md` que se compara; paired `tests/test_check_sprint_refs.py` (RV-66-32, RV-66-42, RV-66-49) | medium | `implementer_agent` |
| B-16 | `rules/qa_and_testing.md` | modify: la columna `Unit` de D14 en la sección 4 (tabla de gates, `Remediation notes` y `Gate findings`), y que el número de un id de hallazgo es único entre las unidades de una misma ronda; y en la tabla de la marca de excepción, las filas `Marker` (en un JSON, dentro de una cadena de la misma línea), `Reason` (empieza por una letra o una cifra) y `Visibility` (la clave, el archivo y la línea, no el motivo); y la fila `Not waivable`, con los nombres que el hook prohíbe (`KI-066-28`, añadida por decisión del humano del 2026-12-29). Hecho cuando la regla dice lo que B-14 y `ALLOW_MARKER` comprueban y `verify_references.py` sale con 0 | low | `doc_orchestrator` |
| B-18 | `workflows/pipeline_workflow.md` | modify: la fila de la Phase 7 nombra la columna `Unit` opcional y dice que las rondas van de 1 a n por gate, o por gate y unidad si está la columna; la sesión principal regenera `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md`. Hecho cuando esa fila nombra la columna `Unit` y la regla de rondas de D14, y `map_workflows.py --check` sale con 0 | low | `doc_orchestrator` |
| B-19 | `docs/standards/templates/SPRINT_LOG_TEMPLATE.md` | modify: explica la columna `Unit` opcional junto a las tres tablas, sin cambiar sus cabeceras. Hecho cuando el texto junto a cada una de las tres tablas nombra la columna `Unit` y su regla de D14, `tests/test_check_gate_log.py` pasa y un registro creado de la plantilla sale con 0 en `check_gate_log.py` | low | `doc_orchestrator` |
| B-12 | `docs/sprints/066-core-pipeline/SANDBOX_ENUMERATION.md` | create: D13, antes de B-10. `implementer_agent` mide con un script en repositorios desechables, sin commit, y `doc_orchestrator` escribe el registro con su salida. Hecho cuando cada llamada a `git` y cada escritura de los módulos que alcanza un hook tiene su fila y su resultado | medium | `doc_orchestrator` |
| B-21 | `workflows/close_workflow.md` | modify: la fila `graph_usage_check` nombra la fecha de registro del hook, la línea `judged from:` y el exit 2 por una fecha inservible o futura (B-08, `KI-066-25`); la sesión principal ejecuta `scripts/map_workflows.py`. Añadida por decisión del humano del 2026-12-29. Hecho cuando la fila nombra las tres cosas y `map_workflows.py --check` sale con 0 | low | `doc_orchestrator` |
| B-22 | `scripts/sync_agents_pin.py` | modify: `verify_tag` fija en la llamada a `git` el programa que comprueba la firma, para que la configuración del repositorio no lo cambie (`KI-066-30`, `S0` hallado por B-12; entra por D13); paired `tests/test_sync_agents_pin.py`: una etiqueta con firma falsa se rechaza con un `gpg.ssh.program` plantado | high | `implementer_agent` |

### Pasos humanos

| # | Paso | Por qué no lo hace el agente | Cuándo |
| :--- | :--- | :--- | :--- |
| H1 | Crear la etiqueta `host-finding` en GitHub (`KI-066-1`). Hecho cuando la página de etiquetas la lista | El broker no tiene esa operación y la red del sandbox no llega a la API de GitHub | En cualquier momento |
| H2 | Ejecutar una sesión `claude -p` en un proyecto desechable, que `implementer_agent` prepara fuera del repositorio y sin commit, cuyo hook guarda los nombres de los campos que recibe y tres booleanos: si existe el transcript derivado de `agent_id`, si contiene una consulta del grafo y si `transcript_path` es el de la sesión principal | Una sesión del agente no puede iniciar otra fuera del sandbox | Antes de B-09 |
| H3 | Tras el despliegue, reinstalar la copia del hook del grafo y el bridge del núcleo, y reiniciar Claude Code | `.claude/settings.json` y esa copia no se pueden escribir desde el sandbox | Tras el despliegue |

---

## Dependencies

| Package | Version | Why the standard library and the existing dependencies do not suffice |
| :--- | :--- | :--- |
| None | — | Ninguna unidad añade una dependencia |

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
| Work units | 52 | Filas de las tablas Work: S 24, I 9, B 19 |
| Subagents dispatched | hasta 52 de ejecución, más las Phases 2 a 4 y dos gates por oleada | `agent_assignment.md` puede agrupar unidades de texto del mismo asignado |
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
| `submodule_purity.py` no carga un módulo del host (S-05) | **No** — protección: S-05 añade el import | medido por la auditoría (RV-66-31): en la base el script no carga ningún módulo `hooks` |
| El push que reescribe `main` se rechaza con `replace` y con `grafts` (S-06) | **Yes** | `hooks/on_push.py` → exit 0 en los dos; control, exit 1. Con D4, `merge-base` da 1 en los dos y 0 en un avance normal |
| Una reescritura de `main` con un espacio en el origen se rechaza, y una línea que no se entiende también (S-13) | **Yes** | medido el 2026-12-28 con el hook de S-06: `git push -f origin 'HEAD^{/c c}:refs/heads/main'` → exit 0 y `main` remota reescrita |
| Un avance normal con un espacio en el origen pasa (S-13) | **No** — protección: la base ignora la línea | unverified en esta sesión: leído en `main()` |
| El programa `uploadpack` de un clon parcial no se ejecuta (S-13) | **Yes** | medido el 2026-12-28: `hooks/on_push.py` → exit 1 y el programa se ejecuta; con `GIT_NO_LAZY_FETCH=1`, exit 1 y no se ejecuta |
| `.pem`, `.key`, `server.pem.`, y `server.pem`, `secrets.json` y `.env` con un espacio final se rechazan (S-15) | **Yes** | medido el 2026-12-28 con S-07 aplicada: función `is_forbidden_secret_file` → False en los seis; control `server.pem`, True |
| `server.pem` con un tabulador final y `secrets.json` con U+00A0 final se rechazan (S-15) | **Yes** | medido por la auditoría (RV-66-58): False en los dos |
| Un commit que borra un `x.pem` con seguimiento se permite (S-15) | **Yes** | medido el 2026-12-28 en un repositorio desechable: `git rm` y `git commit` → exit 1, `Forbidden file staged: x.pem` |
| Los tres hooks llevan la frase completa del límite y no afirman cobertura total (S-16) | **Yes** | leído el 2026-12-28: ninguno lleva la frase y los tres llevan las expresiones que se retiran |
| Los textos del instalador sobre los hooks no afirman cobertura total y el aviso de `pre-push` usa `script_path` (I-10) | **Yes** | leído en `scripts/install.py`: las expresiones están, y el aviso lleva `.agents/hooks/on_push.py` fijo |
| La modificación, el cambio de tipo y el renombrado hacia un nombre prohibido, y un gitlink `vendor.key`, se siguen rechazando (S-15) | **No** — protección: la excepción es solo el estado `D` | medido por la auditoría (RV-66-64): se rechazan hoy |
| Crear y borrar una rama en un repositorio SHA-256 se permite (S-13) | **Yes** | medido por la auditoría (RV-66-55): `hooks/on_push.py` → exit 1 en los dos |
| `server.PEM`, `x.KEY`, `Secrets.json`, `CREDENTIALS.JSON` y `prod.ENV` se rechazan (S-07) | **Yes** | Función `is_forbidden_secret_file` → False en los cinco; control `server.pem`, True |
| Las formas comunes de un secreto se detectan (S-08) | **Yes** | Función `find_hardcoded_secret` → no detecta ninguna de las diez formas probadas; control `API_KEY = "..."`, detectada. Prototipo de D5: nueve de las diez; falta `cfg["api_key"]` |
| El rechazo de `"password": "Contraseña"` en `en.json` y en `en.json.example` da el texto de D16, y su miembro `"//"`, con un motivo y puesto donde dice, deja un JSON válido que pasa, con el valor en el último miembro, en uno que no es el último, en un objeto anidado y en un archivo de una línea (S-17); un segundo valor del mismo objeto, con `"//2"`, deja un JSON sin claves repetidas que pasa; en un `.py` el mensaje sigue pidiendo añadir la marca a la línea y dice que el motivo empieza por una letra o una cifra | **Yes** | leído el 2026-12-28 en `_scan_file_for_secrets` (`hooks/on_commit.py`): un solo mensaje para todos los archivos, que pide añadir `# secret-scan: allow <reason>` a la línea |
| Una frase en un `.json` no se marca (S-17): `Enter your password`, `Confirm password`, `Introduce tu contraseña`, `Mot de passe oublié ?`, y la primera también en `en.json.example` | **Yes** | medido el 2026-12-28 con S-08 aplicada (función `find_hardcoded_secret`, clave `password`, ruta `en.json`) → `password` en todas; la primera, también con `en.json.example` |
| En un `.json` se sigue marcando (S-17) un valor que incumple la condición de D16 bajo la que figura. (1) un token sin cifras con un espacio al final, y dos espacios seguidos; (2) dos palabras unidas por U+00A0 o U+3000, y una frase que contiene U+00A0; (3) `my passw0rd`, un token con cifras partido en tres, `Use at least 12 characters` y una cadena de conexión con `=` y sin cifras; (4) `Bearer`, `bearer:`, `Basic` y `Token` con un token sin cifras. También `Contraseña`, y una frase en un `.ts` o sin ruta | **No** — protección | medido el 2026-12-28 con S-08 aplicada (función `find_hardcoded_secret`, clave `password`, ruta `en.json`): se marcan todos; la frase, también en `a.ts` y sin ruta |
| El hook no imprime ningún texto de la línea salvo el nombre de la clave (S-17): con la marca, un motivo y un token inventado detrás en la misma línea, la salida nombra la clave, el archivo y la línea, y no contiene el motivo ni el token, en `.json`, `.jsonc`, `.yaml` de una línea, `.js` tras `/* */`, `.html` tras `<!-- -->`, `.csv`, `.tsv` y `.txt` | **Yes** | medido el 2026-12-28 en el hook de S-10: el token se imprime en `.json`, `.jsonc`, `.yaml`, `.js` y `.html` (este, por RV-66-90); `.csv`, `.tsv` y `.txt` solo se midieron en un prototipo (RV-66-83) |
| Una marca sin motivo no exime (S-17): `allow` seguido de una comilla en `.json` y `.jsonc`, de `*/` en `.js`, de `-->` en `.html`, de un tabulador y un valor en `.tsv`, de `<reason>` en `.py`; y `allowed by CI` tampoco | **Yes** — en todos menos `allowed by CI` | medido el 2026-12-28 en el hook de S-10: en `.json`; por la auditoría (RV-66-90), en `.jsonc`, `.js` y `.html`; y (RV-66-95) `<reason>` y `.tsv`; `allowed by CI` ya se rechaza (RV-66-85) |
| Una marca con motivo sigue eximiendo (S-17): `rotated by CI` en `.yaml`, un motivo con tildes, apóstrofo y paréntesis en `.py`, y uno que empieza por una cifra; el anuncio nombra la clave y la línea correcta, también si no es la primera | **No** — protección, salvo el número de línea | medido el 2026-12-28 con un prototipo de D17; hoy el anuncio no lleva la línea (leído) |
| Una ruta absoluta, un correo o un secreto en `recurs` hace fallar `check` y `export`, sin imprimir el valor; un `recurs` nulo o con un id pasa (S-19) | **Yes** — en los tres primeros | medido el 2026-12-28 en `0d643340`: `export_refusal` → vacío en los tres, y `render_issue_body` los publica |
| Un gitlink `vendor.key` añadido, y uno movido a otro commit, rechazan el commit (S-20) con `ignore = all` en el `.gitmodules` preparado | **Yes** | medido el 2026-12-28 en `899acc93`: el hook sale con 0 en los dos; con la opción de D20, con 2 |
| Los mismos dos cambios rechazan el commit sin nada que los oculte y con `diff.ignoreSubmodules=all` en la configuración del repositorio; retirar un gitlink `vendor.key`, y añadir, mover o retirar uno de nombre permitido, no lo rechazan, con `ignore = all` o sin él (S-20) | **No** — protección | medido el 2026-12-28 en `899acc93`: exit 2 en los primeros y exit 0 en los demás; igual con la opción de D20 |
| Con `leftpad>=1` añadido a `requirements.txt` sin línea `Dependency:`, el hook rechaza el commit aunque el mismo commit cambie `leftpad<2` por `leftpad<3` en `constraints.txt`, retire esa línea, retire la palabra `leftpad` de `docs/constraints.txt` o retire `leftpad = @X@` de `app.in` (S-24, R1-1) | **No** — protección: la base ya los rechaza | medido el 2026-12-28 con `hooks/on_commit_msg.py`: exit 1 en `d8feaa60` y exit 0 en `db243f20`; el primer caso, por la sesión principal, y los cuatro por QA Gate 1 |
| Con `leftpad<2` en `[tool.uv] constraint-dependencies` y sin cambiar, añadir `"leftpad>=1"` en su propia línea a `[project] dependencies` sin línea `Dependency:` rechaza el commit (S-24, R1-2) | **No** — protección: la base ya lo rechaza | medido el 2026-12-28 con `hooks/on_commit_msg.py` por la sesión principal y por QA Gate 1: exit 1 en `d8feaa60` y exit 0 en `db243f20` |
| El instalador no escribe a través de un enlace (I-03 a I-05) | **Yes** | `install.py --target claude` → exit 0 en los siete casos; entradas creadas fuera: `.mcp.json` 1, `.claude/settings.json` 1, `.claude` 62, `.claude/skills` 30, `.claude/agents` 14, `.claude/commands/agents` 13, hook `pre-push` 1; control sin enlace, 0 |
| Con un destino rechazado se instalan los demás hooks de git y se quita la exclusión de `with_env.py` (I-03 a I-05) | **No** — protección de la base que D7 conserva | unverified: la base no rechaza ningún destino, así que el caso no existe en ella |
| Un módulo del host no sustituye al del framework (I-07, B-01, B-04, B-05) | **Yes** | Los cuatro scripts con `PYTHONPATH` en la raíz del host → cargan el módulo del host; sin `PYTHONPATH`, el del framework |
| Un `.cursor` sin permiso no rompe el boot (B-02) | **Yes** | Funciones `bridge_stale` y `_cursor_link_note` → `PermissionError` |
| El hook del ancla no carga un módulo del host (S-12) | **Yes** | medido por la auditoría (RV-66-21): con `PYTHONPATH` en la raíz de un host que tiene `hooks/`, `state_mirror.py` carga el `safe_write.py` del host |
| El texto de un issue con una forma de D5 se rechaza (S-11) | **Yes** | unverified en esta sesión: el script importa solo dos patrones, `SECRET_ASSIGNMENT` y `UNQUOTED_ASSIGNMENT` (leído) |
| Los hooks de git instalados se pueden ejecutar (I-04) | **No** — protección de la base que el cambio a `safe_write` puede romper | unverified en la base; medido por la auditoría: un `pre-commit` con modo 0644 se ignora y el commit pasa |
| El boot detecta ajustes del núcleo incompletos (B-03) | **Yes** | Función `bridge_stale` con `.claude/settings.json` igual a `{}` → False |
| Las búsquedas anteriores al registro del hook no paran el cierre (B-08) | **Yes** | unverified en esta sesión: el cierre del 063 dio exit 2 con 17 transcripts (`KI-063-13`) |
| La guarda del grafo juzga al subagente por su propio transcript (B-11) | **Yes** | unverified en esta sesión: Gate 2 del 063 midió exit 0 con el transcript principal y exit 2 con el del subagente (`KI-063-16`) |
| Un id de unidad con uno o tres dígitos se lee del plan (B-13) | **Yes** | Función `plan_findings` → `A-1` y `A-100`, en los dos archivos, salen como ausentes; con `A-2` solo en el plan y `A-01` en los dos, ningún aviso |
| Las rondas y las notas se cuentan por unidad (B-14) | **Yes** | Funciones `round_findings` y `remediation_findings` → dos unidades con ronda 1 dan un aviso; una unidad sin su ronda 2 no da ninguno si otra la tiene; una sola nota vale para dos unidades |
| Una unidad `A-1` que falta en `agent_assignment.md` se detecta (B-17) | **Yes** | medido por la auditoría (RV-66-32): `unit_findings` con `A-1` y `A-01` en el plan y solo `A-01` en los otros dos archivos → ningún aviso |
| Un grupo `K-1` de `## Dispatch groups` no se lee como unidad (B-17) | **No** — protección: la base no lee ids de un dígito | medido por la auditoría (RV-66-42): con los patrones nuevos y sin acotar esa parte, 6 avisos falsos en el Sprint 062 y 4 en el 063; acotada, ninguno |
| Una fila `F-1` de una sección posterior a `## Work` de `task_scope.md` no se lee como unidad, tampoco sin `## Jurisdiction` (B-17) | **No** — protección: la base no lee ids de un dígito | medido el 2026-12-28 con las dos partes acotadas y los patrones nuevos en los 44 sprints con plan: ningún aviso nuevo en `check_sprint_refs.py` ni en `check_task_scope.py`; desaparecen 4 avisos falsos del Sprint 059 (`C-01b`, `C-01c`, `E-01b`, `E-01c`) |
| Son avisos una celda `Unit` vacía y un id repetido en `Gate findings`, y la fila de hallazgos de una unidad no cubre la fila de gate de otra (B-14) | **Yes** | un test por caso; la base no juzga la columna `Unit` |
| Una fila de gate comentada se detecta con la columna `Unit`, y la columna antes de `Verdict` es un aviso (B-14) | **No** — protección: la base no conoce la columna | medido por la auditoría (RV-66-34): con `Unit` después de `Verdict` la fila comentada se detecta; antes, no |
| Un id de hallazgo se lee entero (B-14) | **Yes** | Función `finding_row_findings` → `QA-B1-A15-1`, listado en su tabla, sale como `A15-1` sin fila |
| Un registro sin columna `Unit` se juzga como hoy (B-14) | **No** — protección de los registros existentes | Los tests actuales de `tests/test_check_gate_log.py`; unverified en esta sesión |
| Una ejecución del padre sin ningún test no cuenta como reproducción (B-15) | **Yes** | Función `judge` en un repositorio desechable → `OK` con un test que solo comprueba `True`; control en el que el padre sí lo ejecuta, `PASSES_ON_PARENT` |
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
| `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | exit 2 con las seis cadenas de D22, o con las que el humano acepte después | exit 2, `chains: 6`, el 2026-12-28 en `157166cf` | El rango que termina en `23dfa3cd` da exit 0 (QA Gate 1) |

---

## Documentary impact (T5)

| Artefacto | Qué cambia |
| :--- | :--- |
| `docs/sprints/066-core-pipeline/INSTALLER_WRITE_ENUMERATION.md` | Nuevo (I-01) |
| `docs/sprints/066-core-pipeline/HOOK_PAYLOAD_RECORD.md` | Nuevo (B-09) |
| `docs/sprints/066-core-pipeline/SANDBOX_ENUMERATION.md` | Nuevo (B-12) |
| `workflows/start_workflow.md` | Fila `read_graph` (B-07) |
| `rules/qa_and_testing.md` | Columna `Unit`, ids de hallazgo y la marca de excepción de D16 y D17 (B-16) |
| `workflows/pipeline_workflow.md` | Fila de la Phase 7 (B-18) |
| `docs/standards/templates/SPRINT_LOG_TEMPLATE.md` | Columna `Unit` opcional (B-19) |
| `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | Sección `Sprint 066 intake`, ya escrita. El commit de cada unidad queda en `CHANGELOG.md`, con `host:<id>` |
| `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | Regenerado con B-07 y B-18 |
| `docs/roadmaps/core/pipeline/021-030-program-queue.md` | Estado de las filas del apéndice 066 y filas nuevas en el 065 (B-10) |
| `README.md` | Recuento de scripts, si `check_readme_counts.py` lo pide |
| `CHANGELOG.md` | Entrada `[Unreleased]` en el cierre |

---

## Out of scope

| Exclusion | Why, and where it goes instead |
| :--- | :--- |
| `F-055-N1`: puntos de ejecución fuera del sandbox que el agente puede escribir | Sigue abierto en `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`. D2 y D3 quitan una vía y no lo cierran |
| Escrituras que I-01 encuentre en otros scripts que el instalador llama | Se anotan como `KI` con destino en el apéndice 064 |
| Codex y Cursor | Apéndice 064, el sprint siguiente |
| Los demás hallazgos del segundo host con destino en el 065, y la parte 2 de `S117-gate-findings-id-tail-and-threshold` (reglas que empiezan en un número de sprint del núcleo) | No son gates que aprueban en silencio, o piden una decisión de diseño que afecta a varios controles. Apéndice 065; B-10 añade las filas |
| Que un módulo en `PYTHONPATH` u otra variable del entorno anule un hook: `KI-066-9` (hooks de Claude Code) y la parte 1 de `KI-066-8` (hooks de git) | Queda en el límite de D15, aceptado por el humano el 2026-12-28. Sin fila en el 065 |
| Que en un `.json` pase un secreto con forma de frase: `KI-066-14` | Límite de D16, aceptado por el humano el 2026-12-28. Sin fila en el 065 |
| Que pase sin revisar una dependencia declarada en un archivo que el control no lee: `KI-066-15` y `KI-066-19` | Límite de D21, aceptado por el humano el 2026-12-28. `KI-066-15` va al apéndice 065 y B-10 añade la fila; `KI-066-19`, sin fila |
| `KI-066-20`: el control de dependencias acepta una línea `Dependency:` con cualquier nombre, así que una línea sobre otro paquete deja pasar todos los del commit | `S1` aceptado como límite de este sprint por el humano el 2026-12-28; ya era así en `d8feaa60`. Se rediseña con los otros defectos de ese control. Apéndice 065; B-10 añade la fila |
| `KI-062-32` y `KI-062-33`: el control de dependencias no ve un nombre solo o con extras en un archivo de requirements, ni un nombre con extras, URL o marcador ni una lista en una línea en `pyproject.toml` | Sus unidades se revierten (D21). Apéndice 065; B-10 añade la fila |
| `KI-066-21`: en un worktree del núcleo, `main()` de `scripts/install.py` toma la rama de host y escribe en el directorio padre del worktree | `S2`, anterior a este sprint; afecta solo a quien instala desde un worktree del núcleo. Decisión del humano del 2026-12-28. Apéndice 065; B-10 añade la fila |
| `KI-066-22`: con una tubería (FIFO) en el nombre de un hook de git, el instalador se bloquea; con un directorio, termina con `IsADirectoryError` | `S3`, anterior a este sprint. Decisión del humano del 2026-12-28. Apéndice 065; B-10 añade la fila |
| `KI-066-23`: donde no se pueden crear enlaces, un fallo de escritura a mitad de la copia de una skill deja una copia parcial, que la siguiente instalación no completa | Anterior a este sprint. Límite aceptado por el humano el 2026-12-29 (D23) |
| `KI-066-24`: `scripts/bridge_state.py` ejecutado a solas termina en un traceback si `.cursor` no tiene permiso de búsqueda, y `hooks/on_init.py` no captura el mismo error | `S3`, anterior a este sprint, leído en el código. Decisión del humano del 2026-12-29. Apéndice 065; B-10 añade la fila |
| `KI-066-29`: los mensajes del arranque que proponen reinstalar no nombran el perfil del host | `S3`, anterior a este sprint, leído en el código. Decisión del humano del 2026-12-29. Apéndice 065; B-10 añade la fila |
| `KI-066-13`: tres patrones antiguos de `hooks/on_commit.py` tardan un tiempo cuadrático con la longitud de la línea; S-17 quita uno, `ALLOW_MARKER`, y quedan `SECRET_ASSIGNMENT` y `UNQUOTED_ASSIGNMENT` | Donde existe `SIGALRM`, si se agota el tiempo del hook el commit se rechaza; en una plataforma sin ella el hook no tiene límite de tiempo (`S3`). Apéndice 065; B-10 añade la fila |
| `KI-066-6`: en un host, `scripts/sync_agents_pin.py` no puede comprobar desde el sandbox si hay una versión nueva, y su aviso no nombra ni la versión ni el comando | No aprueba nada peligroso y el humano puede ejecutarlo en su terminal. Apéndice 065 (decisión humana del 2026-12-27); B-10 añade la fila |
| `KI-066-5`: las llamadas a `git log` y `git show -s` que ningún hook ejecuta | Se ejecutan en la shell del agente o del humano, no en un hook (leído en los hooks de la plantilla; B-12 lo comprueba). Apéndice 065; B-10 añade la fila |
| `KI-066-4`: `env_shielding_auditor.py` tiene sus propios patrones y no detecta las formas de D5 | Lo que se commitea lo protege el hook. Apéndice 065; B-10 añade la fila |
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
   remedian una segunda vez. Se cumplió en la ronda 1 de la oleada 1 (R1-2): lo aplica D21.
4. **Instalador (I-03 a I-05).** Si dos rondas seguidas de Phase 7 abren un `S0`-`S2` en la misma unidad, se
   para y se replanifica con el humano.

---

## Approval — `triple_lock` lock 1

| Field | Value |
| :--- | :--- |
| **Approved by** | the human |
| **Date** | 2026-12-27; amendments 1 to 4 on 2026-12-28; re-plan of I-05 (D23) on 2026-12-29 |
| **Plan commit at approval** | `77a1b549`; amendment 1 at `fe5259e9`; amendment 2 at `be374ae1`; amendment 3 at `93b0296e`; amendment 4 at `1d0f7ca1` |
| **Remaining locks** | Active Sprint · QA + Tester verdicts · Human OK at close |

*Phase 5 is a single attended human authorization. It MUST NOT be wrapped inside an
unattended `/loop` (`workflows/pipeline_workflow.md`, `rules/loop_governance.md`).
Any `/loop` this sprint does run — Phases 6-8 only — is governed by
`scripts/loop_guard.py start`, which fails closed.*
