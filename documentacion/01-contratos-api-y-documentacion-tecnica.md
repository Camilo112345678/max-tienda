# 1. Contratos API y documentación técnica

## 1.1 Propósito

Este documento describe el contrato HTTP del servicio de catálogo de MAX TIENDA (Marketplace USC, Equipo 7). El backend está construido con FastAPI y utiliza Supabase como persistencia. La URL base configurada actualmente en el frontend es:

`https://marketplace-usc-catalogo.onrender.com/api`

La documentación interactiva generada por FastAPI está disponible en `/docs` y el esquema OpenAPI en `/openapi.json`.

## 1.2 Convenciones

- Formato de intercambio: JSON.
- Identificadores de productos y vendedores: UUID.
- Precios: número mayor que cero.
- Inventario: entero mayor o igual a cero.
- Los productos visibles en el catálogo deben tener `activo = true`.
- `agotado` se calcula en la respuesta: es `true` cuando `stock <= 0`.
- Las fechas se almacenan/actualizan en UTC.
- Las rutas de producto usan el identificador UUID del registro en `cat_productos`.

## 1.3 Endpoints

### Estado del servicio

**GET** `/health`

Comprueba conectividad con la tabla `cat_productos`.

Respuesta saludable (referencial):

```json
{
  "status": "healthy",
  "service": "catalogo",
  "team": "Equipo 7",
  "version": "1.1.1",
  "database": "connected"
}
```

### Consultar categorías

**GET** `/api/categorias`

Devuelve las categorías activas de `public.cat_categorias`, ordenadas por nombre. El frontend utiliza este recurso para poblar los filtros y el selector de categorías del panel vendedor.

### Consultar catálogo

**GET** `/api/catalogo`

Parámetros opcionales:

| Parámetro | Tipo | Descripción |
|---|---|---|
| `buscar` | string | Busca coincidencias en nombre y descripción. |
| `categoria` | string | Filtra por coincidencia exacta de categoría. |
| `precio_max` | number | Precio máximo permitido. |
| `orden` | string | `price_asc`, `price_desc`, `name_asc` o `recent`. |

Ejemplo: `GET /api/catalogo?categoria=Tecnología&orden=price_asc`

Devuelve un arreglo de productos activos. Cada elemento incluye los campos almacenados en Supabase y el indicador calculado `agotado`.

### Consultar detalle

**GET** `/api/catalogo/{id}`

Devuelve un producto activo por UUID. Si no existe o está inactivo, responde HTTP 404.

### Publicar producto de vendedor

**POST** `/api/catalogo/vendedor`

Cuerpo JSON:

```json
{
  "nombre": "Audífonos inalámbricos",
  "categoria": "Tecnología",
  "descripcion": "Audífonos Bluetooth",
  "precio": 85000,
  "stock": 12,
  "imagen_url": "https://ejemplo.com/foto.jpg",
  "imagenes_url": ["https://ejemplo.com/foto.jpg"],
  "nombre_vendedor": "Tienda Demo",
  "vendedor_email": "vendedor@ejemplo.com"
}
```

Campos obligatorios: `nombre`, `categoria`, `descripcion`, `nombre_vendedor`, `vendedor_email`, `precio` y `stock`. La galería admite hasta 8 imágenes y el backend aplica límites de tamaño. Al guardar, el producto se inserta en `cat_productos` y se devuelve el registro creado.

### Actualizar producto propio

**PUT** `/api/catalogo/{producto_id}`

Cuerpo JSON:

```json
{
  "nombre": "Audífonos Bluetooth",
  "categoria": "Tecnología",
  "descripcion": "Versión actualizada",
  "precio": 90000,
  "stock": 10,
  "vendedor_email": "vendedor@ejemplo.com",
  "vendedor_id": "UUID-del-vendedor"
}
```

Actualiza nombre, categoría, descripción, precio, stock y fecha de actualización. El backend limita la actualización a un producto activo cuyo `vendedor_id` coincida con el identificador recibido o con el UUID determinístico calculado a partir del correo. Si no encuentra coincidencia, responde HTTP 404.

### Retirar producto propio

**DELETE** `/api/catalogo/{producto_id}`

Cuerpo JSON:

```json
{
  "vendedor_email": "vendedor@ejemplo.com",
  "vendedor_id": "UUID-del-vendedor"
}
```

No borra físicamente el registro: cambia `activo` a `false` y actualiza `actualizado_en`. Solo afecta el producto que coincida con el ID y el vendedor. Si no encuentra coincidencia, responde HTTP 404.

### Sincronizar productos externos

**POST** `/api/catalogo/sincronizar`

Acepta un producto, una lista o un objeto que contenga una lista en `productos`, `data` o `results`. Normaliza nombres de campos comunes y realiza upsert usando `producto_origen_id` como clave de conflicto. Los productos externos sin categoría reciben `General`.

### Sincronizar desde Equipo 4

**POST** `/api/catalogo/sincronizar-equipo4`

Consulta el endpoint de Equipo 4 configurado en el backend:

`https://marketplace-equipo4.onrender.com/api/productos`

Luego transforma e importa los productos mediante la lógica de sincronización.

## 1.4 Códigos HTTP esperados

| Código | Significado |
|---|---|
| 200 | Consulta, actualización o retiro exitoso. |
| 400 | Datos o identificadores inválidos. |
| 404 | Producto inexistente, inactivo o no perteneciente al vendedor indicado. |
| 413 | Imágenes o contenido exceden los límites configurados. |
| 500 | Error interno al interactuar con Supabase. |
| 502 | No fue posible consultar el servicio externo de Equipo 4. |

## 1.5 Persistencia

Tabla principal: `public.cat_productos`. Campos utilizados por el servicio incluyen `id`, `producto_origen_id`, `vendedor_id`, `nombre_vendedor`, `sku`, `nombre`, `descripcion`, `categoria`, `precio`, `stock`, `imagen_url`, `imagenes_url`, `activo`, `creado_en` y `actualizado_en`.

Tabla compartida de categorías: `public.cat_categorias`, con `id`, `nombre`, `activo` y `creado_en`. La base de datos registra categorías iniciales a partir de los productos y un trigger incorpora automáticamente nuevas categorías cuando se inserta o cambia la categoría de un producto.

## 1.6 Configuración y despliegue

Variables requeridas únicamente en el backend:
- `SUPABASE_URL`
- `SUPABASE_KEY`

No publicar la clave privilegiada de Supabase en el frontend ni en el repositorio. El frontend utiliza `frontend/config.js` para definir `API_URL`.

## 1.7 Observaciones técnicas y pendientes

- El backend habilita CORS con origen comodín; para producción conviene restringirlo a los dominios reales del frontend.
- El proyecto contiene lógica de rutas y acceso a Supabase principalmente en `backend/main.py`; una separación completa por puertos y adaptadores se propone en el documento de arquitectura hexagonal.
- La autenticación actual del vendedor es un mecanismo de prototipo basado en correo e identificador enviado por el cliente. No equivale a autenticación robusta con Supabase Auth. No debe considerarse protección suficiente para datos sensibles o una tienda de producción.
- Los contratos deben mantenerse sincronizados con el esquema OpenAPI de la versión desplegada.
