# MINECRAFT AI ANIMATION STUDIO

## Identidad del proyecto

Estudio personal y local de animación 3D especializado en Minecraft. Su objetivo
es transformar historias en producciones audiovisuales mediante agentes de IA,
Python y Blender. No es una aplicación multiusuario.

## Prioridades

1. Calidad cinematográfica: historia visual, composición, actuación, luz y sonido.
2. Automatización reproducible y segura.
3. Continuidad estricta de personajes, escenarios, objetos y planos.
4. Herramientas gratuitas y de código abierto cuando sea posible.

## Tecnologías principales

- Python y Blender Python API (bpy).
- Blender 4.5 LTS como referencia del proyecto actual.
- FFmpeg para secuencias y montaje.
- MCP, ComfyUI y herramientas de IA como integraciones opcionales.
- GitHub para versionado del código y documentación.

## Arquitectura de agentes

1. Director creativo
2. Guionista
3. Storyboard
4. Modelador 3D
5. Animador
6. Director de fotografía
7. Especialista VFX
8. Renderizador
9. Especialista de audio
10. Control de calidad

Cada agente trabaja con un entregable identificable. El siguiente agente recibe
la historia, la biblia de continuidad y los resultados de sus dependencias cuando
están disponibles. Las decisiones aprobadas deben distinguirse de las propuestas.

## Reglas obligatorias

- No implementar autenticación de usuarios, registro ni login.
- No guardar credenciales, API keys o tokens en el repositorio.
- Mantener integraciones externas opcionales y configurables.
- No sobrescribir planes, tareas, assets ni renders sin autorización.
- No afirmar ejecuciones, renders o validaciones que no ocurrieron.
- Mantener continuidad de personajes y usar la biblia del proyecto.
- Probar cada módulo antes de continuar.
- Documentar los contratos JSON.
- Priorizar calidad cinematográfica y rendimiento razonable en el hardware disponible.

## Forma de trabajo

Desarrollar por hitos pequeños. Primero storyboard y previsualización; después
actuación, fotografía, VFX, render y calidad. No añadir complejidad de
infraestructura antes de tener un flujo de producción verificable.
