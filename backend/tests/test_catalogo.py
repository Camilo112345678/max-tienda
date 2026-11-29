import importlib
import sys
import types
from pathlib import Path
from copy import deepcopy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient


class FakeQuery:
    def __init__(self, db, table):
        self.db = db
        self.table = table
        self.filters = []
        self.limit_value = None
        self.order_field = None
        self.descending = False

    def select(self, *_args, **_kwargs):
        return self

    def eq(self, field, value):
        self.filters.append((field, value))
        return self

    def lte(self, field, value):
        self.filters.append((field, ("lte", value)))
        return self

    def or_(self, *_args, **_kwargs):
        return self

    def order(self, field, desc=False):
        self.order_field = field
        self.descending = desc
        return self

    def limit(self, value):
        self.limit_value = value
        return self

    def execute(self):
        rows = deepcopy(self.db.tables.get(self.table, []))
        for field, expected in self.filters:
            if isinstance(expected, tuple) and expected[0] == "lte":
                rows = [row for row in rows if row.get(field, 0) <= expected[1]]
            else:
                rows = [row for row in rows if row.get(field) == expected]
        if self.order_field:
            rows.sort(key=lambda row: row.get(self.order_field) or "", reverse=self.descending)
        if self.limit_value is not None:
            rows = rows[:self.limit_value]
        return types.SimpleNamespace(data=rows)


class FakeSupabase:
    def __init__(self):
        self.tables = {
            "cat_productos": [
                {"id": "11111111-1111-4111-8111-111111111111", "nombre": "Audífonos",
                 "descripcion": "Bluetooth", "categoria": "Tecnología", "precio": 50000,
                 "stock": 0, "activo": True, "creado_en": "2026-11-01T00:00:00Z"},
                {"id": "22222222-2222-4222-8222-222222222222", "nombre": "Teclado",
                 "descripcion": "Mecánico", "categoria": "Tecnología", "precio": 90000,
                 "stock": 4, "activo": True, "creado_en": "2026-11-02T00:00:00Z"},
                {"id": "33333333-3333-4333-8333-333333333333", "nombre": "Oculto",
                 "descripcion": "", "categoria": "Hogar", "precio": 1000,
                 "stock": 2, "activo": False, "creado_en": "2026-11-03T00:00:00Z"},
            ],
            "cat_categorias": [
                {"id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", "nombre": "Tecnología", "activo": True},
                {"id": "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb", "nombre": "Hogar", "activo": False},
            ],
        }

    def table(self, name):
        return FakeQuery(self, name)


def setup_module():
    fake_database = types.ModuleType("database")
    fake_database.supabase = FakeSupabase()
    sys.modules["database"] = fake_database
    sys.modules.pop("main", None)


setup_module()
main = importlib.import_module("main")
client = TestClient(main.app)


def test_catalogo_incluye_agotado_y_omite_inactivos():
    response = client.get("/api/catalogo")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    agotado = next(item for item in data if item["nombre"] == "Audífonos")
    assert agotado["agotado"] is True
    assert all(item["nombre"] != "Oculto" for item in data)


def test_detalle_producto_activo():
    response = client.get("/api/catalogo/11111111-1111-4111-8111-111111111111")
    assert response.status_code == 200
    assert response.json()["agotado"] is True


def test_detalle_producto_inactivo_devuelve_404():
    response = client.get("/api/catalogo/33333333-3333-4333-8333-333333333333")
    assert response.status_code == 404


def test_categorias_solo_devuelve_activas():
    response = client.get("/api/categorias")
    assert response.status_code == 200
    assert [item["nombre"] for item in response.json()] == ["Tecnología"]
