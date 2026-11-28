# 5. Autenticación, seguridad y pruebas V&V – F08

## 5.1 Propósito

Documentar el mecanismo actual de identificación del vendedor, los controles de seguridad relevantes y un plan de Verificación y Validación (V&V) para MAX TIENDA, asociado al formato F08.

**Nota:** este documento es una guía técnica y una matriz de pruebas propuesta. Debe completarse con los resultados, fechas, responsables y evidencias de la ejecución real del equipo. No representa una certificación ni afirma que todas las pruebas ya fueron ejecutadas.

## 5.2 Autenticación actual

En la versión actual del frontend, el registro y la sesión de vendedor se gestionan en el navegador mediante `localStorage`. El correo del vendedor se envía al backend en operaciones de publicación, edición y retiro. El backend asocia publicaciones con un UUID determinístico derivado del correo, y el frontend también puede enviar un `vendedor_id` guardado localmente.

Este mecanismo permite probar el flujo funcional del prototipo, pero **no es autenticación segura para producción**:
- Los datos de `localStorage` pueden ser modificados por el usuario.
- Un correo enviado en el cuerpo de la petición no demuestra identidad.
- Un UUID guardado en el navegador puede copiarse o manipularse.
- La contraseña local del prototipo no debe considerarse protegida como una credencial de producción.

## 5.3 Recomendación de autenticación para producción

Implementar Supabase Auth o un proveedor de identidad equivalente:

1. El usuario se registra e inicia sesión con el proveedor.
2. El frontend recibe un access token válido.
3. El frontend envía el token como `Authorization: Bearer <token>`.
4. El backend verifica firma, emisor, audiencia y expiración del token mediante el mecanismo oficial de verificación.
5. La identidad del vendedor se obtiene de un identificador confiable del token, no de un correo libre enviado en JSON.
6. Las operaciones de escritura verifican la propiedad del producto.
7. Las políticas RLS de Supabase refuerzan los permisos de acceso a las tablas.

No se debe incluir la clave `service_role` ni otra clave secreta en JavaScript del navegador, archivos públicos o repositorios.

## 5.4 Controles de seguridad

| Control | Situación / recomendación |
|---|---|
| Claves de Supabase | Deben existir solo en variables de entorno del backend. |
| CORS | El backend actual permite cualquier origen; restringir a dominios autorizados para producción. |
| Validación de entrada | El backend valida campos obligatorios, precio, stock, UUID e imágenes. Mantener pruebas negativas. |
| Propiedad de productos | El backend filtra por producto, vendedor y estado activo; reforzar con identidad verificada. |
| Retiro de productos | Se realiza baja lógica con `activo=false`. |
| RLS | Mantener RLS habilitado en tablas del esquema público y políticas acordes al acceso requerido. |
| Categorías | La tabla `cat_categorias` permite lectura pública de categorías activas; las escrituras deben quedar restringidas al backend/rol autorizado. |
| Datos personales | No guardar ni exponer contraseñas en texto plano; minimizar datos personales en logs y evidencias. |
| Transporte | Usar HTTPS en frontend, API y conexiones externas. |
| Errores | Evitar devolver detalles internos o secretos en mensajes públicos. |

## 5.5 Verificación y Validación

- **Verificación:** comprobar que el producto se construyó correctamente según especificaciones, contratos, reglas y diseño.
- **Validación:** comprobar que el sistema resuelve la necesidad del usuario y que los flujos son utilizables en el escenario esperado.

## 5.6 Matriz de pruebas V&V

Los estados se dejan como **Pendiente** hasta que el equipo ejecute y registre cada caso.

| ID | Tipo | Caso de prueba | Resultado esperado | Estado |
|---|---|---|---|---|
| VV-01 | Verificación | Consultar `GET /api/catalogo` | HTTP 200 y arreglo de productos activos | Pendiente |
| VV-02 | Verificación | Consultar detalle con UUID existente | HTTP 200 y datos del producto | Pendiente |
| VV-03 | Verificación | Consultar detalle inexistente/inactivo | HTTP 404 | Pendiente |
| VV-04 | Verificación | Publicar producto válido | HTTP exitoso y registro en Supabase | Pendiente |
| VV-05 | Verificación | Publicar sin nombre o categoría | HTTP 400 | Pendiente |
| VV-06 | Verificación | Publicar precio cero o negativo | HTTP 400 | Pendiente |
| VV-07 | Verificación | Publicar stock negativo | HTTP 400 | Pendiente |
| VV-08 | Verificación | Enviar más de 8 imágenes | HTTP 413 | Pendiente |
| VV-09 | Verificación | Editar producto propio | Cambios persistidos en Supabase | Pendiente |
| VV-10 | Seguridad | Intentar editar producto de otro vendedor | No se modifica; respuesta de no encontrado/no autorizado | Pendiente |
| VV-11 | Verificación | Retirar producto propio | `activo=false`; el producto deja de aparecer en catálogo | Pendiente |
| VV-12 | Seguridad | Intentar retirar producto ajeno | No se modifica | Pendiente |
| VV-13 | Integración | Sincronizar un producto externo | Se importa y se asocia al ID de origen | Pendiente |
| VV-14 | Integración | Sincronizar dos veces el mismo origen | No se duplica el registro | Pendiente |
| VV-15 | Verificación | Insertar producto con nueva categoría | Categoría aparece en `cat_categorias` | Pendiente |
| VV-16 | Validación | Navegar el catálogo y filtrar por categoría | El usuario encuentra productos de la categoría seleccionada | Pendiente |
| VV-17 | Validación | Ver detalle del producto | Usuario identifica precio, fotos, descripción y disponibilidad | Pendiente |
| VV-18 | Validación | Usar panel del vendedor para publicar, editar y retirar | Flujos comprensibles y resultado visible | Pendiente |
| VV-19 | Seguridad | Revisar archivos públicos y repositorio | No hay claves privadas ni contraseñas expuestas | Pendiente |
| VV-20 | Operación | Consultar `GET /health` | Servicio informa estado y conexión de base de datos | Pendiente |

## 5.7 Registro de ejecución F08

Completar una fila por prueba ejecutada:

| Campo | Información |
|---|---|
| Proyecto | MAX TIENDA – Marketplace USC |
| Equipo | Equipo 7 |
| Formato | F08 – Verificación y Validación |
| Versión evaluada | Registrar commit/tag desplegado |
| Ambiente | Local / Render / Supabase (indicar cuál) |
| Fecha de ejecución | Pendiente |
| Responsable | Pendiente |
| Datos de prueba | UUID o referencia no sensible del registro |
| Resultado obtenido | Pendiente |
| Evidencia | Ruta o enlace a captura/log sanitizado |
| Observaciones | Pendiente |

## 5.8 Criterios de aprobación

Una prueba se marca **Aprobada** solo cuando:
- Se ejecutó en el ambiente indicado.
- El resultado observado coincide con el esperado.
- Se guardó evidencia reproducible.
- No se expusieron claves, tokens ni datos sensibles.

Si el resultado no coincide, marcar **Fallida**, registrar el defecto, responsable y acción correctiva, y volver a ejecutar después del ajuste.

## 5.9 Conclusión

MAX TIENDA cuenta con operaciones de catálogo conectadas a Supabase, sincronización externa y gestión de publicaciones. La validación formal debe completarse ejecutando la matriz anterior sobre una versión identificada del sistema. Antes de utilizar el mecanismo de vendedores en producción, se recomienda reemplazar la sesión local del prototipo por autenticación verificada y reforzar las políticas de autorización.
