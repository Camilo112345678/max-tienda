from datetime import datetime, timezone
from typing import Optional, Any
from uuid import UUID, uuid5, NAMESPACE_URL

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware

from database import supabase

app = FastAPI(title="Servicio de Catálogo - Equipo 7", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




@app.get("/health")
def health():
    try:
        supabase.table("cat_productos").select("id").limit(1).execute()
        return {"status": "healthy", "service": "catalogo", "team": "Equipo 7",
                "version": "1.1.1", "database": "connected"}
    except Exception as exc:
        return {"status": "degraded", "service": "catalogo", "team": "Equipo 7",
                "version": "1.1.1", "database": "error"}

@app.get("/")
def inicio():
    return {
        "servicio": "Catálogo - Equipo 7",
        "docs": "/docs",
        "catalogo": "/api/catalogo",
        "detalle": "/api/catalogo/{id}",
    }


@app.get("/api/categorias")
def obtener_categorias():
    """Devuelve las categorías activas almacenadas en Supabase."""
    try:
        respuesta = (supabase.table("cat_categorias")
                     .select("id,nombre")
                     .eq("activo", True)
                     .order("nombre")
                     .execute())
        return respuesta.data or []
    except Exception as exc:
        raise HTTPException(status_code=500, detail="No se pudieron consultar las categorías") from exc


@app.get("/api/catalogo")
def obtener_catalogo(
    buscar: Optional[str] = None,
    categoria: Optional[str] = None,
    precio_max: Optional[float] = None,
    orden: Optional[str] = "recent",
):
    query = supabase.table("cat_productos").select("*").eq("activo", True)

    if categoria:
        query = query.eq("categoria", categoria)
    if precio_max is not None:
        query = query.lte("precio", precio_max)
    if buscar:
        texto = buscar.replace(",", " ").replace("(", " ").replace(")", " ").strip()
        if texto:
            query = query.or_(f"nombre.ilike.%{texto}%,descripcion.ilike.%{texto}%")

    if orden == "price_asc":
        query = query.order("precio", desc=False)
    elif orden == "price_desc":
        query = query.order("precio", desc=True)
    elif orden == "name_asc":
        query = query.order("nombre", desc=False)
    else:
        query = query.order("creado_en", desc=True)

    res = query.execute()
    items = res.data or []

    for item in items:
        item["agotado"] = item.get("stock", 0) <= 0

    return items


@app.get("/api/catalogo/{id}")
def obtener_producto(id: str):
    res = (
        supabase.table("cat_productos")
        .select("*")
        .eq("id", id)
        .eq("activo", True)
        .limit(1)
        .execute()
    )

    if not res.data:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    producto = res.data[0]
    producto["agotado"] = producto.get("stock", 0) <= 0
    return producto



@app.post("/api/catalogo/vendedor")
def publicar_producto_vendedor(payload: Any = Body(...)):
    """Publica un producto del vendedor directamente en Supabase."""
    from uuid import uuid4

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="El cuerpo debe ser un objeto JSON")

    nombre = str(payload.get("nombre") or "").strip()
    categoria = str(payload.get("categoria") or "").strip()
    descripcion = str(payload.get("descripcion") or "").strip()
    nombre_vendedor = str(payload.get("nombre_vendedor") or "").strip()
    correo = str(payload.get("vendedor_email") or "").strip().lower()
    imagen = str(payload.get("imagen_url") or "")
    imagenes = payload.get("imagenes_url") or ([imagen] if imagen else [])
    if not isinstance(imagenes, list) or not all(isinstance(x, str) for x in imagenes):
        raise HTTPException(status_code=400, detail="imagenes_url debe ser una lista de imágenes")
    if len(imagenes) > 8 or sum(len(x) for x in imagenes) > 5000000:
        raise HTTPException(status_code=413, detail="Máximo 8 fotos y 5 MB en total")
    if not imagen and imagenes:
        imagen = imagenes[0]
    try:
        precio = float(payload.get("precio"))
        stock = int(payload.get("stock"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Precio y cantidad deben ser números")

    if not nombre or not categoria or not descripcion or not nombre_vendedor or not correo:
        raise HTTPException(status_code=400, detail="Faltan datos obligatorios del producto o vendedor")
    if precio <= 0 or stock < 0:
        raise HTTPException(status_code=400, detail="El precio debe ser mayor a cero y la cantidad no puede ser negativa")
    if len(imagen) > 1500000:
        raise HTTPException(status_code=413, detail="La imagen es demasiado grande; selecciona una foto más pequeña")

    # Identificador estable del vendedor para asociar sus publicaciones.
    vendedor_id = str(uuid5(NAMESPACE_URL, f"max-tienda-vendedor:{correo}"))
    producto_id = str(uuid4())
    ahora = datetime.now(timezone.utc).isoformat()
    registro = {
        "producto_origen_id": producto_id,
        "vendedor_id": vendedor_id,
        "nombre_vendedor": nombre_vendedor,
        "sku": f"VEN-{producto_id[:8].upper()}",
        "nombre": nombre,
        "descripcion": descripcion,
        "categoria": categoria,
        "precio": precio,
        "stock": stock,
        "imagen_url": imagen,
        "imagenes_url": imagenes,
        "activo": True,
        "actualizado_en": ahora,
    }
    try:
        respuesta = supabase.table("cat_productos").insert(registro).execute()
        if not respuesta.data:
            raise HTTPException(status_code=500, detail="Supabase no devolvió el producto guardado")
        producto = respuesta.data[0]
        producto["vendedor_email"] = correo
        return producto
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No se pudo guardar el producto en Supabase: {str(exc)[:300]}")


@app.put("/api/catalogo/{producto_id}")
def actualizar_producto_vendedor(producto_id: str, payload: Any = Body(...)):
    """Actualiza en Supabase una publicación del vendedor propietario."""
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Envía los datos del producto y el correo del vendedor")
    correo = str(payload.get("vendedor_email") or "").strip().lower()
    if not correo:
        raise HTTPException(status_code=400, detail="Falta el correo del vendedor")
    try:
        UUID(producto_id)
        precio = float(payload.get("precio"))
        stock = int(payload.get("stock"))
    except (ValueError, TypeError, AttributeError):
        raise HTTPException(status_code=400, detail="Identificador, precio o cantidad inválidos")
    nombre = str(payload.get("nombre") or "").strip()
    categoria = str(payload.get("categoria") or "").strip()
    descripcion = str(payload.get("descripcion") or "").strip()
    if not nombre or not categoria or not descripcion or precio <= 0 or stock < 0:
        raise HTTPException(status_code=400, detail="Revisa nombre, categoría, descripción, precio y cantidad")
    vendedor_id_recibido = str(payload.get("vendedor_id") or "").strip()
    if vendedor_id_recibido:
        try:
            vendedor_id = str(UUID(vendedor_id_recibido))
        except (ValueError, TypeError, AttributeError):
            raise HTTPException(status_code=400, detail="Identificador de vendedor inválido")
    else:
        vendedor_id = str(uuid5(NAMESPACE_URL, f"max-tienda-vendedor:{correo}"))
    try:
        respuesta = (
            supabase.table("cat_productos")
            .update({
                "nombre": nombre, "categoria": categoria, "descripcion": descripcion,
                "precio": precio, "stock": stock,
                "actualizado_en": datetime.now(timezone.utc).isoformat()
            })
            .eq("id", producto_id)
            .eq("vendedor_id", vendedor_id)
            .eq("activo", True)
            .execute()
        )
        if not respuesta.data:
            raise HTTPException(status_code=404, detail="No se encontró el producto o no pertenece a este vendedor")
        return respuesta.data[0]
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No se pudieron guardar los cambios: {str(exc)[:300]}")


@app.delete("/api/catalogo/{producto_id}")
def eliminar_producto_vendedor(producto_id: str, payload: Any = Body(...)):
    """Desactiva la publicación si pertenece al vendedor que la solicita."""
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Envía el correo del vendedor")

    correo = str(payload.get("vendedor_email") or "").strip().lower()
    if not correo:
        raise HTTPException(status_code=400, detail="Falta el correo del vendedor")

    try:
        UUID(producto_id)
    except (ValueError, TypeError, AttributeError):
        raise HTTPException(status_code=400, detail="Identificador de producto inválido")

    vendedor_id_recibido = str(payload.get("vendedor_id") or "").strip()
    if vendedor_id_recibido:
        try:
            vendedor_id = str(UUID(vendedor_id_recibido))
        except (ValueError, TypeError, AttributeError):
            raise HTTPException(status_code=400, detail="Identificador de vendedor inválido")
    else:
        vendedor_id = str(uuid5(NAMESPACE_URL, f"max-tienda-vendedor:{correo}"))
    try:
        respuesta = (
            supabase.table("cat_productos")
            .update({"activo": False, "actualizado_en": datetime.now(timezone.utc).isoformat()})
            .eq("id", producto_id)
            .eq("vendedor_id", vendedor_id)
            .eq("activo", True)
            .execute()
        )
        if not respuesta.data:
            raise HTTPException(status_code=404, detail="No se encontró el producto o no pertenece a este vendedor")
        return {"eliminado": True, "id": producto_id, "mensaje": "Producto retirado del catálogo"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No se pudo eliminar el producto: {str(exc)[:300]}")


@app.post("/api/catalogo/sincronizar")
def sincronizar_producto(payload: Any = Body(...)):
    # Acepta un producto, una lista o respuestas envueltas en data/productos/results.
    if isinstance(payload, dict):
        for key in ("productos", "data", "results"):
            if isinstance(payload.get(key), list):
                payload = payload[key]
                break
        else:
            payload = [payload]
    if not isinstance(payload, list) or not all(isinstance(p, dict) for p in payload):
        raise HTTPException(status_code=400, detail="Envía un producto o una lista de productos en JSON")

    importados = 0
    errores = []
    for p in payload:
        origen_raw = p.get("id") or p.get("producto_origen_id") or p.get("_id")
        nombre = p.get("nombre") or p.get("name") or p.get("titulo")
        precio = p.get("precio", p.get("price"))
        if not origen_raw or not nombre or precio is None:
            errores.append({"id": str(origen_raw) if origen_raw else None,
                            "error": "Faltan id, nombre o precio"})
            continue
        try:
            try:
                origen_id = str(UUID(str(origen_raw)))
            except (ValueError, TypeError, AttributeError):
                origen_id = str(uuid5(NAMESPACE_URL, f"max-tienda-equipo4:{origen_raw}"))

            vendedor_raw = p.get("vendedor_id") or p.get("seller_id") or p.get("usuario_id")
            try:
                vendedor_id = str(UUID(str(vendedor_raw))) if vendedor_raw else None
            except (ValueError, TypeError, AttributeError):
                vendedor_id = None

            imagen = p.get("imagen_url") or p.get("imagen") or p.get("image_url") or ""
            if isinstance(imagen, dict):
                imagen = imagen.get("secure_url") or imagen.get("url") or imagen.get("src") or ""
            categoria = p.get("categoria") or p.get("category") or "General"
            if isinstance(categoria, dict):
                categoria = categoria.get("nombre") or categoria.get("name") or "General"

            registro = {
                "producto_origen_id": origen_id,
                "vendedor_id": vendedor_id,
                "nombre_vendedor": p.get("nombre_vendedor") or p.get("seller_name") or "Vendedor Oficial USC",
                "sku": str(p.get("sku") or origen_raw),
                "nombre": str(nombre),
                "descripcion": p.get("descripcion") or p.get("description") or "",
                "categoria": str(categoria),
                "precio": float(precio),
                "stock": int(p.get("stock", p.get("cantidad", p.get("quantity", 0))) or 0),
                "imagen_url": str(imagen),
                "activo": bool(p.get("activo", p.get("active", True))),
                "actualizado_en": datetime.now(timezone.utc).isoformat(),
            }
            supabase.table("cat_productos").upsert(
                registro, on_conflict="producto_origen_id"
            ).execute()
            importados += 1
        except Exception as exc:
            errores.append({"id": str(origen_raw), "error": str(exc)[:300]})

    return {"importados": importados, "total_recibidos": len(payload), "errores": errores}

@app.post("/api/catalogo/sincronizar-equipo4")
def sincronizar_equipo4():
    import json
    from urllib.request import urlopen
    from urllib.error import URLError

    url = "https://marketplace-equipo4.onrender.com/api/productos"
    try:
        with urlopen(url, timeout=25) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=f"No se pudo consultar Equipo 4: {exc}")

    if isinstance(data, list):
        productos = data
    elif isinstance(data, dict):
        productos = data.get("productos") or data.get("data") or data.get("results") or []
        if isinstance(productos, dict):
            productos = productos.get("productos") or productos.get("items") or []
    else:
        productos = []
    if not isinstance(productos, list):
        raise HTTPException(status_code=502, detail="Equipo 4 respondió en un formato no reconocido")
    return sincronizar_producto(productos)
