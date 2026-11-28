# 2. Matriz de integración y evidencias

## 2.1 Objetivo

Registrar los componentes que intercambian información en MAX TIENDA, sus responsabilidades, contratos y evidencias que deben conservarse para demostrar la integración.

## 2.2 Componentes integrados

| Origen | Destino | Mecanismo | Datos intercambiados | Evidencia verificable |
|---|---|---|---|---|
| Navegador / frontend | Backend Equipo 7 | HTTP/JSON mediante Fetch | Consultas, publicaciones, cambios y retiros de productos | Captura de Network/DevTools y respuesta HTTP |
| Backend Equipo 7 | Supabase | Cliente Python de Supabase | Registros de `cat_productos` | Captura de tabla y consulta SQL |
| Backend Equipo 7 | Equipo 4 | HTTP GET | Productos publicados por el equipo proveedor | Respuesta del endpoint y resultado de sincronización |
| Backend Equipo 7 | Supabase | Trigger PostgreSQL | Categorías asociadas a productos | Filas de `cat_categorias` después de insertar/actualizar |
| Usuario vendedor | Frontend | Formulario y sesión local | Datos de producto y datos de sesión | Captura del formulario y panel del vendedor |

## 2.3 Matriz de operaciones

| ID | Operación | Endpoint / recurso | Resultado esperado | Estado documental |
|---|---|---|---|---|
| INT-01 | Consultar catálogo | `GET /api/catalogo` | Lista productos activos | Implementado en código; adjuntar captura de ejecución |
| INT-02 | Consultar detalle | `GET /api/catalogo/{id}` | Detalle del producto activo o 404 | Implementado en código; adjuntar captura de ejecución |
| INT-03 | Publicar producto | `POST /api/catalogo/vendedor` | Registro persistido en Supabase | Implementado en código; validar con registro de prueba |
| INT-04 | Editar producto | `PUT /api/catalogo/{id}` | Actualización del producto del vendedor | Implementado en código; validar antes/después |
| INT-05 | Retirar producto | `DELETE /api/catalogo/{id}` | `activo=false`, sin borrado físico | Implementado en código; validar estado en BD |
| INT-06 | Sincronizar catálogo | `POST /api/catalogo/sincronizar` | Upsert por `producto_origen_id` | Implementado en código; adjuntar respuesta |
| INT-07 | Importar Equipo 4 | `POST /api/catalogo/sincronizar-equipo4` | Productos externos disponibles en catálogo | Implementado en código; adjuntar respuesta y comparación |
| INT-08 | Mantener categorías | Tabla `cat_categorias` y trigger | Categoría nueva registrada una sola vez | Creado en Supabase; adjuntar captura de tabla |

## 2.4 Evidencias que se deben adjuntar

Guardar las evidencias reales en una subcarpeta de entrega (por ejemplo, `documentacion/evidencias/`) y referenciarlas en esta matriz:

1. **EVI-01 – Catálogo:** captura del navegador mostrando productos recibidos desde la API.
2. **EVI-02 – API:** captura de Swagger en `/docs` con una consulta exitosa.
3. **EVI-03 – Supabase productos:** captura de `public.cat_productos` mostrando un registro publicado.
4. **EVI-04 – Publicación:** captura del formulario y respuesta exitosa de publicación.
5. **EVI-05 – Edición:** comparación de los valores del producto antes y después de guardar.
6. **EVI-06 – Retiro:** evidencia de que el producto quedó con `activo=false` y ya no aparece en el catálogo público.
7. **EVI-07 – Equipo 4:** respuesta del proceso de sincronización y producto importado.
8. **EVI-08 – Categorías:** captura de `public.cat_categorias` con las categorías activas.
9. **EVI-09 – Salud:** respuesta de `GET /health` con estado de base de datos conectada.

> No se incluyen capturas simuladas. Los elementos anteriores son una lista de evidencias que el equipo debe obtener desde los sistemas ejecutados.

## 2.5 Procedimiento de verificación de integración

1. Abrir `https://marketplace-usc-catalogo.onrender.com/health` y comprobar el estado del servicio.
2. Consultar `https://marketplace-usc-catalogo.onrender.com/docs`.
3. Ejecutar `GET /api/catalogo` y comparar la respuesta con los registros activos de Supabase.
4. Publicar un producto de prueba con datos identificables y confirmar su inserción en `cat_productos`.
5. Confirmar que la categoría del producto exista en `cat_categorias`.
6. Modificar precio o stock y comprobar el cambio persistido.
7. Retirar únicamente el producto de prueba y confirmar que el registro se conserva con `activo=false`.
8. Ejecutar la sincronización de Equipo 4 y revisar `importados`, `total_recibidos` y `errores`.

## 2.6 Criterios de aceptación

- Las respuestas HTTP deben corresponder al contrato.
- Los cambios persistentes deben reflejarse al volver a consultar el catálogo.
- Los registros de otros vendedores/equipos no deben alterarse.
- La retirada de un producto debe ser lógica, no una eliminación física.
- Las categorías compartidas deben evitar duplicados por nombre exacto.
- Toda evidencia debe incluir fecha, operación y resultado; ocultar claves, tokens y datos personales.

## 2.7 Registro de ejecución

| Fecha | ID evidencia | Responsable | Resultado | Enlace / ubicación |
|---|---|---|---|---|
| Pendiente de diligenciar | — | — | — | — |
