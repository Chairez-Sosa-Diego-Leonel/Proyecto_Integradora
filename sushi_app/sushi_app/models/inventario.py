"""Modelo de inventario: tabla `inventario`
(id, codigo, producto, categoria, almacen, fecha_ingreso, ultimo_conteo).

Las fechas se muestran como día/mes/año y se guardan como DATE de MySQL.
"""
from __future__ import annotations

from datetime import date, datetime

from .base import ModeloBase

CAMPOS = ("codigo", "producto", "categoria", "almacen", "fecha_ingreso", "ultimo_conteo")

INVENTARIO_EJEMPLO = [      # (código, producto, categoría, almacén, fecha dd/mm/aaaa)
    ("SUS-001", "Arroz japonés", "Granos", "Bodega 1", "12/10/2023"),
    ("SUS-003", "Atún rojo", "Pescado", "Cámara 2", "14/10/2023"),
    ("SUS-004", "Cebolla morada", "Verduras", "Bodega 1", "15/10/2023"),
    ("SUS-006", "Salsa soya", "Condimentos", "Bodega 1", "13/10/2023"),
    ("SUS-007", "Tofu", "Proteína", "Cámara 1", "14/10/2023"),
    ("SUS-008", "Nori (hojas)", "Envolturas", "Bodega 1", "12/10/2023"),
    ("SUS-010", "Gari (jengibre)", "Condimentos", "Bodega 1", "13/10/2023"),
]


def formatear_fecha(fecha: date | None) -> str:
    return fecha.strftime("%d/%m/%Y") if fecha else ""


def leer_fecha(texto: str) -> date | None:
    """'25/10/2026' -> date. Devuelve None si el texto no es una fecha válida."""
    try:
        return datetime.strptime(texto.strip(), "%d/%m/%Y").date()
    except ValueError:
        return None


class ModeloInventario(ModeloBase):
    def __init__(self, conexion) -> None:
        super().__init__(conexion)
        self._ejecutar(
            """CREATE TABLE IF NOT EXISTS inventario (
                   id            INT         NOT NULL AUTO_INCREMENT PRIMARY KEY,
                   codigo        VARCHAR(20) NOT NULL UNIQUE,
                   producto      VARCHAR(60) NOT NULL,
                   categoria     VARCHAR(40) NOT NULL DEFAULT '',
                   almacen       VARCHAR(40) NOT NULL DEFAULT '',
                   fecha_ingreso DATE        NOT NULL,
                   ultimo_conteo DATE        NULL
               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
        )

    def sembrar_ejemplos(self) -> None:
        if self._tabla_vacia("inventario"):
            for codigo, producto, categoria, almacen, fecha in INVENTARIO_EJEMPLO:
                self.agregar({
                    "codigo": codigo, "producto": producto, "categoria": categoria,
                    "almacen": almacen, "fecha_ingreso": fecha, "ultimo_conteo": fecha,
                })

    # ── Consultas ────────────────────────────────────────────
    def listar(self, texto: str = "") -> list[dict]:
        """Filas para la tabla (filtradas por código, producto, categoría o almacén)."""
        sql = "SELECT id, codigo, producto, categoria, almacen, ultimo_conteo FROM inventario"
        parametros: tuple = ()
        texto = texto.strip()
        if texto:
            patron = "%" + texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            sql += (" WHERE codigo LIKE %s OR producto LIKE %s"
                    " OR categoria LIKE %s OR almacen LIKE %s")
            parametros = (patron,) * 4
        sql += " ORDER BY codigo"
        filas = self._consultar(sql, parametros)
        for fila in filas:
            fila["ultimo_conteo"] = formatear_fecha(fila["ultimo_conteo"])
        return filas

    def obtener(self, producto_id: int) -> dict | None:
        """Registro completo (para el formulario de modificar)."""
        fila = self._consultar_uno(
            "SELECT id, codigo, producto, categoria, almacen, fecha_ingreso, ultimo_conteo "
            "FROM inventario WHERE id = %s", (producto_id,))
        if fila is not None:
            fila["fecha_ingreso"] = formatear_fecha(fila["fecha_ingreso"])
            fila["ultimo_conteo"] = formatear_fecha(fila["ultimo_conteo"])
        return fila

    def existe_codigo(self, codigo: str, ignorar_id: int | None = None) -> bool:
        """¿Ya hay otro producto con ese código? (sin distinguir mayúsculas)."""
        fila = self._consultar_uno(
            "SELECT id FROM inventario WHERE codigo = %s AND id <> %s",
            (codigo.strip(), ignorar_id if ignorar_id is not None else 0),
        )
        return fila is not None

    # ── Reglas de negocio ────────────────────────────────────
    @staticmethod
    def validar(valores: dict) -> str | None:
        """Devuelve el mensaje de error, o None si los datos son correctos."""
        codigo = valores["codigo"].strip()
        producto = valores["producto"].strip()
        if not codigo or not producto:
            return "Escribe al menos el código y el nombre del producto."
        for campo, maximo, etiqueta in (("codigo", 20, "El código"), ("producto", 60, "El producto"),
                                        ("categoria", 40, "La categoría"), ("almacen", 40, "El almacén")):
            if len(valores[campo].strip()) > maximo:
                return f"{etiqueta} admite máximo {maximo} caracteres."
        for campo, etiqueta in (("fecha_ingreso", "fecha de ingreso"), ("ultimo_conteo", "fecha del último conteo")):
            texto = valores[campo].strip()
            if texto and leer_fecha(texto) is None:
                return f"La {etiqueta} debe escribirse como día/mes/año (ejemplo: 25/10/2026)."
        return None

    @staticmethod
    def _preparar(valores: dict) -> tuple:
        """Fecha de ingreso vacía = hoy; último conteo vacío = fecha de ingreso."""
        ingreso = leer_fecha(valores["fecha_ingreso"]) or date.today()
        conteo = leer_fecha(valores["ultimo_conteo"]) or ingreso
        return (valores["codigo"].strip(), valores["producto"].strip(),
                valores["categoria"].strip(), valores["almacen"].strip(), ingreso, conteo)

    # ── Escritura ────────────────────────────────────────────
    def agregar(self, valores: dict) -> int:
        return self._ejecutar(
            "INSERT INTO inventario (codigo, producto, categoria, almacen, fecha_ingreso, ultimo_conteo) "
            "VALUES (%s, %s, %s, %s, %s, %s)", self._preparar(valores))

    def modificar(self, producto_id: int, valores: dict) -> None:
        self._ejecutar(
            "UPDATE inventario SET codigo = %s, producto = %s, categoria = %s, almacen = %s, "
            "fecha_ingreso = %s, ultimo_conteo = %s WHERE id = %s",
            (*self._preparar(valores), producto_id))

    def eliminar(self, producto_id: int) -> None:
        self._ejecutar("DELETE FROM inventario WHERE id = %s", (producto_id,))
