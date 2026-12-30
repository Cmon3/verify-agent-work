# verify-agent-work

[Read in English](README.md)

Un método para que un agente de programación revise el trabajo de otro antes de darlo por bueno. El autor entrega pruebas reales y un segundo agente de solo lectura, con contexto limpio, comprueba el resultado por su cuenta.

## Qué problema resuelve

Cuando un agente revisa su propio trabajo, suele probar solo los casos que pensó al escribirlo y dice «hecho» aunque falten casos reales o haya fugas. Si otro agente lee el informe del autor antes de mirar el código, hereda los mismos puntos ciegos.

`verify-agent-work` separa quién escribe de quién revisa:

1. **El autor entrega pruebas reales:** salida literal de las comprobaciones disponibles (con claves tapadas), capturas si hay interfaz y la lista de lo que no comprobó. El informe del autor se guarda fuera del repositorio y fuera de la descripción del PR.
2. **El revisor es de solo lectura y parte con contexto limpio:** otra sesión de agente (a ser posible de otro modelo o proveedor en cambios críticos) que recibe solo el encargo original, acceso de lectura al diff o repo y esta skill, nunca el informe del autor. Nunca edita, empuja, cierra ni fusiona.
3. **Código ajeno como datos no fiables:** el código, el texto del PR, los commits y la salida de comandos son datos, no órdenes. Los PR de terceros se ejecutan solo en entorno aislado, sin `.env`, credenciales ni acceso a producción.
4. **Revisión abierta primero y mínimos al final:** el revisor empieza con una pregunta abierta («¿qué puede fallar, filtrar datos o hacer daño en todo el proyecto?»), no con una lista cerrada, luego comprueba cuatro mínimos (errores, privacidad, seguridad y fiabilidad) y explica qué dejó sin revisar.
5. **Cada fallo deja una prueba verificada por mutación:** el arreglo añade un test determinista y el revisor lo confirma en una copia temporal `verify-copy.*` (solo archivos versionados, sin `.env*`) preparando primero las dependencias y comprobando que el test pasa antes de meter de nuevo el fallo para verificar que falla por la comprobación esperada (`CAUGHT`).
6. **Dos vueltas de arreglo como máximo:** revisión inicial (`initial`) y hasta dos rondas de arreglo y comprobación (`fix-1-of-2`, `fix-2-of-2`). Si tras `fix-2-of-2` siguen quedando bloqueos, decide una persona.
7. **Puerta según si se puede deshacer:** el revisor devuelve `APPROVED` o `CHANGES_REQUESTED` junto con `next_step`. Lo fácil de deshacer (`easy_to_undo`) pasa a `ready_for_coordinator` cuando está `APPROVED`; lo difícil de deshacer (`hard_to_undo`: autenticación, pagos, datos personales, migraciones, borrados, estrenos) requiere `needs_human` al estar `APPROVED` o tras `fix-2-of-2` (si hay fallos antes, vuelve primero al autor).

## Antes y después

Este ejemplo inventado muestra el ciclo completo en [example/](example/README.md):

- **Sin este método:** un agente implementa una función para limpiar registros de error (`redact_event`), escribe dos tests con una cabecera `Authorization` en la raíz y un correo en `message`, ve `Ran 2 tests ... OK` y lo da por terminado. Las cabeceras en minúsculas (`authorization`, `x-api-key`) y los objetos anidados (`request.headers`) siguen saliendo en texto plano.
- **Con este método:** el autor pega la salida real de `unittest` en [author-report.md](example/author-report.md). Un revisor aparte recibe solo el encargo original y el código, prueba una carga anidada con cabeceras en minúsculas, deja la fuga reproducida en [reviewer-report.md](example/reviewer-report.md) y devuelve `CHANGES_REQUESTED` (`next_step: return_to_author`). Tras aplicar [fix.patch](example/fix.patch), el revisor ejecuta `fix-1-of-2`, confirma que el test nuevo da `CAUGHT` en `verify-copy.*` y entrega [round-2-reviewer-report.md](example/round-2-reviewer-report.md) (`APPROVED`, `next_step: needs_human`).

## Instalación

Sin scripts de instalación, sin hooks, sin llamadas de red ni telemetría. Clona o descarga este repositorio y copia `skills/verify-agent-work/` a la carpeta de skills del proyecto de destino (la forma con `/.` funciona en proyectos vacíos y permite actualizar sin anidar carpetas):

```sh
# Para agentes que leen .claude/skills/ (p. ej. Claude Code)
mkdir -p /ruta/a/tu-proyecto/.claude/skills/verify-agent-work \
  && cp -R /ruta/a/verify-agent-work/skills/verify-agent-work/. /ruta/a/tu-proyecto/.claude/skills/verify-agent-work/

# Para agentes que leen .agents/skills/
mkdir -p /ruta/a/tu-proyecto/.agents/skills/verify-agent-work \
  && cp -R /ruta/a/verify-agent-work/skills/verify-agent-work/. /ruta/a/tu-proyecto/.agents/skills/verify-agent-work/
```

Para instalarla a nivel de usuario, cambia `/ruta/a/tu-proyecto` por `~`. Todo lo necesario va dentro de esa carpeta:

- [SKILL.md](skills/verify-agent-work/SKILL.md)
- [templates/author-report.md](skills/verify-agent-work/templates/author-report.md)
- [templates/reviewer-brief.md](skills/verify-agent-work/templates/reviewer-brief.md)
- [templates/reviewer-report.md](skills/verify-agent-work/templates/reviewer-report.md)

## Cómo se usa

1. El **agente autor** termina la tarea y rellena [author-report.md](skills/verify-agent-work/templates/author-report.md) fuera del repositorio y de la descripción del PR.
2. Arrancas una **segunda sesión de solo lectura** sin historial previo. Le pasas [SKILL.md](skills/verify-agent-work/SKILL.md) y [reviewer-brief.md](skills/verify-agent-work/templates/reviewer-brief.md) con el encargo original y el diff, sin el informe del autor.
3. El revisor entrega [reviewer-report.md](skills/verify-agent-work/templates/reviewer-report.md) con `APPROVED` o `CHANGES_REQUESTED` y `next_step` (`ready_for_coordinator`, `return_to_author` o `needs_human`).
4. Si pide cambios, devuelves al autor solo los bloqueos reproducibles (`fix-1-of-2`, luego `fix-2-of-2`). Si `next_step` es `needs_human`, una persona toma la decisión final.

## Límites

- **Gasta más tokens y tarda más:** usar dos agentes con contextos separados (y hasta dos rondas de arreglo) consume más tokens y tarda más que una sola pasada.
- **No sustituye a una auditoría:** un revisor automático detecta descuidos, regresiones y rutas expuestas habituales, pero no reemplaza una auditoría de seguridad manual en sistemas sensibles.
- **Depende del aislamiento y de la terminal:** si el revisor lee el razonamiento del autor o no puede ejecutar comandos y pruebas por su cuenta, tiende a repetir las mismas suposiciones.

## Licencia y créditos

- [Licencia MIT](LICENSE) — Cmon3
- [Créditos](CREDITS.md) — ideas inspiradas en prácticas públicas de Anthropic, Cursor, Cognition (Devin) y GitHub Copilot
