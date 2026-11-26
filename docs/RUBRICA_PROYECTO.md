# MAX TIENDA — Documentación de evaluación del proyecto

**Asignatura:** Construcción de Software II  
**Programa:** Tecnología en Desarrollo de Sistemas de Información y de Software  
**Proyecto:** Marketplace USC — Equipo 7 (Catálogo)  
**Repositorio:** https://github.com/Camilo112345678/max-tienda  
**API desplegada:** https://marketplace-usc-catalogo.onrender.com  
**Alcance de este documento:** criterios de la rúbrica distintos de publicación y disponibilidad en Google Play. Esos dos criterios (20 puntos) quedan fuera del alcance acordado.

> **Convención de honestidad:** “Implementado” describe algo visible en el código revisado; “Pendiente” requiere desarrollo o evidencia real; “Propuesto” es el diseño recomendado y no debe presentarse como funcional hasta probarlo.

## 1. Diagrama de casos de uso — 5 puntos

### Actores
- **Visitante/comprador:** consulta, busca, filtra productos y gestiona el carrito.
- **Vendedor autenticado:** administra sus publicaciones.
- **Servicio de catálogo:** consulta y entrega productos mediante la API.
- **Servicio de identidad central:** actor externo previsto para autenticación compartida; su integración con el login de MAX TIENDA está pendiente de confirmar e implementar.

### Casos de uso
- Consultar catálogo.
- Buscar y filtrar productos por categoría y precio.
- Ordenar productos.
- Ver información del producto (nombre, descripción, precio, foto y existencias).
- Agregar, modificar y retirar productos del carrito.
- Registrarse e iniciar/cerrar sesión como vendedor.
- Publicar producto con categoría, descripción, precio, cantidad e imagen.
- Consultar, editar y eliminar publicaciones propias.
- Sincronizar productos desde el servicio del Equipo 4.

```mermaid
flowchart LR
  V[Visitante / comprador]
  S[Vendedor]
  API[API de catálogo]
  E4[Servicio de inventario Equipo 4]
  ID[Identidad central - integración pendiente]
  V --> UC1((Consultar catálogo))
  V --> UC2((Buscar y filtrar))
  V --> UC3((Gestionar carrito))
  S --> UC4((Iniciar sesión))
  S --> UC5((Publicar producto))
  S --> UC6((Editar o eliminar publicación propia))
  S --> UC7((Consultar mis productos))
  API --> UC1
  API --> UC2
  E4 --> UC8((Sincronizar inventario))
  API --> UC8
  ID -. autenticación futura .-> UC4
```

**Estado:** los flujos de catálogo, filtros, carrito y formulario del vendedor existen en el frontend. La autenticación actual del frontend usa almacenamiento local y no es autenticación segura de producción. La sincronización y los permisos deben probarse en el entorno desplegado.

## 2. Arquitectura de la aplicación — 5 puntos

Arquitectura lógica por capas:

1. **Presentación:** HTML, CSS y JavaScript en `frontend/`. Renderiza catálogo, filtros, carrito y panel del vendedor.
2. **API / aplicación:** FastAPI en `backend/main.py`. Expone `GET /api/catalogo`, `GET /api/catalogo/{id}`, `POST /api/catalogo/sincronizar`, `POST /api/catalogo/sincronizar-equipo4` y `GET /health`.
3. **Persistencia:** Supabase mediante el cliente de `backend/database.py`; tabla principal `cat_productos`.
4. **Servicios externos:** inventario del Equipo 4 y, como objetivo de integración, autenticación central USC.

```mermaid
flowchart TB
  U[Comprador / vendedor] --> FE[Frontend HTML CSS JavaScript]
  FE -->|HTTP JSON| API[FastAPI - Equipo 7]
  API --> DB[(Supabase: cat_productos)]
  API -->|consulta de inventario| INV[API Equipo 4]
  FE -. autenticación por integrar .-> AUTH[Supabase Auth central]
```

**Variables de entorno del backend:** `SUPABASE_URL` y `SUPABASE_KEY`. No incluir claves privadas en el repositorio ni en capturas.

**Estado:** capas frontend, API y acceso a Supabase están presentes. La validación de identidad central y autorización por vendedor están pendientes. CORS abierto (`*`) debe restringirse a los dominios reales antes de producción.

## 3. Cronograma de actividades — 5 puntos

Cronograma sugerido para cerrar y validar la entrega. Ajustar las fechas a las fechas reales del equipo; no usarlo como registro histórico si no corresponde.

| Etapa | Actividades | Entregable / evidencia | Duración sugerida |
|---|---|---|---|
| 1. Levantamiento | Requisitos, actores, alcance y priorización | Casos de uso y MoSCoW | 1 día |
| 2. Diseño | Arquitectura, modelo de datos y prototipos | Diagramas y modelo BD | 2 días |
| 3. Backend | Endpoints, conexión Supabase, validaciones | API y documentación Swagger | 3 días |
| 4. Frontend | Catálogo, filtros, carrito y panel vendedor | Interfaz integrada | 3 días |
| 5. Seguridad | Auth central, autorización y 2FA | Flujo probado y evidencias | 3 días |
| 6. Pruebas | Casos funcionales, integración y regresión | Matriz con resultados reales | 2 días |
| 7. Entrega | Correcciones, despliegue y sustentación | Versión etiquetada y presentación | 1 día |

## 4. Método MoSCoW — 5 puntos

| Prioridad | Requisito |
|---|---|
| **Must have** | Consultar catálogo; mostrar nombre, precio, descripción, categoría, foto y stock; buscar y filtrar; API conectada a Supabase; control de acceso a las publicaciones; validación de datos; 2FA real para el inicio de sesión. |
| **Should have** | Sincronización de inventario con Equipo 4; edición y eliminación de publicaciones; mensajes claros; diseño adaptable a móvil. |
| **Could have** | Favoritos; historial de compras; panel de métricas para vendedores; recomendaciones. |
| **Won't have (esta entrega)** | Publicación y disponibilidad en Google Play, conforme al alcance acordado; pagos en línea si no existe pasarela integrada. |

## 5. Diseño de interfaz — 5 puntos

Pantallas y componentes identificados en el frontend:
- **Catálogo:** buscador, selector de categoría, precio máximo, ordenamiento, tarjetas de productos y contador de resultados.
- **Tarjeta de producto:** imagen, nombre, categoría, vendedor, descripción, precio, stock y acción para agregar al carrito.
- **Carrito:** listado, cantidades, subtotales, total, cerrar y vaciar.
- **Acceso de vendedor:** formulario de inicio de sesión/registro.
- **Panel de vendedor:** formulario de publicación y listado de productos propios con campos editables.

**Evidencias que deben adjuntarse:** capturas de catálogo en escritorio y móvil, filtros aplicados, carrito con productos, login, panel con una publicación real y edición de producto. Las capturas deben tomarse de la versión desplegada y no de datos ficticios si se afirma que son datos de producción.

## 6. Diseño de base de datos — 5 puntos

### Entidad principal: `cat_productos`

| Campo | Tipo lógico | Regla / propósito |
|---|---|---|
| id | UUID | Clave primaria |
| producto_origen_id | UUID | Identificador del producto en el sistema de origen; único cuando aplique |
| vendedor_id | UUID | Identificador del vendedor autenticado |
| nombre_vendedor | texto | Nombre público del vendedor |
| categoria | texto | Categoría del producto |
| sku | texto | Código de referencia |
| nombre | texto | Obligatorio |
| descripcion | texto | Descripción del artículo |
| precio | numérico | Mayor o igual a cero |
| imagen_url | texto | URL de imagen |
| stock | entero | Mayor o igual a cero |
| activo | booleano | Control de visibilidad |
| creado_en / actualizado_en | timestamp | Auditoría temporal |

### Relaciones lógicas propuestas
- Un vendedor puede publicar muchos productos (1:N).
- Cada producto pertenece a un vendedor.
- Un producto puede aparecer en muchos carritos y un carrito contiene muchos productos (N:M), mediante un detalle de carrito si se implementa persistencia del carrito.

### Índices y reglas
- Índice por categoría y precio para apoyar filtros.
- Restricción única para `producto_origen_id` cuando se use sincronización.
- Validar precio y stock no negativos.
- Activar RLS en Supabase y definir políticas que permitan al vendedor modificar únicamente filas cuyo `vendedor_id` coincida con el usuario autenticado.

**Importante:** el backend actual consulta `cat_productos`; antes de aplicar migraciones, verificar en Supabase que los tipos, restricciones, índices y políticas coincidan con este diseño. Las políticas RLS por vendedor y su comprobación con JWT todavía deben implementarse y probarse.

## 7. Planificación de Sprints — 5 puntos

| Sprint | Objetivo | Historias / tareas | Criterio de aceptación |
|---|---|---|---|
| Sprint 1 — Catálogo | Entregar consulta de productos | Listado, detalle, búsqueda, filtros y orden | API devuelve productos reales y frontend los muestra correctamente |
| Sprint 2 — Vendedor | Administrar publicaciones | Registro/login, crear, listar, editar y eliminar | Cada vendedor solo ve y modifica sus productos |
| Sprint 3 — Seguridad e integración | Asegurar el acceso e integrar inventario | Auth central, 2FA, JWT, RLS y sincronización Equipo 4 | Token validado en backend, segundo factor verificado y sincronización trazable |
| Sprint 4 — Calidad y entrega | Estabilizar y demostrar | Pruebas, correcciones, responsive, documentación y sustentación | Casos críticos aprobados y evidencias guardadas |

**Evidencia Scrum:** adjuntar tablero real con historias, responsables, estados, fechas, commits y actas breves de reuniones. No inventar capturas ni atribuir tareas a integrantes sin confirmación.

## 8. Pruebas de verificación y validación — 5 puntos

La ejecución debe hacerse contra la versión desplegada y una base de datos de prueba. Registrar fecha, entorno, resultado, evidencia y responsable.

| ID | Prueba | Resultado esperado | Estado inicial |
|---|---|---|---|
| VV-01 | Abrir `/health` | HTTP 200 y estado healthy | Pendiente de ejecutar |
| VV-02 | Consultar `/api/catalogo` | JSON con productos activos | Pendiente de ejecutar |
| VV-03 | Consultar ID inexistente | HTTP 404 | Pendiente de ejecutar |
| VV-04 | Filtrar por categoría | Solo productos de esa categoría | Pendiente de ejecutar |
| VV-05 | Aplicar precio máximo | Ningún precio supera el límite | Pendiente de ejecutar |
| VV-06 | Ordenar por precio | Orden ascendente/descendente correcto | Pendiente de ejecutar |
| VV-07 | Producto con stock cero | Se muestra agotado y no se permite agregar | Pendiente de ejecutar |
| VV-08 | Publicar producto con datos válidos | Se guarda y aparece en catálogo y panel | Pendiente de ejecutar |
| VV-09 | Precio negativo o campos obligatorios vacíos | Se rechaza con mensaje claro | Pendiente de ejecutar |
| VV-10 | Vendedor A intenta editar producto de B | Acceso denegado | Bloqueado hasta implementar autorización |
| VV-11 | Login con segundo factor incorrecto | Acceso denegado | Bloqueado hasta implementar 2FA |
| VV-12 | Sincronización con Equipo 4 | Importa productos válidos y reporta errores | Pendiente de ejecutar |

No marcar casos como aprobados sin ejecutar y guardar evidencia.

## 9. Plan de pruebas — 5 puntos

### Alcance
- Pruebas funcionales de catálogo, filtros, carrito y panel de vendedor.
- Pruebas de API, persistencia y sincronización.
- Pruebas de seguridad: autenticación, autorización, RLS, validación de entradas y 2FA.
- Pruebas de interfaz en Chrome de escritorio y navegador móvil.

### Datos de prueba
- Producto válido con stock 5.
- Producto válido con stock 0.
- Producto con precio 0 (si la regla del negocio lo permite).
- Producto con precio negativo (debe rechazarse).
- Categoría sin resultados.
- Dos vendedores de prueba con publicaciones separadas.

### Criterios de entrada
- API y base de datos de prueba disponibles.
- Variables de entorno configuradas.
- Versión identificada por commit.
- Datos de prueba preparados.

### Criterios de salida
- Todas las pruebas críticas ejecutadas.
- Cero defectos críticos abiertos.
- Casos fallidos documentados y corregidos o justificados.
- Evidencias adjuntas (capturas, respuestas HTTP y logs sin secretos).

### Formato de registro
| ID | Fecha | Versión/commit | Resultado (Pasa/Falla) | Evidencia | Responsable |
|---|---|---|---|---|---|
| VV-01 | Por registrar | Por registrar | No ejecutada | Por adjuntar | Por asignar |

## 10. Patrones de diseño de software — 5 puntos

Patrones y principios aplicables al proyecto:

- **Repository / Gateway (propuesto para formalizar):** encapsular las consultas a Supabase detrás de una capa de repositorio para separar persistencia de endpoints.
- **Service Layer:** concentrar reglas de negocio (validación de publicación, sincronización y control de stock) en servicios, evitando duplicarlas en rutas.
- **DTO / Data Mapper:** convertir el formato recibido del Equipo 4 al modelo interno de catálogo.
- **MVC / separación de responsabilidades:** la interfaz se separa de la lógica de API y la persistencia, aunque el frontend actual es JavaScript directo y no un MVC formal.

**Estado:** la conversión de productos externos en la sincronización ya refleja una labor de mapeo. Repository y Service Layer son recomendaciones de refactorización; no afirmar que están implementados formalmente sin clases/módulos y pruebas que lo demuestren.

## 11. Autenticación de dos factores (2FA) — 10 puntos

**Estado actual detectado:** el login del frontend mantiene usuarios y contraseñas en `localStorage`; el propio código lo identifica como práctica/prototipo. Esto no es autenticación segura ni 2FA y no debe presentarse como tal.

### Implementación requerida
1. Integrar el flujo de inicio de sesión con el proveedor de identidad central acordado por los equipos.
2. Habilitar un segundo factor real (por ejemplo, TOTP con aplicación autenticadora, o el método MFA soportado y configurado por el proveedor).
3. Exigir el segundo factor antes de emitir/aceptar la sesión autenticada de la aplicación.
4. Enviar el access token al backend mediante `Authorization: Bearer <token>`.
5. Validar firma, emisor, audiencia, expiración y claims del JWT en el backend usando la configuración oficial del proveedor.
6. Obtener el identificador del usuario desde el token validado; no aceptar `vendedor_id` enviado libremente por el navegador.
7. Aplicar RLS en Supabase para que cada vendedor solo gestione sus registros.
8. Probar acceso correcto, código incorrecto, código vencido, sesión expirada y acceso cruzado entre vendedores.

**No implementar una verificación ficticia** (código fijo, código escrito por el mismo usuario o segundo paso que no se valida en servidor). Antes de codificar, confirmar el proyecto de Supabase Auth central, el método MFA habilitado y el contrato JWT acordado por los equipos.

## 12. Experiencia de usuario (UX) — 5 puntos

Principios a validar:
- Navegación visible entre catálogo, carrito y panel.
- Formularios con campos identificados y validación antes de guardar.
- Mensajes de éxito y error comprensibles.
- Estado de agotado visible y bloqueo de compra cuando no hay stock.
- Diseño adaptable a escritorio y móvil.
- Imágenes con texto alternativo y controles utilizables por teclado.
- Evitar pérdida de datos al fallar una operación.

**Mejoras pendientes:** mostrar estados de carga y error diferenciados, confirmar eliminación, validar límites de imagen y sustituir el login local por autenticación real.

## 13. Trabajo en equipo — 10 puntos

### Distribución de responsabilidades sugerida (validar con el equipo)
| Rol Scrum | Responsabilidad | Evidencia requerida |
|---|---|---|
| Product Owner | Priorizar backlog y validar requisitos | Product backlog y aceptación |
| Scrum Master | Facilitar reuniones y remover bloqueos | Actas y seguimiento |
| Backend | API, Supabase, seguridad e integración | Commits, PR y pruebas |
| Frontend | Catálogo, carrito y panel vendedor | Commits, capturas y pruebas |
| QA / documentación | Plan de pruebas, resultados y manuales | Matriz de pruebas e informes |

Los integrantes pueden asumir más de un rol según el tamaño del equipo. Completar con nombres reales, tareas efectivamente realizadas y enlaces a commits/PR. La rúbrica exige colaboración y responsabilidad compartida; una tabla de roles sin evidencia no demuestra el criterio.

## 14. Diseño visual — 5 puntos

Guía de consistencia para MAX TIENDA:
- Mantener una paleta y tipografía coherentes en encabezado, filtros, tarjetas, formularios y panel.
- Dar prioridad visual al nombre del producto y precio.
- Usar imágenes de proporción uniforme y recorte consistente.
- Diferenciar estados normales, agotados, éxito y error sin depender solo del color.
- Mantener espacios, bordes, botones y tamaños consistentes.
- Verificar contraste, legibilidad y adaptación móvil.

**Evidencia:** capturas de las pantallas principales en escritorio y móvil. Registrar los ajustes visuales realizados en commits.

## 15. Sustentación del proyecto — 10 puntos

### Guion sugerido (8–10 minutos)
1. **Problema y objetivo (1 min):** necesidad de un catálogo central para consultar productos publicados por vendedores.
2. **Arquitectura (1 min):** frontend, FastAPI, Supabase y conexión con Equipo 4.
3. **Demostración comprador (2 min):** abrir catálogo, buscar, filtrar, ordenar y usar carrito.
4. **Demostración vendedor (2 min):** iniciar sesión, publicar producto con foto, editar cantidad/precio y eliminar una publicación. Usar solo una cuenta de prueba.
5. **API y datos (1 min):** mostrar Swagger, `/health`, listado y detalle.
6. **Seguridad y calidad (1 min):** explicar honestamente qué está implementado y mostrar pruebas reales; no afirmar que el 2FA está terminado hasta demostrarlo.
7. **Retos, trabajo del equipo y próximos pasos (1 min).**

### Preguntas que el equipo debe poder responder
- ¿Por qué se separó frontend, backend y base de datos?
- ¿Cómo se evita mostrar un producto inactivo o agotado?
- ¿Cómo se sincroniza el inventario de otro equipo?
- ¿Cómo se protege una publicación para que solo su vendedor pueda modificarla?
- ¿Qué valida el segundo factor y dónde se verifica?
- ¿Qué pruebas se ejecutaron y cuáles fueron sus resultados?

## 16. Lista de cierre antes de entregar

- [ ] Completar nombres reales y responsabilidades del equipo.
- [ ] Confirmar el esquema real de Supabase y las políticas RLS.
- [ ] Integrar autenticación central y 2FA real.
- [ ] Implementar autorización de vendedor en backend, no solo en JavaScript.
- [ ] Confirmar importación de productos de Equipo 4 con datos reales.
- [ ] Ejecutar y registrar todas las pruebas.
- [ ] Tomar capturas reales de escritorio y móvil.
- [ ] Adjuntar tablero Scrum, commits y actas.
- [ ] Ensayar sustentación y preguntas técnicas.
- [ ] Mantener fuera del alcance los dos criterios de Google Play acordados.

---
**Nota de evaluación:** esta documentación cubre el diseño y la preparación de evidencias de los criterios indicados, pero no sustituye las implementaciones ni los resultados de pruebas. En particular, 2FA, permisos por vendedor, evidencia de trabajo colaborativo y pruebas ejecutadas requieren confirmación real antes de asignarles la máxima calificación.
