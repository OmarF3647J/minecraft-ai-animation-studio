# Agente 04 — Modelador 3D
## Proyecto: El secreto de la aldea Minecraft
**Documento de entrega:** `deliverables/04_modeler.md`  
**Fecha de revisión:** 30 de diciembre de 2026  
**Referencia narrativa:** guion definitivo y Biblia de continuidad suministrados para esta tarea.  
**Estado:** especificación de modelado y preparación de producción; no equivale a modelos Blender aprobados.

## 1. Objetivo

Preparar la especificación técnica de personajes, props y escenarios para su construcción e integración en Blender 4.5 LTS. Los recursos deberán conservar el lenguaje cúbico de Minecraft, permitir rigging y animación, y respetar los 75 planos del storyboard y los 360 segundos de duración.

Este documento distingue los diseños narrativos aprobados de las decisiones técnicas propuestas. No declara terminados modelos, texturas, rigs, exportaciones ni validaciones que no hayan sido generados y comprobados.

## 2. Desarrollo

### 2.1 Convenciones generales de modelado

Se conserva como base del plan técnico existente:

- 1 bloque Minecraft = 1 unidad Blender = 16 píxeles de referencia.
- Eje Z vertical; frente del personaje hacia −Y.
- Origen de personaje en el suelo, entre los pies; transformaciones aplicadas y escala neutral 1.
- Geometría cúbica, aristas nítidas y texturas pixel art con interpolación Closest.
- Piezas móviles separadas y pivotes explícitos; el modelador entrega geometría y jerarquía, el Agente 05 desarrolla el rig y la animación.
- Un identificador único por recurso. Las colecciones deben ser reutilizables y estar separadas por personaje, props y entorno.
- No incorporar recursos extraídos del juego ni reutilizar texturas protegidas sin autorización.

La convención de 1 unidad por bloque es la referencia del plan de modelado existente. Debe comprobarse contra los modelos de bloque ya presentes antes de generar nuevos archivos.

### 2.2 Personajes

#### CHR_001_STEVE — Steve

**Diseño aprobado**
- Altura nominal: 2 bloques.
- Apariencia oficial: `projects/historia/assets/skins/MISUTAGARU.png`.
- No sustituir, recolorear, redibujar ni modificar los píxeles de la skin.
- Eje habitual: Steve a la izquierda de pantalla.
- Personalidad sobria; expresividad con cejas, párpados, boca y pequeñas inclinaciones de cabeza.

**Preparación geométrica**
- Separar cabeza, torso, brazo izquierdo/derecho y pierna izquierda/derecha.
- Reservar piezas faciales independientes para cejas, párpados y boca, si la skin y el diseño disponible lo permiten.
- Manos compatibles con espada y pan; no fijar los props a la geometría.
- Root en el origen, cuello, hombros y caderas como pivotes de referencia.

**Textura**
- Importar la skin original sin alterar su contenido. Verificar dimensiones, orientación y distribución de brazos antes de mapear.
- El plan histórico presupone skin de 64×64 y brazos de 4 píxeles; la Biblia vigente ordena conservar el archivo MISUTAGARU sin modificaciones. Si su distribución difiere, prevalece el archivo fuente y se adapta el mapeo, no la imagen.

**Bloqueo:** el archivo fuente no está confirmado en el snapshot remoto consultado. No crear una skin sustituta ni marcar el personaje como aprobado hasta disponer de la imagen original.

#### CHR_002_BRUNO — Bruno, oso pardo

**Diseño aprobado**
- Es un oso pardo cúbico, no un aldeano ni un humanoide con cabeza de oso.
- Altura erguido aproximada: 2 bloques.
- Locomoción principal en cuatro patas; puede incorporarse para negociar o expresarse.
- Centro de gravedad bajo, cuatro apoyos legibles, zancada animal y volumen continuo de oso.
- Mochila ceñida al torso, sin impedir el movimiento.
- Eje habitual: Bruno a la derecha de pantalla.

**Preparación geométrica**
- Volumen principal de torso y cadera; pecho y hombros con suficiente separación para la zancada cuadrúpeda.
- Cabeza cúbica de oso con hocico, orejas y ojos legibles en planos medios y primeros planos.
- Cuatro extremidades con piezas independientes y pivotes en hombros/caderas; patas delanteras capaces de soportar el peso en cuadrupedia.
- Preparar una postura erguida mediante articulación de cadera/columna y apoyo de patas traseras, sin convertir la malla en un cuerpo humanoide.
- Cejas/párpados y boca preparados para actuación sencilla.
- Pivotes y jerarquía deben permitir juntar/separar las patas delanteras (mentira/confesión) y cerrar los ojos.
- Punto de anclaje de mochila independiente del cuerpo.

**Pruebas de pose requeridas**
1. Cuadrupedia neutral.
2. Caminar y correr en cuatro apoyos.
3. Incorporación sobre dos patas.
4. Negociación con patas delanteras elevadas.
5. Mentira: patas delanteras recogidas.
6. Confesión: patas delanteras separadas y postura abierta.
7. Protección de mochila y transporte del corazón.

**Bloqueo:** no aprobar el modelo hasta verificar silueta, centro de gravedad y poses con el rig del Agente 05.

#### CHR_003_CUSTODIO — Guardián de piedra y cristal

**Diseño aprobado**
- Guardián antiguo de piedra y cristal; no es malvado y sobrevive al final.
- Un solo ojo, cristales violetas y pupila contráctil.
- Movimiento pesado y lento.
- El corazón de cristal vuelve a su pecho; las grietas se cierran al restaurarse.
- Escala de referencia del plan: 10 bloques de altura.

**Preparación geométrica**
- Cuerpo de piedra con piezas diferenciadas: torso, cabeza/estructura ocular, brazos, manos y piernas.
- Un único conjunto ocular; no añadir segundo ojo ni rasgos faciales humanoides.
- Pupila como pieza independiente con pivote centrado para contracción radial o escala controlada.
- Cristales violetas como geometría separada y reutilizable.
- Grietas como piezas/curvas o mapas separados que permitan estados abierto y cerrado sin destruir el modelo.
- Mano con volumen suficiente para atrapar a Bruno de forma legible.
- Cavidad de pecho con silueta coincidente con `PRP_002_CORAZON_CRISTAL`.
- Socket de pecho llamado `SOCKET_CRYSTAL`; debe tener la misma transformación y orientación de referencia que el cristal.
- Preparar un control visual de pecho vacío, corazón insertado y grietas cerradas.

**Bloqueo:** la dimensión definitiva del cristal y la forma exacta de la cavidad deben fijarse conjuntamente con el modelo PRP_002 antes de cerrar la geometría del torso. El marco hundido alrededor del pecho continúa siendo propuesta, no diseño aprobado.

### 2.3 Props

| ID | Recurso | Requisitos de modelado y continuidad |
|---|---|---|
| PRP_001 | Mochila | Volumen cúbico adaptado a Bruno; tapa independiente con bisagra posterior; interior suficiente para cristal y paño; correa ceñida. |
| PRP_002 | Corazón de cristal | Un único objeto reutilizado en mochila, pecho y altar; brillo violeta contenido; geometría cúbica/cristalina legible; origen y orientación documentados. |
| PRP_003 | Paño | Pieza sencilla que envuelve parcialmente el corazón en la mochila. |
| PRP_004 | Corona de esmeraldas | Solo como reflejo breve sobre el cristal en P66; no convertirla en accesorio permanente de Bruno. |
| PRP_005 | Espada | Objeto independiente que Steve pueda sujetar. |
| PRP_006 | Pan | Objeto divisible visualmente en mitades para compartir en P53–P54 y P75. |
| PRP_007 | Antorcha | Llama separable del soporte para VFX de absorción y restitución. |
| PRP_008 | Farol violeta | Objeto que el Custodio deja en la plaza; luz y parpadeo se implementan en VFX. |
| PRP_009 | Farol de piedra | Recurso del mundo flotante, inicialmente apagado. |
| PRP_010 | Campana | Pieza suspendida con punto de pivote para oscilación. |
| PRP_011 | Escalera | Elementos separables para el derribo en P63; su uso por Bruno depende de resolver el acceso. |
| PRP_012 | Barril | Interior y abertura suficientes para Steve y Bruno comprimidos en P30–P32. |
| PRP_013 | Hoguera | Base y llama separadas; última fuente de luz absorbida en P58. |
| PRP_014 | Trigo | Tallos/bloques separados para cosecha en P02–P03. |

**Regla de continuidad del cristal:** no mostrar el corazón fuera de la mochila antes de P45. En P07, P18, P25 y P42 solo debe verse el brillo filtrado y controlado. El mismo recurso PRP_002 debe encajar físicamente en mochila, pecho y altar mediante sockets compatibles.

### 2.4 Escenarios y arquitectura

| ID | Escenario | Requisitos |
|---|---|---|
| ENV_001 | Bloques base | Biblioteca de bloques y materiales cúbicos reutilizables. |
| ENV_002 | Casas de aldea | Fachadas, tejados y ventanas con estados de luz controlables. |
| ENV_003 | Campanario | Volumen escalable, campana, tejados transitables y ruta de acceso visible. No cerrar geometría de acceso hasta aprobar la subida de Bruno. |
| ENV_004 | Plaza | Área de acción para Custodio, hoguera, barril, aldeanos y restauración de luces. |
| ENV_005 | Huerto, valla y puerta | Sendero de entrada de Bruno por derecha; composición espejo entre P01 y P73; puerta con pivote. |
| ENV_006 | Casa de Steve | Dormitorio con cama, mesa, ventana y antorcha; espacio para cámaras P09–P14. |
| ENV_007 | Bosque, rama y enredadera | Claro del portal, rama capaz de sostener a Bruno y enredadera separada para corte. |
| ENV_008 | Portal | Piedra con musgo y estados visuales débil/activo/tembloroso; el giro y partículas son VFX. |
| ENV_009 | Islas y ruinas | Plataformas suspendidas, ruinas y faroles apagados en dimensión del Custodio. |
| ENV_010 | Puente flotante | Bloques individuales separables para caída y colocación. |
| ENV_011 | Altar | Hueco con silueta exacta de PRP_002 y socket alineado. |
| ENV_012 | Mural | Tres paneles legibles: Custodio con corazón, corazón perdido por portal y mundo oscuro con pecho vacío. |

**Escala y encuadre:** construir primero módulos y proporciones de bloque; no imponer una relación de aspecto final mientras el formato 16:9/9:16 siga pendiente. Reservar espacio físico para cámaras, no fijar encuadres nuevos que contradigan el storyboard.

## 3. Jerarquías y pivotes de referencia

Todos los personajes deberán tener un objeto raíz `root`. Los nombres siguientes son nombres de trabajo para facilitar la integración; el Agente 05 puede mapearlos a su sistema de rig sin cambiar los identificadores de recurso.

| Recurso | Jerarquía/piezas | Pivotes principales |
|---|---|---|
| Steve | root, body, head, arm_L/R, leg_L/R, brow_L/R, eyelid_L/R, mouth | cuello, hombros, caderas |
| Bruno | root, body, chest, head, muzzle, ear_L/R, foreleg_L/R, hindleg_L/R, eyelid_L/R, mouth, backpack_socket | cuello, hombros, caderas y patas |
| Custodio | root, torso, head, eye, pupil, crystal_L/R, arm_L/R, hand_L/R, leg_L/R, crack_states, SOCKET_CRYSTAL | ojo/pupila, hombros, caderas, muñecas y pecho |
| Mochila | root, body, lid, strap_L/R, SOCKET_CRYSTAL | bisagra trasera de tapa |
| Campana | root, bell | punto superior de suspensión |
| Puerta | root, gate | bisagra |
| Escalera | root, ladder_sections | base y uniones separables |

Pose neutral: rotación cero, escala uno y transformaciones aplicadas cuando no comprometan los pivotes. Los sockets deben tener nombres únicos y orientación documentada.

## 4. Decisiones aprobadas

- Duración narrativa: 360 segundos, ocho escenas y 75 planos.
- Steve usa exclusivamente la skin oficial MISUTAGARU, sin alterar píxeles.
- Bruno es un oso pardo cuadrúpedo con capacidad de incorporarse; no es aldeano.
- El Custodio tiene un solo ojo, cristales violetas y sobrevive.
- PRP_002 es un único corazón de cristal reutilizado en mochila, pecho y altar.
- El brillo de mochila se mantiene contenido hasta la revelación P45.
- Estética cúbica Minecraft, texturas nítidas y materiales pixel art.
- El Agente 05 es responsable del rig y la animación; el modelador entrega geometría, jerarquías y pivotes.
- El eje habitual coloca a Steve a la izquierda y Bruno a la derecha.
- P01 y P73 comparten cámara y composición.

## 5. Propuestas pendientes de aprobación

1. **Acceso de Bruno al campanario (P61):** escalera exterior ancha o rampa con descansos que permita subir en cuatro patas. No elegir ni modelar una solución definitiva hasta aprobarla.
2. **Agarre/rescate de Steve (P63–P69):** el storyboard no define el punto de agarre ni cómo baja Steve. Propuesta del storyboard: Custodio restaurado ofrece su mano libre. No añadir esa acción a la geometría como hecho cerrado hasta aprobación.
3. **Antorcha de P59:** el origen no está explicado. Propuesta del storyboard: tomarla de un soporte encendido de la plaza. Modelar soporte solo si se aprueba.
4. **Cristal:** fijar dimensiones, facetas y orientación final antes de terminar cavidades de pecho y altar.
5. **Marco del pecho:** marco hundido para lectura en cámara es propuesta no aprobada.
6. **Formato de entrega visual:** relación de aspecto, FPS, plataforma, público e idioma de voces permanecen pendientes; no afectan a la geometría base, pero sí a pruebas finales de encuadre.

## 6. Archivos generados y rutas

En esta etapa quedan versionados estos archivos:

- `blender/scripts/modeling/t05_corazon_cristal.py` — generador procedural del recurso PRP_002, con socket, materiales, vistas de revisión, exportación GLB e informes automáticos. **El script está creado, pero todavía no se ha ejecutado en Blender.**
- `projects/historia/deliverables/04_modeler.md` — especificación de modelado, recursos, jerarquías, sockets, bloqueos y validaciones.

El script generará al ejecutarse el BLEND, GLB, tres PNG de revisión y los informes indicados en su código. Esos archivos todavía no existen en esta entrega. No se afirma que el modelo esté terminado ni aprobado.

## 7. Resultado para el siguiente agente

**Para Agente 05 — Animación/Rigging**
- Usar los IDs CHR_001_STEVE, CHR_002_BRUNO y CHR_003_CUSTODIO.
- Exigir extremidades independientes en Bruno y validar cuadrupedia antes de animar carrera o salto.
- Confirmar sockets y medidas de PRP_002 con modelado antes de animar la inserción del corazón.
- No animar el rescate de Steve hasta resolver y aprobar el agarre.

**Para Agente 06 — Fotografía**
- Mantener el eje Steve-izquierda/Bruno-derecha.
- Preservar P01/P73 como composición espejo.
- Solicitar modelos parciales del Custodio para P28–P32 y modelo completo para P58–P69.

**Para Agente 07 — VFX**
- Separar geometría de cristal, llama, grietas y pupila de sus efectos.
- Mantener el brillo de mochila oculto antes de P45.
- La onda dorada no debe representarse como explosión destructiva.

## 8. Validaciones realizadas

- [x] Se revisó el plan de modelado existente y su convención de escala.
- [x] Se organizó el inventario de personajes, props y escenarios contra el guion y el storyboard suministrados.
- [x] Se documentó el uso de un solo corazón PRP_002 y sus sockets.
- [x] Se registraron las propuestas narrativas pendientes que afectan geometría.
- [ ] Importación de MISUTAGARU.png y comprobación de UV: bloqueada por disponibilidad del archivo fuente.
- [ ] Modelos Blender y dimensiones: no ejecutado en esta entrega.
- [ ] Vistas frontal, lateral y tres cuartos: no generadas.
- [ ] Pruebas de articulación: no ejecutadas.
- [ ] Exportación GLB y reimportación en escena limpia: no ejecutadas.
- [ ] Aprobación visual humana: pendiente.

## 9. Dudas o bloqueos

- Confirmar disponibilidad de `projects/historia/assets/skins/MISUTAGARU.png` en el entorno de modelado.
- Confirmar la geometría final del cristal antes de cerrar las cavidades del Custodio y altar.
- Resolver las propuestas de P61, P63–P69 y el origen de la antorcha de P59.
- La relación de aspecto y FPS siguen sin estar definidos.
- La existencia de archivos locales más recientes que el snapshot remoto de `main` debe verificarse antes de ejecutar o repetir tareas, para evitar duplicados o sobrescrituras.
