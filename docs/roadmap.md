# Hoja de ruta

La prioridad es conseguir una producción cinematográfica verificable antes de
agregar más servicios o infraestructura.

## Hito 1 — Pipeline y continuidad
- Validar dependencias entre los diez agentes.
- Proteger contra sobrescritura accidental de planes y tareas.
- Definir un destino por entregable.
- Incorporar automáticamente la biblia y resultados previos.
- Precisar instrucciones de storyboard, animación, fotografía, render y calidad.

Salida: se generan diez tareas coherentes sin sobrescribir archivos y el agente
siguiente recibe los entregables previos disponibles.

## Hito 2 — Storyboard ejecutable
- Estabilizar el contrato de shotlist.json.
- Validar IDs, orden temporal, duración total y referencias de assets.
- Generar hojas de plano y un animatic de baja resolución.
- Revisar ritmo antes de invertir tiempo en renders finales.

Salida: todos los planos tienen temporización, acción y continuidad revisables.

## Hito 3 — Previsualización cinematográfica en Blender
- Importar shotlist y crear cámaras por plano.
- Generar objetivos, focales, keyframes y marcadores de escena.
- Añadir iluminación base por ambiente y código de color.
- Renderizar thumbnails y previews para detectar encuadres débiles.

Salida: se recorren los planos en Blender y el preview permite evaluar composición,
actuación y ritmo sin render final.

## Hito 4 — Actuación y animación
- Consolidar rigs y acciones reutilizables.
- Crear beats de anticipación, acción, reacción y asentamiento.
- Validar contactos, peso, locomoción y expresiones.
- Mejorar lipsync y gestos cuando el rig lo permita.

Salida: cada plano clave tiene una actuación legible aprobada.

## Hito 5 — Render recuperable y audio
- Separar perfiles Preview, Review y Final.
- Renderizar por rangos y reanudar fotogramas faltantes.
- Crear manifiestos y registros de ejecución.
- Sincronizar diálogos, música, ambientes y efectos.

Salida: el render puede reanudarse y la mezcla coincide con el montaje aprobado.

## Hito 6 — Control de calidad final
- Revisiones automáticas y humanas por asset, plano, secuencia y película.
- Detectar fotogramas faltantes, negros inesperados, clipping y errores visuales.
- Mantener matriz de defectos con severidad y estado.

Salida: cada requisito está aprobado o registrado como pendiente; no se declaran
pruebas que no se hayan ejecutado.

## Fuera de alcance por ahora
- Login, registro y base de datos multiusuario.
- Panel web y despliegue como SaaS.
- Servicios de IA de pago obligatorios.
