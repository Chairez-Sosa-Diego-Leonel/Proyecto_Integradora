"""Modelo de ventas: tablas `ventas` y `detalle_venta`, y el ticket impreso.

ventas        (id, fecha, cliente_id, usuario_id, total)
detalle_venta (id, venta_id, producto_id, cantidad, precio)   <- precio unitario
"""
from __future__ import annotations

import textwrap
from decimal import Decimal

from mysql.connector import Error as ErrorMySQL

from .base import ErrorDeDatos, ModeloBase
from .cliente import ModeloCliente


class ModeloVenta(ModeloBase):
    NOMBRE_NEGOCIO = "CHIE-SUSHI"
    DIRECCION_NEGOCIO = "Calle Valle Florido 103, Durango"
    ANCHO_TICKET = 36

    def __init__(self, conexion) -> None:
        super().__init__(conexion)
        # Requiere que ya existan usuarios, clientes y productos.
        self._ejecutar(
            """CREATE TABLE IF NOT EXISTS ventas (
                   id         INT           NOT NULL AUTO_INCREMENT PRIMARY KEY,
                   fecha      DATETIME      NOT NULL,
                   cliente_id INT           NOT NULL,
                   usuario_id INT           NOT NULL,
                   total      DECIMAL(10,2) NOT NULL,
                   CONSTRAINT fk_ventas_cliente FOREIGN KEY (cliente_id) REFERENCES clientes (id),
                   CONSTRAINT fk_ventas_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
        )
        self._ejecutar(
            """CREATE TABLE IF NOT EXISTS detalle_venta (
                   id          INT           NOT NULL AUTO_INCREMENT PRIMARY KEY,
                   venta_id    INT           NOT NULL,
                   producto_id INT           NOT NULL,
                   cantidad    INT           NOT NULL,
                   precio      DECIMAL(10,2) NOT NULL,
                   CONSTRAINT fk_detalle_venta FOREIGN KEY (venta_id) REFERENCES ventas (id)
                       ON DELETE CASCADE,
                   CONSTRAINT fk_detalle_producto FOREIGN KEY (producto_id) REFERENCES productos (id)
               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
        )

    # ── Cálculos ─────────────────────────────────────────────
    @staticmethod
    def calcular_total(pedido: dict[int, int], precios: dict[int, Decimal]) -> Decimal:
        """pedido = {producto_id: cantidad}; precios = {producto_id: precio unitario}."""
        return sum((precios[pid] * cantidad for pid, cantidad in pedido.items()), Decimal("0"))

    @staticmethod
    def formato_dinero(valor) -> str:
        return f"${Decimal(valor):,.2f}"

    # ── Registrar la venta (todo o nada) ─────────────────────
    def registrar(self, usuario_id: int, cliente: dict, pedido: dict[int, int]) -> int:
        """Guarda cliente, venta y detalle en una sola transacción. Devuelve el id de la venta.
        Los precios se leen de la base de datos en el momento de la venta."""
        if not pedido:
            raise ErrorDeDatos("El pedido está vacío.")
        self._asegurar_conexion()
        cursor = self._cx.cursor(dictionary=True)
        try:
            self._cx.start_transaction()
            ids = tuple(pedido)
            marcadores = ", ".join(["%s"] * len(ids))
            cursor.execute(f"SELECT id, precio FROM productos WHERE id IN ({marcadores})", ids)
            precios = {fila["id"]: fila["precio"] for fila in cursor.fetchall()}
            if len(precios) != len(ids):
                raise ErrorDeDatos("Alguno de los rollos del pedido ya no existe en el menú.")

            cliente_id = ModeloCliente.guardar_en(cursor, cliente)
            total = self.calcular_total(pedido, precios)
            cursor.execute(
                "INSERT INTO ventas (fecha, cliente_id, usuario_id, total) VALUES (NOW(), %s, %s, %s)",
                (cliente_id, usuario_id, total),
            )
            venta_id = cursor.lastrowid
            cursor.executemany(
                "INSERT INTO detalle_venta (venta_id, producto_id, cantidad, precio) "
                "VALUES (%s, %s, %s, %s)",
                [(venta_id, pid, cantidad, precios[pid]) for pid, cantidad in pedido.items()],
            )
            self._cx.commit()
            return venta_id
        except ErrorMySQL as error:
            self._deshacer()
            raise ErrorDeDatos(f"No se pudo registrar la venta.\n{error}") from error
        except ErrorDeDatos:
            self._deshacer()
            raise
        finally:
            cursor.close()

    def _deshacer(self) -> None:
        try:
            self._cx.rollback()
        except ErrorMySQL:
            pass

    # ── Ticket ───────────────────────────────────────────────
    def armar_ticket(self, venta_id: int) -> str:
        venta = self._consultar_uno(
            """SELECT v.id, v.fecha, v.total, u.nombre AS atendio,
                      c.nombre, c.apellido, c.telefono
               FROM ventas v
               JOIN usuarios u ON u.id = v.usuario_id
               JOIN clientes c ON c.id = v.cliente_id
               WHERE v.id = %s""", (venta_id,))
        if venta is None:
            raise ErrorDeDatos(f"No se encontró la venta #{venta_id}.")
        detalle = self._consultar(
            """SELECT d.cantidad, p.nombre, d.precio
               FROM detalle_venta d JOIN productos p ON p.id = d.producto_id
               WHERE d.venta_id = %s ORDER BY d.id""", (venta_id,))

        ancho = self.ANCHO_TICKET
        doble, simple = "=" * ancho, "-" * ancho
        ancho_desc = ancho - 4 - 1 - 1 - 10
        lineas = [
            doble,
            f"=== {self.NOMBRE_NEGOCIO} ===".center(ancho).rstrip(),
            self.DIRECCION_NEGOCIO.center(ancho).rstrip(),
            doble,
            f"Fecha: {venta['fecha']:%d/%m/%Y}   Hora: {venta['fecha']:%H:%M}",
            f"Ticket: #{venta['id']:06d}",
            f"Atendió: {venta['atendio']}",
            f"Cliente: {venta['nombre']} {venta['apellido']}",
            f"Teléfono: {venta['telefono']}",
            simple,
            f"{'CANT':<4} {'DESCRIPCIÓN':<{ancho_desc}} {'IMPORTE':>10}",
            simple,
        ]
        for fila in detalle:
            importe = self.formato_dinero(fila["cantidad"] * fila["precio"])
            partes = textwrap.wrap(fila["nombre"], ancho_desc) or [""]
            lineas.append(f"{fila['cantidad']:<4} {partes[0]:<{ancho_desc}} {importe:>10}")
            lineas.extend(f"{'':<4} {parte}" for parte in partes[1:])
        total = self.formato_dinero(venta["total"])
        lineas += [
            simple,
            f"{'TOTAL A COBRAR:':<{ancho - len(total)}}{total}",
            doble,
            "¡Gracias por tu preferencia!".center(ancho).rstrip(),
            doble,
        ]
        return "\n".join(lineas)
