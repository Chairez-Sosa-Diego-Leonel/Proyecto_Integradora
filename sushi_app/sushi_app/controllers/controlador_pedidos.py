"""Controlador de pedidos: rollos -> datos del cliente -> venta -> ticket."""
from __future__ import annotations

from models.base import ErrorDeDatos
from models.cliente import ModeloCliente
from models.producto import ModeloProducto
from models.sesion import Sesion
from models.venta import ModeloVenta
from views.pantalla_datos_pedido import PantallaDatosPedido
from views.pantalla_menu import PantallaMenuPrincipal
from views.pantalla_pedidos import PantallaPedidos
from views.pantalla_ticket import PantallaTicket
from views.ventana_principal import VentanaPrincipal


class ControladorPedidos:
    def __init__(self, ventana: VentanaPrincipal, menu: PantallaMenuPrincipal,
                 pedidos: PantallaPedidos, datos: PantallaDatosPedido,
                 ticket: PantallaTicket, modelo_producto: ModeloProducto,
                 modelo_venta: ModeloVenta, sesion: Sesion) -> None:
        self._ventana = ventana
        self._menu = menu
        self._pedidos = pedidos
        self._datos = datos
        self._ticket = ticket
        self._productos = modelo_producto
        self._ventas = modelo_venta
        self._sesion = sesion
        self._precios: dict[int, object] = {}      # {producto_id: precio} del menú mostrado
        self._nombres: dict[int, str] = {}
        self._pedido: dict[int, int] = {}
        self._texto_ticket = ""                    # ticket de la última venta
        self._id_ticket = 0

        menu.pedidos_solicitado.connect(self.mostrar_pedidos)
        pedidos.pedido_cambiado.connect(self._al_cambiar_pedido)
        pedidos.ver_pedido_solicitado.connect(self._ver_pedido)
        pedidos.cancelar_solicitado.connect(self._cancelar)
        pedidos.continuar_solicitado.connect(self._continuar)
        datos.atras_solicitado.connect(lambda: ventana.ir_a(pedidos))
        datos.finalizado.connect(self._finalizar_venta)
        ticket.finalizado.connect(lambda: ventana.ir_a(menu))
        ticket.descarga_solicitada.connect(self._descargar_ticket)

    # ── Rollos ───────────────────────────────────────────────
    def mostrar_pedidos(self) -> None:
        try:
            rollos = self._productos.listar()
        except ErrorDeDatos as error:
            self._menu.advertir("Error de base de datos", str(error))
            return
        if not rollos:
            self._menu.informar("Sin rollos", "No hay productos registrados en el menú.")
            return
        self._precios = {r["id"]: r["precio"] for r in rollos}
        self._nombres = {r["id"]: r["nombre"] for r in rollos}
        self._pedidos.cargar_rollos([
            {"id": r["id"], "nombre": r["nombre"],
             "precio_texto": ModeloVenta.formato_dinero(r["precio"])}
            for r in rollos
        ])
        self._al_cambiar_pedido({})
        self._ventana.ir_a(self._pedidos)

    def _al_cambiar_pedido(self, pedido: dict) -> None:
        total = ModeloVenta.calcular_total(pedido, self._precios)
        self._pedidos.actualizar_carrito(sum(pedido.values()), ModeloVenta.formato_dinero(total))

    def _ver_pedido(self) -> None:
        pedido = self._pedidos.obtener_pedido()
        if not pedido:
            self._pedidos.informar("Pedido vacío", "Todavía no has agregado rollos.")
            return
        lineas = [
            f"  •  {cantidad} × {self._nombres[pid]}   "
            f"{ModeloVenta.formato_dinero(self._precios[pid] * cantidad)}"
            for pid, cantidad in pedido.items()
        ]
        total = ModeloVenta.formato_dinero(ModeloVenta.calcular_total(pedido, self._precios))
        self._pedidos.informar("Tu pedido", "\n".join(lineas) + f"\n\nTotal: {total}")

    def _cancelar(self) -> None:
        self._pedidos.reiniciar()
        self._pedido = {}
        self._ventana.ir_a(self._menu)

    def _continuar(self, pedido: dict) -> None:
        self._pedido = pedido
        self._datos.limpiar()
        self._ventana.ir_a(self._datos)

    # ── Datos del cliente -> venta -> ticket ─────────────────
    def _finalizar_venta(self, cliente: dict) -> None:
        error = ModeloCliente.validar(cliente)
        if error:
            self._datos.advertir("Datos incompletos", error)
            return
        try:
            venta_id = self._ventas.registrar(self._sesion.usuario["id"], cliente, self._pedido)
            texto_ticket = self._ventas.armar_ticket(venta_id)
        except ErrorDeDatos as error:
            self._datos.advertir("No se pudo registrar la venta", str(error))
            return
        self._texto_ticket, self._id_ticket = texto_ticket, venta_id
        self._ticket.mostrar_ticket(texto_ticket)
        self._pedidos.reiniciar()
        self._pedido = {}
        self._datos.limpiar()
        self._ventana.ir_a(self._ticket)

    def _descargar_ticket(self) -> None:
        """Guarda el ticket como archivo de texto donde elija el usuario."""
        if not self._texto_ticket:
            return
        ruta = self._ticket.pedir_ruta_guardado(f"ticket_{self._id_ticket:06d}.txt")
        if not ruta:
            return
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(self._texto_ticket)
        except OSError as error:
            self._ticket.advertir("No se pudo guardar el ticket", str(error))
            return
        self._ticket.informar("Ticket guardado", f"El ticket se guardó en:\n{ruta}")
