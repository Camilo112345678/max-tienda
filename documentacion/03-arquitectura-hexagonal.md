# 3. Arquitectura hexagonal

## 3.1 Propósito

Explicar cómo organizar MAX TIENDA siguiendo arquitectura hexagonal (Ports and Adapters), separando las reglas del catálogo de los detalles de HTTP, Supabase y la interfaz web.

## 3.2 Vista conceptual

```text
                 Adaptador de entrada
              Frontend web / HTTP / FastAPI
                         |
                         v
                 Puerto de entrada
             Casos de uso del catálogo
                         |
                         v
              Dominio / reglas de negocio
       Producto - Categoría - Vendedor - Inventario
                         |
                         v
                 Puerto de salida
             Repositorio de productos
                         |
                         v
                 Adaptador de salida
                 Supabase / PostgreSQL

       Adaptador externo adicional: API Equipo 4
       que ingresa mediante un caso de uso de sincronización.
```

## 3.3 Elementos de la arquitectura

### Dominio

Contiene conceptos y reglas independientes de FastAPI o Supabase:

- **Producto:** identificador, nombre, descripción, categoría, precio, stock, imágenes y estado.
- **Categoría:** nombre único y estado activo.
- **Vendedor:** propietario de publicaciones.
- **Reglas:** precio mayor que cero; stock no negativo; producto agotado cuando stock es cero; producto retirado cuando `activo=false`.

### Casos de uso

Operaciones que expresan las acciones del sistema:

- Consultar catálogo y aplicar filtros.
- Consultar detalle de producto.
- Publicar producto de vendedor.
- Actualizar publicación propia.
- Retirar publicación propia.
- Sincronizar productos externos.
- Registrar/consultar categorías.

### Puertos

Interfaces que definen lo que el núcleo necesita sin conocer la tecnología:

- `CatalogoRepository`: buscar productos, obtener por ID, guardar, actualizar y retirar.
- `CategoriaRepository`: listar y registrar categorías.
- `ProveedorCatalogo`: obtener productos de un sistema externo.
- `Clock` (opcional): proporcionar fecha/hora para facilitar pruebas.

### Adaptadores

- **Entrada HTTP:** rutas FastAPI que reciben parámetros y JSON, validan el formato y llaman a los casos de uso.
- **Persistencia:** implementación de repositorios con el cliente Supabase/PostgreSQL.
- **Integración externa:** cliente HTTP que consulta la API de Equipo 4.
- **Frontend:** aplicación web que consume la API y presenta el catálogo y panel del vendedor.

## 3.4 Flujo de publicación

1. El navegador envía el formulario como JSON a `POST /api/catalogo/vendedor`.
2. El adaptador HTTP valida y traduce la solicitud.
3. El caso de uso verifica reglas de publicación.
4. El puerto de repositorio solicita guardar el producto.
5. El adaptador Supabase inserta el registro en `cat_productos`.
6. El trigger de base de datos registra la categoría en `cat_categorias` si aún no existe.
7. El adaptador HTTP devuelve el producto guardado.

## 3.5 Estado actual frente al diseño objetivo

El repositorio actual implementa FastAPI en `backend/main.py` y accede a Supabase a través de `backend/database.py`. El frontend está en `frontend/`. Esta organización separa parcialmente presentación, API y acceso a datos, pero las rutas de FastAPI contienen tanto coordinación de casos de uso como consultas directas a Supabase.

Por lo tanto, la arquitectura hexagonal descrita aquí es el **modelo de diseño recomendado** para evolucionar el proyecto; no se afirma que el código actual ya tenga todos los puertos y adaptadores implementados como módulos independientes.

## 3.6 Estructura objetivo sugerida

```text
backend/
  app/
    domain/
      entities/
        producto.py
        categoria.py
      rules/
        validaciones.py
    application/
      ports/
        catalogo_repository.py
        categoria_repository.py
        proveedor_catalogo.py
      use_cases/
        consultar_catalogo.py
        publicar_producto.py
        actualizar_producto.py
        retirar_producto.py
        sincronizar_catalogo.py
    adapters/
      inbound/
        http/
          routes.py
          schemas.py
      outbound/
        persistence/
          supabase_catalogo_repository.py
          supabase_categoria_repository.py
        equipo4/
          equipo4_client.py
    main.py
```

## 3.7 Beneficios

- Pruebas unitarias del dominio sin conexión a Supabase.
- Posibilidad de cambiar Supabase por otro repositorio sin reescribir las reglas del negocio.
- Adaptadores HTTP independientes de los casos de uso.
- Integraciones externas aisladas y más fáciles de simular.
- Menor acoplamiento y mayor mantenibilidad.

## 3.8 Pruebas recomendadas

- Dominio: precio, stock, estado agotado y reglas de propiedad.
- Casos de uso: publicación, edición y retiro exitosos y fallidos.
- Adaptador Supabase: mapeo correcto de columnas y manejo de errores.
- Adaptador HTTP: validación de parámetros, códigos HTTP y formato JSON.
- Integración: persistencia real y sincronización con Equipo 4.
