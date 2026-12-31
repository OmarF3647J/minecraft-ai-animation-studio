# Agente 04 – Plan de modelado 3D

*Proyecto «historia» · El secreto de la aldea Minecraft · Actualizado el 26 de diciembre de 2026*

Plan aprobado de 16 tareas, **todas pendientes**. No se ha creado ningún modelo. La duración oficial del proyecto es de **360 segundos**, con 8 escenas y 75 planos.

## Estado de partida

- **Repositorio:** [OmarF3647J/minecraft-ai-animation-studio](https://github.com/OmarF3647J/minecraft-ai-animation-studio), revisado en el commit `270ca42`. Contiene las instrucciones de los agentes, el plan de producción y dos guiones; no vi modelos ni scripts de Blender.
- **Guion vigente:** `projects/historia/guion_definitivo.md`.
- **Guion inicial:** `projects/historia/El secreto de la aldea Minecraft – Guion.md` se conserva como documento histórico; no se elimina ni se sobrescribe.
- **Codespaces:** Python 3.14.2, sin Blender ni `bpy`.
- **Prueba externa:** en un entorno aparte, `bpy` 4.5.18 LTS con Python 3.11 funcionó sin interfaz, con un render pequeño por CPU. Falta comprobarlo en Codespaces.

## Versión y carpetas

La versión objetivo es **Blender 4.5 LTS**, sujeta a comprobar el entorno de ejecución. Estas carpetas se crearán al ejecutar las tareas; las subcarpetas de `assets/` son una propuesta.

```
blender/scripts/modeling/
projects/historia/assets/
  models/characters/
  models/props/
  models/environments/
  textures/
  exports/glb/
  renders/
  reports/
```

## Reglas de modelado

- 1 bloque = 1 unidad Blender = 16 píxeles.
- Geometría cúbica y texturas propias con interpolación Closest. No se extraen archivos del juego.
- El frente mira a −Y, Z es la altura, el origen va entre los pies y la escala queda aplicada a 1.
- Cada modelo es una colección que las escenas enlazan sin copiarla.
- Se respetan proporciones, posiciones, cámaras y continuidad del storyboard.
- No se añaden objetos, personajes ni hechos que no estén en el guion o el storyboard.

## Identificadores de modelos

Cada identificador es único y da nombre a la colección y al archivo GLB, por ejemplo `CHR_001_STEVE`.

| Identificador | Modelo | Tarea |
| --- | --- | --- |
| ENV\_001 | Bloques de construcción | 01 |
| CHR\_001 | Steve | 02 |
| CHR\_002 | Bruno (oso pardo) | 03 |
| CHR\_003 | Custodio | 04 |
| PRP\_001 | Mochila | 05 |
| PRP\_002 | Corazón de cristal | 05 |
| PRP\_003 | Paño | 05 |
| PRP\_004 | Corona de esmeraldas (reflejo, P61) | 05 |
| PRP\_005 | Espada | 06 |
| PRP\_006 | Pan | 06 |
| PRP\_007 | Antorcha | 06 |
| PRP\_008 | Farol violeta | 06 |
| PRP\_009 | Farol de piedra | 06 |
| CHR\_004 | Aldeano | 07 |
| CHR\_005 | Anciano | 07 |
| CHR\_006 | Gallina | 07 |
| CHR\_007 | Gallo | 07 |
| ENV\_002 | Casas | 08 |
| ENV\_003 | Campanario | 08 |
| PRP\_010 | Campana | 08 |
| PRP\_011 | Escalera | 08 |
| ENV\_004 | Plaza | 09 |
| ENV\_005 | Huerto, valla y puerta | 09 |
| PRP\_012 | Barril | 09 |
| PRP\_013 | Hoguera | 09 |
| PRP\_014 | Trigo | 09 |
| ENV\_006 | Casa de Steve y ventana | 10 |
| PRP\_015 | Cama | 10 |
| PRP\_016 | Mesa | 10 |
| ENV\_007 | Bosque, rama y enredadera | 11 |
| ENV\_008 | Portal | 11 |
| ENV\_009 | Islas y ruinas del Custodio | 12 |
| ENV\_010 | Puente flotante | 13 |
| ENV\_011 | Altar | 14 |
| ENV\_012 | Mural | 14 |

## Tareas

Cada tarea entrega su script (`blender/scripts/modeling/tNN_nombre.py`), sus renders, su informe y, si produce modelos, un GLB por identificador.

| Tarea | Contenido | Archivos principales | Se comprueba que | Estado |
| --- | --- | --- | --- | --- |
| 00 | Base: entorno, paleta, funciones comunes y validador | `comun.py`, `validar.py`, `prueba.blend` | `bpy` funciona sin interfaz; un cubo mide 1 unidad y se renderiza | Pendiente |
| 01 | Texturas y bloques de construcción | `bloques.blend`, texturas PNG | encajan sin huecos y se ven nítidos | Pendiente |
| 02 | Steve (2 bloques) | `steve.blend` | brazos y piernas independientes; sostiene espada y pan | Pendiente |
| 03 | Bruno, oso pardo (altura erguida aproximada de 2 bloques) | `bruno.blend` | silueta de oso; locomoción en cuatro patas; puede incorporarse sobre las patas traseras; patas delanteras independientes para gestos; mochila compatible; cierra los ojos | Pendiente |
| 04 | Custodio (10 bloques) | `custodio.blend` | la pupila se contrae (P27); mano donde cabe Bruno; hueco exacto del cristal; grietas que se cierran | Pendiente |
| 05 | Mochila, cristal, paño y corona de esmeraldas | `mochila.blend`, `cristal.blend`, `corona.blend` | la tapa abre; el cristal encaja en mochila, pecho y altar | Pendiente |
| 06 | Espada, pan, antorchas, faroles violeta y de piedra | `objetos_mano.blend` | antorcha y faroles se encienden y apagan | Pendiente |
| 07 | Aldeanos, anciano, gallinas y gallo | `secundarios.blend` | escala correcta junto a Steve | Pendiente |
| 08 | Casas, campanario, campana y escalera | `aldea.blend` | se puede correr por los tejados; la escalera se separa | Pendiente |
| 09 | Plaza, huerto, trigo, valla, puerta, barril y hoguera | `plaza.blend`, `huerto.blend` | la puerta gira; Steve y Bruno caben apretados en el barril | Pendiente |
| 10 | Casa de Steve: cama, mesa y ventana | `casa_steve.blend` | caben las cámaras de P09–P13 | Pendiente |
| 11 | Bosque, rama, enredadera y portal | `bosque_portal.blend` | portal débil, activo y tembloroso; la enredadera se corta | Pendiente |
| 12 | Mundo del Custodio: islas y ruinas | `mundo_custodio.blend` | se ve bien en P33 | Pendiente |
| 13 | Puente flotante | `puente.blend` | cada bloque cae y se coloca por separado | Pendiente |
| 14 | Altar, mural de tres dibujos y portal junto al altar | `altar_mural.blend` | el hueco coincide con el cristal; el portal de P53 enlaza el de la tarea 11 | Pendiente |
| 15 | Ensamblaje y control final | `prueba_escenas.blend`, `inventario.md` | todo enlaza y cubre los 75 planos | Pendiente |

**Orden:** la silueta del cristal (tarea 05) debe fijarse antes de modelar el pecho (04) y el altar (14). El portal (11) va antes de la 14.

## Continuidad del cristal

Se usa un solo modelo, `PRP_002`, con un tamaño único enlazado en la mochila, el pecho y el altar. Cada uno lleva un punto de anclaje llamado `SOCKET_CRYSTAL`. Los huecos del pecho y del altar tienen exactamente su silueta. Un marco hundido alrededor del pecho, para que se lea en cámara, es una propuesta aún sin aprobar.

## Guía de rigging

El modelador entrega piezas, pivotes y jerarquía; el rig y la animación son del Agente 05.

| Modelo | Piezas móviles | Pivotes |
| --- | --- | --- |
| Steve | `head`, `body`, `arm_L`, `arm_R`, `leg_L`, `leg_R`, cejas, párpados, boca | cuello, hombros y caderas |
| Bruno (oso pardo) | cabeza, torso, hocico, patas delanteras independientes, patas traseras, cola y párpados | cuello, hombros delanteros, caderas, rodillas/tobillos según rig; root y centro de gravedad adaptados a locomoción cuadrúpeda y postura bípeda |
| Custodio | cabeza, pupila, brazos, mano, piernas, grietas | articulaciones; centro del ojo para la pupila |
| Mochila | `lid` | borde trasero de la tapa |
| Puerta y escalera | `gate`, `ladder` | bisagra y base |

1. Todo cuelga de un objeto `root` en el origen.
2. Rotación en cero y escala 1 en la pose neutral.
3. Los lados `_L` y `_R` son los del personaje.
4. Referencia de Steve en píxeles de altura: caderas 12, hombros 22 y cuello 24, de un total de 32.
5. Cada informe incluye una tabla de pivotes y una pose de prueba.

## Skins, GLB y Blockbench

- **Skins:** Steve usa la distribución clásica de skin de Minecraft, PNG de 64×64 con brazos de 4 píxeles. Bruno y el Custodio usan mapas propios que se documentan en sus informes. La textura de Bruno debe corresponder a un oso pardo cúbico; no reutilizar la apariencia ni el mapa UV de un aldeano humanoide.
- **GLB:** se exporta a `assets/exports/glb/` y se reimporta en un archivo vacío para revisar escala, jerarquía, texturas y filtro nítido. Las luces y efectos que no se conserven se anotan.
- **Blockbench:** se usan cuboides con grupos y pivotes nombrados. La vía de intercambio propuesta es OBJ a un modelo genérico; hay que probarla en la tarea 00, porque OBJ no conserva jerarquía ni pivotes. Cada informe guarda las medidas y pivotes para reconstruirlos.

## Cómo se aprueba cada modelo

1. **Automático:** identificador, medidas, escala, pivotes, Closest y texturas sin rutas rotas.
2. **Visual:** renders de frente, lado y tres cuartos.
3. **Movimiento:** pose o apertura de prueba.
4. **Reutilización:** enlace en un archivo vacío e importación del GLB.
5. **Revisión humana:** solo entonces la tarea pasa a **Completada**.

## Documentos originales por incorporar

| Documento | ¿Existe? | Estado | Falta hacer |
| --- | --- | --- | --- |
| [Dirección creativa](https://claude.ai/artifact/2268VmTp1vqEZMa3Q1g6Wc) | Sí, fuera del repositorio | Desactualizada: dice 370 s y la sinopsis figura sin visto bueno | Exportarla en Markdown, incorporarla y anotar que rigen 360 s |
| [Storyboard de 75 planos](https://claude.ai/artifact/HfaXF4cuMhGTFPJag9zriL) | Sí, fuera del repositorio | Completo en planos (P01–P75), con dos dudas abiertas | Exportarlo en Markdown e incorporarlo |

Destino propuesto: `projects/historia/`. Las tareas `01_director.md` y `03_storyboard.md` son instrucciones, no estos documentos.

## Cómo continuar

1. Exporta este plan en Markdown y súbelo como `projects/historia/04_plan_modelado.md`.
2. Incorpora la dirección creativa y el storyboard.
3. Ejecuta la tarea 00. Estos comandos aún no se han probado en Codespaces:

```
pip install uv
uv venv -p 3.11 .venv
source .venv/bin/activate
uv pip install "bpy==4.5.*"
python -c "import bpy; print(bpy.app.version_string)"
```

4. No subas la carpeta `.venv` al repositorio.
5. Si `bpy` falla, guarda los scripts y ejecútalos en un equipo con Blender 4.5 LTS: `blender --background --python ruta/del/script.py`.
6. Avanza una tarea a la vez y cambia su estado solo tras revisarla.

Para pedir ayuda a otra persona o asistente, comparte este plan, el guion definitivo, el storyboard y `agents/modeler/README.md`, e indica el número de tarea.

## Dudas abiertas

- Cómo se salva Steve después de quedar colgando (P59–P60).
- De dónde obtiene la antorcha de P57.
- El marco del pecho del Custodio y el tamaño final del cristal.
