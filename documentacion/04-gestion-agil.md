# 4. Gestión ágil

## 4.1 Objetivo

Definir una forma de trabajo ágil para planear, construir, integrar y validar MAX TIENDA por entregas pequeñas, con responsabilidades claras y revisión frecuente.

## 4.2 Enfoque de trabajo

Se propone utilizar Scrum ligero con iteraciones cortas. El equipo mantiene un Product Backlog priorizado, selecciona tareas para cada Sprint y revisa el incremento al finalizar. Si el curso utiliza otro marco, esta guía puede adaptarse.

## 4.3 Roles sugeridos

| Rol | Responsabilidad |
|---|---|
| Product Owner / representante funcional | Priorizar necesidades y aceptar criterios de entrega. |
| Facilitador Scrum | Coordinar reuniones, detectar bloqueos y promover mejora continua. |
| Desarrollo frontend | Interfaz de catálogo, detalle, formularios y panel de vendedor. |
| Desarrollo backend | API, validaciones, integración y persistencia. |
| Integración / QA | Contratos, pruebas, evidencias y coordinación con otros equipos. |

Una persona puede asumir más de un rol según el tamaño del equipo.

## 4.4 Backlog inicial

| ID | Historia de usuario | Criterio de aceptación | Prioridad |
|---|---|---|---|
| HU-01 | Como visitante, quiero consultar productos para conocer la oferta. | Se muestran productos activos con nombre, precio, imagen y categoría. | Alta |
| HU-02 | Como visitante, quiero filtrar por categoría y precio. | Los filtros modifican los resultados de forma correcta. | Alta |
| HU-03 | Como visitante, quiero ver el detalle de un producto. | El detalle muestra descripción, fotos, precio y stock. | Media |
| HU-04 | Como vendedor, quiero publicar un producto. | El producto queda persistido y aparece en el catálogo. | Alta |
| HU-05 | Como vendedor, quiero editar mis publicaciones. | Solo se actualiza el producto propio y los cambios persisten. | Alta |
| HU-06 | Como vendedor, quiero retirar una publicación. | Se marca inactiva y deja de aparecer públicamente. | Alta |
| HU-07 | Como equipo integrador, quiero sincronizar productos externos. | Los productos se importan sin duplicarse por ID de origen. | Alta |
| HU-08 | Como administrador del catálogo, quiero compartir categorías. | Las categorías se almacenan centralmente y se evitan duplicados. | Media |
| HU-09 | Como equipo, quiero consultar el estado del servicio. | `/health` informa estado del backend y conexión a la BD. | Media |

## 4.5 Flujo de trabajo

1. Refinar historias y dividirlas en tareas pequeñas.
2. Asignar prioridad y estimación relativa.
3. Seleccionar trabajo para el Sprint.
4. Desarrollar en ramas o cambios pequeños y revisar antes de integrar.
5. Ejecutar pruebas locales y de integración.
6. Desplegar el incremento en el entorno de prueba.
7. Demostrar el resultado con criterios de aceptación y evidencias.
8. Registrar aprendizajes y acciones de mejora.

## 4.6 Eventos sugeridos

- **Planeación:** objetivo del Sprint y selección de historias.
- **Seguimiento breve:** qué se completó, qué sigue y qué bloquea.
- **Revisión:** demostración del incremento funcional.
- **Retrospectiva:** qué funcionó, qué debe mejorar y acciones concretas.

## 4.7 Definición de terminado (Definition of Done)

Una tarea se considera terminada cuando:

- Cumple sus criterios de aceptación.
- El código está integrado en la rama acordada.
- No contiene secretos ni credenciales.
- Las pruebas aplicables pasan.
- La documentación técnica se actualiza.
- La evidencia solicitada queda registrada.
- No rompe funciones ya verificadas del catálogo.

## 4.8 Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Contratos diferentes entre equipos | Fallos de integración | Acordar JSON y endpoints antes de implementar. |
| Cambios directos sin pruebas | Regresiones | Revisar cambios y probar flujos críticos. |
| Variables de entorno ausentes | Servicio no inicia | Mantener lista de variables y validar despliegue. |
| Datos duplicados | Catálogo inconsistente | Usar upsert y clave de origen estable. |
| Evidencias incompletas | No se demuestra el cumplimiento | Asignar responsable y código a cada evidencia. |
| Credenciales expuestas | Acceso no autorizado | Mantener claves privadas solo en el servidor. |

## 4.9 Métricas sencillas

- Historias terminadas frente a comprometidas por Sprint.
- Pruebas aprobadas frente a ejecutadas.
- Defectos abiertos y cerrados.
- Tiempo de resolución de bloqueos.
- Porcentaje de operaciones críticas con evidencia.
