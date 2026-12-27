# Herramientas para estudiar Hollow Knight

Investigación iniciada el 2026-12-07. Objetivo: entender composición, animación, cámara, iluminación y comportamiento para construir implementaciones propias en Godot. Las primeras secciones conservan la revisión documental y preparación de herramientas. El análisis posterior de la instalación real está en [analisis-hollow-knight.md](analisis-hollow-knight.md).

## Skills encontradas

Una skill aporta el método; las herramientas o servidores MCP aportan acceso al juego y a sus datos.

| Candidata | Utilidad | Estado de revisión |
|---|---|---|
| [Universal Modder: reverse-engineering](https://github.com/rehan-remade/universal-modder/blob/main/skills/reverse-engineering/SKILL.md) | Flujo específico de juegos: identifica Mono, IL2CPP o código nativo y selecciona decompiladores e inspectores. | SKILL.md leído. Candidata más directamente vinculada al caso. No instalada ni ejecutada. |
| [EncidXVII: reverse-engineering](https://github.com/EncidXVII/claude-reverse-engineering-skill/blob/main/skills/reverse-engineering/SKILL.md) | Identificación inicial, detección de herramientas, scripts y guías por plataforma. Declara compatibilidad con Codex. | SKILL.md leído. Alternativa general; comandos y dependencias requieren comprobarse en Windows. |
| reverse-engineer / binary-analysis-patterns | Metodología y patrones de análisis de binarios. | Archivos ya presentes en `C:/Users/Pruebas/.agents/skills/`. Leídos; no equivalen a tener decompiladores instalados. |

También se consultó el catálogo curado de OpenAI mediante `skill-installer`: en la lista devuelta no aparece una skill dedicada a ingeniería inversa.

## Integraciones para el agente

- [REA](https://github.com/morluto/rea): ofrece MCP y CLI para inspeccionar, entre otros objetivos, ensamblados .NET y binarios nativos, con resultados acompañados de evidencia. Es una candidata para automatizar consultas desde Codex. No se ha instalado ni auditado su código en esta investigación.
- [GhidraMCP](https://github.com/LaurieWired/GhidraMCP): conecta Ghidra con agentes para decompilar y consultar símbolos. Reservarlo para partes nativas si aparecen; el análisis de C# administrado tiene una vía más directa con ILSpy.

## Herramientas del juego

| Herramienta | Qué estudiar | Consideraciones |
|---|---|---|
| [ILSpy / ilspycmd](https://github.com/icsharpcode/ILSpy) | Clases, métodos y parámetros de ensamblados .NET. | Usarlo si la copia contiene ensamblados administrados adecuados. La [guía de Hollow Knight](https://prashantmohta.github.io/ModdingDocs/Tools/decompilers.html) documenta este flujo. |
| [AssetRipper](https://github.com/AssetRipper/AssetRipper) | Datos y relaciones entre recursos Unity; conversión de recursos a formatos del editor. | La calidad del soporte varía por versión. No asumir recuperación exacta del proyecto de autoría ni de todos los shaders. |
| [FsmMaster](https://github.com/ConstructiveCynicism/FsmMaster) | Estados y transiciones PlayMaker en ejecución, útiles para estudiar anticipaciones y ataques. | Su README enumera builds para varias versiones de Hollow Knight y distingue las de Silksong. Elegir tras identificar la instalación. |
| [UnityExplorer](https://github.com/sinai-dev/UnityExplorer) | Objetos y componentes de la escena en ejecución; candidato para inspeccionar capas y cámara. | El original está archivado. También está archivado [UExplorer para HK](https://github.com/jngo102/UExplorer). Comprobar la variante compatible en el [catálogo de HK](https://www.hk-modding.org/mods) antes de instalar. |

Los visores antiguos no deben confundirse con herramientas mantenidas: [FSMViewAvalonia](https://github.com/nesrak1/FSMViewAvalonia) está archivado y remite el desarrollo a FSMExpress. Parte de la documentación de FSM Viewer y Scene Dump en ModdingDocs sigue en TODO.

La [documentación comunitaria de Hollow Knight](https://prashantmohta.github.io/ModdingDocs/) es una referencia específica de C#, hooks, PlayMaker e investigación de escenas. La elección final depende de la versión instalada.

## Orden propuesto

1. Identificar versión, estructura de archivos y runtime de la copia local.
2. Preparar un área de análisis separada del repositorio del juego Canaima. Conservar los archivos originales de Hollow Knight.
3. Estudiar una sola sala: encuadre, separación de planos, transparencias y movimiento relativo. Registrar capturas y medidas.
4. Usar ILSpy para la lógica relevante; completar con un visor PlayMaker cuando el comportamiento esté en estados serializados.
5. Medir una animación y un ataque completos: contactos, duración, anticipación, impacto y recuperación.
6. Documentar por separado lo observado, lo inferido y lo que se propone implementar. Crear código y arte propios para Canaima a partir de esa especificación.

Para la siguiente sesión, la combinación inicial recomendada es una skill de modding, ILSpy y AssetRipper; añadir el inspector de escenas o FSM según la pregunta concreta. REA es la candidata de integración MCP a evaluar. Ghidra queda condicionado a encontrar una necesidad real de análisis nativo.

## Comprobación local limitada

En la revisión inicial se encontraron `dotnet.exe` y `java.exe` en PATH. No aparecieron `ilspycmd`, `ghidraRun` ni `AssetRipper` mediante `Get-Command`; esto no descartaba instalaciones fuera del PATH. En esa fase documental todavía no se habían instalado las herramientas que se describen en los apartados posteriores.

## Preparación posterior con el archivo aportado

Se recibió un RAR de 1.082.712.411 bytes. El contenedor se abrió con 7-Zip y contiene una ISO; esta contiene un instalador Inno Setup 5.5.0 y un volumen de datos FreeArc. No se ha verificado aún la versión del juego: el nombre del paquete no basta para confirmarla. Se inspeccionaron los contenedores sin ejecutar el instalador. Todavía no hay ensamblados ni escenas Unity disponibles para analizar.

ILSpy CLI 8.2.0.7535 quedó instalado localmente y su comando de versión fue comprobado. Se eligió una versión compatible con el SDK .NET 6 disponible. [UnityPy](https://github.com/K0lb3/UnityPy) 1.25.4 quedó instalado en un entorno Python aislado dentro de la misma carpeta local y se verificó su importación; permitirá leer recursos sin iniciar el juego. También se preparó innoextract 1.9 desde su sitio oficial, comprobando el MD5 publicado para la descarga. Su uso confirmó la estructura del instalador, pero sus archivos de juego están en un volumen FreeArc externo.

El autor indicó que solo tiene el RAR y ofreció instalar el juego. Carpeta preparada para recibir los archivos instalados: `referencias-locales/hollow-knight/juego/`, excluida de Git y de la importación de Godot. El siguiente paso depende de disponer de `hollow_knight_Data` y sus ensamblados; no es necesario ejecutar el juego para el primer análisis estático.

## Ampliación: proyectos recientes con agentes de IA

Revisión del 2026-12-07 de README, documentación y metadatos de GitHub. Las siguientes capacidades son declaraciones de sus proyectos; todavía no se han validado con Hollow Knight en este equipo.

| Proyecto | Hallazgo y encaje |
|---|---|
| [REA / morluto](https://github.com/morluto/rea) | Es una candidata probable a la herramienta reciente que recuerda el autor. Integra agente, MCP, CLI y workflow de análisis; contempla ensamblados .NET y proveedores de análisis nativo. Los resultados incluyen evidencia y límites. |
| [ReversePort](https://github.com/laaielichter/reverseport) | Candidata orientada a juegos: declara lectura de recursos Unity y Godot, investigación reanudable y herramientas de planificación/verificación de portados. Su documentación distingue lectores probados solo con fixtures de casos reales. No asumir conversión automática completa de Hollow Knight a Godot. |
| [Corvus](https://github.com/Albasha0x0/Corvus) | MCP/CLI con binario autocontenido para Windows. Declara lectura de C#, IL y referencias .NET sin necesitar Ghidra; el pseudocódigo nativo sí tiene proveedores opcionales. Interesante para clases y relaciones entre métodos. |
| [ReAgent](https://github.com/Dryxio/reagent) | Flujo de reconstrucción y validación de funciones C/C++ con Ghidra y modelos. Menos directo para el comportamiento administrado de Hollow Knight; reconsiderar si aparece una necesidad nativa concreta. |

Metadatos observados a través de la API de GitHub: REA creado el 2026-04-14; ReversePort el 2026-10-12; Corvus el 2026-10-08. Los tres estaban sin archivar. Estos datos no prueban calidad ni compatibilidad funcional.

Se consultó el registro npm sin ejecutar los paquetes: `rea-agents` 7.0.0 y `reverseport` 1.32.0. Ambos declaran Node `^22.23.4 || ^24.22.1 || >=26.12.1`; el equipo tiene Node 24.15.0, por lo que necesitarían un runtime compatible antes de probar estas versiones. No se cambió Node ni la configuración MCP durante esta revisión. El tamaño descomprimido declarado del paquete REA fue 202.449.311 bytes y el de ReversePort 64.796.157 bytes, sin usarlo como estimación de instalación total.

Para esta demo, evaluar primero una pregunta pequeña sobre recursos Unity con ReversePort y contrastarla con UnityPy. REA es la alternativa general de integración. Corvus puede cubrir consultas C# si aporta ventajas frente a ILSpy. El objetivo de aceptación será obtener hechos verificables de una sala o animación y traducirlos a decisiones propias para Canaima, manteniendo separadas las observaciones y las inferencias.

## REA preparado tras identificar la herramienta

El autor confirmó que la herramienta que recordaba era REA. Se preparó `rea-agents` **7.0.0** en `referencias-locales/hollow-knight/herramientas/rea/`, con su skill incluida y Node **24.23.0** portátil. La descarga de Node se comprobó contra el SHA256 de `SHASUMS256.txt` del sitio oficial. El paquete npm quedó fijado en `package-lock.json`; la instalación no ejecutó scripts de dependencias. El Node global y las configuraciones MCP existentes no se modificaron.

Se añadió `herramientas/rea-local.ps1` para invocar esa instalación sin depender del PATH global:

```powershell
./herramientas/rea-local.ps1 --version
./herramientas/rea-local.ps1 mcp doctor --json
./herramientas/rea-local.ps1 inspect-managed-artifact 'RUTA/Assembly-CSharp.dll' --json
./herramientas/rea-local.ps1 inspect-managed-members 'RUTA/Assembly-CSharp.dll' --type 'TIPO_EXACTO' --json
```

Verificación realizada:

- CLI: versión 7.0.0 y ayuda funcional.
- Adaptador MCP: `healthy=true`; inicialización, identidad, petición de prueba e inventario correctos: **274 herramientas y 6 prompts**, sin elementos ausentes o duplicados. Esta prueba no registra el servidor en Codex ni acredita que un chat ya abierto lo haya cargado. REA puede utilizarse desde este chat por CLI.
- Inspección .NET estática sobre `ICSharpCode.Decompiler.dll`, una biblioteca de ILSpy usada solo como prueba: metadatos completos e identificación de ensamblado administrado AnyCPU. No se ejecutó esa biblioteca ni se atribuyen sus resultados a Hollow Knight.
- Inspección del `setup.exe` aportado: lectura satisfactoria de un PE x86. Esto describe el instalador, no el motor ni el código del juego que está comprimido en su archivo externo.

Resultados locales: `referencias-locales/hollow-knight/analisis/rea/prueba-mcp.json`, `prueba-dotnet.json` e `inspeccion-instalador.json`. Cuando REA resume una salida grande, su campo `delivery.next` conserva la ruta del paquete completo de evidencia para consultas posteriores.

Para estudiar el comportamiento C# se combinarán las referencias CIL y relaciones de REA con la decompilación de ILSpy; las escenas y texturas se leerán con UnityPy. Ghidra no está instalado ni se ha validado el análisis nativo profundo. La carpeta `juego/` todavía estaba vacía al terminar estas comprobaciones.

## Estado posterior: juego instalado y primer análisis completado

Tras disponer de los archivos instalados en `juego/`, se analizó estáticamente la copia 1.5.12459, motor Unity 6000.0.61f1. Se verificaron identidad del ensamblado y miembros seleccionados con REA, clases con ILSpy y escenas, materiales y bibliotecas con UnityPy. Se añadió TypeTreeGeneratorAPI 0.0.10 para interpretar MonoBehaviours desde las DLL; Matplotlib se usó para una gráfica propia de las medidas, sin reutilizar arte del juego.

Los hallazgos, propuestas para Canaima y límites del análisis están documentados en [analisis-hollow-knight.md](analisis-hollow-knight.md). El juego no se ejecutó durante este análisis; la lectura estática no sustituye capturas de GPU ni observación de una partida.
