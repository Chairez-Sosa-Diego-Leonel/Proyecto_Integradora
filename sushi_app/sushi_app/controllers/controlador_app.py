"""Controlador principal: crea modelos, vistas y controladores y los conecta."""
from __future__ import annotations

from conexion import CARGAR_DATOS_DE_EJEMPLO
from models.cliente import ModeloCliente
from models.inventario import ModeloInventario
from models.producto import ModeloProducto
from models.sesion import Sesion
from models.usuario import ModeloUsuario
from models.venta import ModeloVenta
from views.pantalla_datos_pedido import PantallaDatosPedido
from views.pantalla_formulario_producto import PantallaAgregarProducto, PantallaModificarProducto
from views.pantalla_inicio_sesion import PantallaInicioSesion
from views.pantalla_inventario import PantallaInventario
from views.pantalla_menu import PantallaMenuPrincipal
from views.pantalla_pedidos import PantallaPedidos
from views.pantalla_ticket import PantallaTicket
from views.ventana_principal import VentanaPrincipal

from .controlador_autenticacion import ControladorAutenticacion
from .controlador_inventario import ControladorInventario
from .controlador_pedidos import ControladorPedidos


class ControladorApp:
    def __init__(self, conexion) -> None:
        # Modelos (el orden importa: ventas depende de usuarios, clientes y productos)
        usuarios = ModeloUsuario(conexion)
        ModeloCliente(conexion)
        productos = ModeloProducto(conexion)
        inventario = ModeloInventario(conexion)
        ventas = ModeloVenta(conexion)
        if CARGAR_DATOS_DE_EJEMPLO:
            usuarios.sembrar_ejemplos()
            productos.sembrar_ejemplos()
            inventario.sembrar_ejemplos()
        sesion = Sesion()

        # Vistas
        self.ventana = VentanaPrincipal()
        inicio_sesion = PantallaInicioSesion()
        menu = PantallaMenuPrincipal()
        pedidos = PantallaPedidos()
        datos_pedido = PantallaDatosPedido()
        ticket = PantallaTicket()
        pantalla_inventario = PantallaInventario()
        agregar = PantallaAgregarProducto()
        modificar = PantallaModificarProducto()
        for pantalla in (inicio_sesion, menu, pedidos, datos_pedido, ticket,
                         pantalla_inventario, agregar, modificar):
            self.ventana.agregar_pantalla(pantalla)

        # Controladores (cada uno conecta las señales de sus pantallas)
        self.autenticacion = ControladorAutenticacion(
            self.ventana, inicio_sesion, menu, usuarios, sesion)
        self.pedidos = ControladorPedidos(
            self.ventana, menu, pedidos, datos_pedido, ticket, productos, ventas, sesion)
        self.inventario = ControladorInventario(
            self.ventana, menu, pantalla_inventario, agregar, modificar, inventario, sesion)
        self.inventario.crear_menu(self.autenticacion.cerrar_sesion)

    def iniciar(self) -> None:
        self.autenticacion.iniciar()
        self.ventana.showMaximized()          # pensada para una pantalla de 1920x1080
