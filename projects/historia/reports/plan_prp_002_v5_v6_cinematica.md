# PRP_002 — Corrección de V5 y desarrollo V6 cinematográfica

## Objetivo

La prioridad es que el Corazón de Cristal funcione mejor dentro de una animación cinematográfica. La cantidad de vóxeles no es un criterio de aprobación artística.

## V5 — Corrección de animación

Se conserva la geometría, materiales, socket `SOCKET_CRYSTAL`, eje frontal `-Y` y los archivos históricos V1–V4. El script actualizado corrige la animación:

- Interpolación Bézier con manejadores auto-clamped.
- Modificador cíclico en los canales animados para evitar que el pulso se detenga al terminar el rango.
- Doble latido discreto.
- Emisión del núcleo sincronizada con su escala y la luz puntual.
- Respiración global muy sutil, resonancia de cristales y movimiento de partículas.
- Duración: 48 fotogramas a 24 fps (2 segundos).

La corrección del script está publicada; los archivos BLEND, GLB, renders e informe deben regenerarse localmente antes de considerar V5 corregida.

## V6 — Mejora cinematográfica

V6 parte de la base geométrica de V5 y centra el avance en el movimiento:

- Ciclo de 96 fotogramas a 24 fps (4 segundos).
- Doble latido con un segundo impulso más suave.
- Levitación y balanceo globales de amplitud reducida.
- Emisión del núcleo, vetas y arcos de resonancia sincronizados.
- Cristales con oscilaciones desfasadas para evitar movimiento mecánico.
- Partículas con deriva orbital elíptica y retorno al punto inicial.
- Interpolación suavizada y curvas cíclicas.
- Render extra en el pico del primer latido: `PRP_002_V6_pulse_peak.png`.

V6 mantiene el socket y eje de integración de versiones anteriores. Es una pasada de animación y presentación, no una carrera por aumentar el conteo de geometría.

## Ejecución

Desde la raíz del repositorio, con Blender 4.5 LTS:

```bash
blender --background --factory-startup --python-exit-code 1 --python blender/scripts/modeling/t05_corazon_cristal_v5.py
blender --background --factory-startup --python-exit-code 1 --python blender/scripts/modeling/t05_corazon_cristal_v6.py
```

Ejecutar ambos comandos por separado. V5 regenera sus propios archivos; V6 genera archivos independientes con sufijo V6.

## Revisión obligatoria

1. Comparar V3, V5 corregida y V6 en frontal, lateral y tres cuartos con encuadre equivalente.
2. Reproducir la animación completa, no aprobarla solo por una imagen fija.
3. Revisar que el núcleo no parpadee, no se queme en blanco y no atraviese el cuerpo.
4. Confirmar que los cristales no se desprendan ni vibren mecánicamente.
5. Confirmar que las partículas no atraviesen el corazón ni salten al cerrar el ciclo.
6. Probar el GLB exportado y comprobar que conserva la animación.
7. Mantener `human_visual_approval: false` hasta la revisión visual humana.

## Estado

- Script V5 corregido: publicado, pendiente de ejecutar y regenerar sus artefactos.
- Script V6: publicado, pendiente de ejecutar, validar y revisar en movimiento.
- Aprobación artística: pendiente.
- No reemplazar la referencia V3 hasta que V5/V6 la superen en movimiento y composición.
