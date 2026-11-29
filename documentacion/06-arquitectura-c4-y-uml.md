# 6. Arquitectura C4 y UML

## 6.1 C4 – Contexto

```mermaid
flowchart LR
  visitante[Visitante]
  vendedor[Vendedor]
  equipo4[Marketplace Equipo 4]
  sistema[MAX TIENDA - Equipo 7]
  supabase[(Supabase PostgreSQL)]
  visitante -->|Consulta catálogo| sistema
  vendedor -->|Publica y administra| sistema
  sistema -->|Consulta productos| equipo4
  sistema -->|Lee y persiste| supabase
```

## 6.2 C4 – Contenedores

```mermaid
flowchart TB
  browser[Navegador - HTML/CSS/JavaScript]
  api[API REST - FastAPI]
  db[(Supabase / PostgreSQL)]
  external[API Equipo 4]
  browser -->|HTTP JSON| api
  api -->|Supabase client| db
  api -->|HTTP GET| external
```

## 6.3 Componentes del backend

```mermaid
flowchart TB
  routes[Rutas FastAPI]
  validation[Validación de solicitudes]
  catalog[Casos de uso del catálogo]
  repository[Acceso a datos Supabase]
  categories[Repositorio de categorías]
  integration[Adaptador HTTP Equipo 4]
  routes --> validation --> catalog
  catalog --> repository
  catalog --> categories
  catalog --> integration
  repository --> db[(PostgreSQL)]
  categories --> db
  integration --> team4[API Equipo 4]
```

## 6.4 UML – Clases del dominio

```mermaid
classDiagram
  class Producto {
    +UUID id
    +UUID producto_origen_id
    +UUID vendedor_id
    +String nombre
    +String descripcion
    +String categoria
    +Decimal precio
    +Integer stock
    +Boolean activo
    +estaAgotado() Boolean
  }
  class Vendedor {
    +UUID id
    +String nombre
  }
  class Categoria {
    +UUID id
    +String nombre
    +Boolean activo
  }
  Vendedor "1" --> "0..*" Producto : publica
  Categoria "1" --> "0..*" Producto : clasifica
```

## 6.5 Secuencia – Publicación de producto

```mermaid
sequenceDiagram
  actor Vendedor
  participant Web as Frontend
  participant API as FastAPI
  participant DB as Supabase
  Vendedor->>Web: Completa formulario
  Web->>API: POST /api/catalogo/vendedor
  API->>API: Valida campos y fotografías
  API->>DB: INSERT cat_productos
  DB-->>API: Registro creado
  API-->>Web: JSON del producto
  Web-->>Vendedor: Confirma publicación
```

## 6.6 Consideración de diseño

Los diagramas representan la separación lógica recomendada entre interfaz, API, reglas de catálogo y adaptadores de persistencia/integración. La implementación actual concentra parte de estas responsabilidades en `backend/main.py`; los diagramas sirven como modelo objetivo de evolución.
