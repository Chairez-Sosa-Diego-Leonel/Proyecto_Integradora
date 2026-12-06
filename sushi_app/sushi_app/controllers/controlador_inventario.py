"""Controlador de inventario: conecta la tabla y los formularios con ModeloInventario."""
from __future__ import annotations

from PyQt6.QtGui import QAction

from models.base import ErrorDeDatos
from models.inventario import ModeloInventario
from models.sesion import Sesion
from views.componentes import confirmar
from views.pantalla_formulario_producto import PantallaAgregarProducto, PantallaModificarProducto
from views.pantalla_inventario import PantallaInventario
from views.pantalla_menu import PantallaMenuPrincipal
from views.ventana_principal import VentanaPrincipal


class ControladorInventario:
    def __init__(self, ventana: VentanaPrincipal, menu: PantallaMenuPrincipal,
                 inventario: PantallaInventario, agregar: PantallaAgregarProducto,
                 modificar: PantallaModificarProducto, modelo: ModeloInventario, sesion: Sesion) -> None:
        self._ventana = ventana
        self._menu = menu
        self._inventario = inventario
        self._agregar = agregar
        self._modificar = modificar
        self._modelo = modelo
        self._sesion = sesion

        menu.inventario_solicitado.connect(self.mostrar_inventario)
        inventario.atras_solicitado.connect(lambda: ventana.ir_a(menu))
        inventario.busqueda_cambiada.connect(lambda _texto: self.refrescar())
        inventario.agregar_solicitado.connect(self._abrir_agregar)
        inventario.editar_solicitado.connect(self._abrir_modificar)
        inventario.eliminar_solicitado.connect(self._eliminar)
        ventana.mostrar_menu_en(inventario)

        agregar.cancelado.connect(self._volver_al_inventario)
        agregar.aceptado.connect(self._al_agregar)
        modificar.cancelado.connect(self._volver_al_inventario)
        modificar.aceptado.connect(self._al_modificar)

    # ── Barra de menú (solo visible en la pantalla de inventario) ──
    def crear_menu(self, cerrar_sesion) -> None:
        barra = self._ventana.menuBar()

        def accion(menu, texto, funcion, atajo=None):
            a = QAction(texto, self._ventana)
            a.triggered.connect(lambda _checked=False: funcion())
            if atajo:
                a.setShortcut(atajo)
            menu.addAction(a)

        archivo = barra.addMenu("Archivo")
        accion(archivo, "Volver al menú principal", lambda: self._ventana.ir_a(self._menu))
        archivo.addSeparator()
        accion(archivo, "Cerrar sesión", lambda: confirmar(self._inventario, "Cerrar sesión",
                                                           "¿Quieres cerrar tu sesión?") and cerrar_sesion())
        inventario = barra.addMenu("Inventario")
        accion(inventario, "Agregar producto", self._inventario.pedir_agregar, "Ctrl+N")
        accion(inventario, "Modificar seleccionado", self._inventario.pedir_editar, "Ctrl+E")
        accion(inventario, "Eliminar seleccionado", self._inventario.pedir_eliminar, "Del")
        inventario.addSeparator()
        accion(inventario, "Actualizar lista", self.refrescar, "F5")
        ayuda = barra.addMenu("Ayuda")
        accion(ayuda, "Cómo usar el inventario",
               lambda: self._inventario.informar("Ayuda", self._inventario.TEXTO_AYUDA))

    # ── Navegación ───────────────────────────────────────────
    def refrescar(self) -> bool:
        """Recarga la tabla respetando el texto del buscador. False si falla la base."""
        try:
            filas = self._modelo.listar(self._inventario.texto_busqueda())
        except ErrorDeDatos as error:
            self._inventario.advertir("Error de base de datos", str(error))
            return False
        self._inventario.establecer_productos(filas)
        return True

    def mostrar_inventario(self) -> None:
        if not self._sesion.es_admin:           # solo el administrador entra al inventario
            self._menu.advertir("Acceso restringido", "Solo el administrador puede entrar al inventario.")
            return
        if self.refrescar():
            self._ventana.ir_a(self._inventario)

    def _volver_al_inventario(self) -> None:
        self.refrescar()
        self._ventana.ir_a(self._inventario)

    def _abrir_agregar(self) -> None:
        self._agregar.limpiar()
        self._ventana.ir_a(self._agregar)

    def _abrir_modificar(self, producto_id: int) -> None:
        try:
            registro = self._modelo.obtener(producto_id)
        except ErrorDeDatos as error:
            self._inventario.advertir("Error de base de datos", str(error))
            return
        if registro is None:
            self._inventario.informar("Producto no encontrado",
                                      "Ese producto ya no existe; se actualizará la lista.")
            self.refrescar()
            return
        self._modificar.cargar_producto(producto_id, registro)
        self._ventana.ir_a(self._modificar)

    # ── Acciones ─────────────────────────────────────────────
    def _al_agregar(self, valores: dict) -> None:
        error = self._modelo.validar(valores)
        try:
            if error is None and self._modelo.existe_codigo(valores["codigo"]):
                error = (f"Ya existe un producto con el código {valores['codigo']}. "
                         "Usa un código distinto.")
            if error:
                self._agregar.advertir("Revisa los datos", error)
                return
            if not confirmar(self._agregar, "Agregar producto",
                             f"¿Agregar «{valores['producto'].strip()}» "
                             f"(código {valores['codigo'].strip()}) al inventario?"):
                return
            self._modelo.agregar(valores)
        except ErrorDeDatos as excepcion:
            self._agregar.advertir("No se pudo guardar", str(excepcion))
            return
        self._volver_al_inventario()

    def _al_modificar(self, producto_id: int, valores: dict) -> None:
        error = self._modelo.validar(valores)
        try:
            if error is None and self._modelo.existe_codigo(valores["codigo"], ignorar_id=producto_id):
                error = (f"Ya existe otro producto con el código {valores['codigo']}. "
                         "Usa un código distinto.")
            if error:
                self._modificar.advertir("Revisa los datos", error)
                return
            if not confirmar(self._modificar, "Modificar producto",
                             f"¿Guardar los cambios de «{valores['producto'].strip()}» "
                             f"(código {valores['codigo'].strip()})?"):
                return
            self._modelo.modificar(producto_id, valores)
        except ErrorDeDatos as excepcion:
            self._modificar.advertir("No se pudo guardar", str(excepcion))
            return
        self._volver_al_inventario()

    def _eliminar(self, producto_id: int) -> None:
        try:
            self._modelo.eliminar(producto_id)
        except ErrorDeDatos as error:
            self._inventario.advertir("No se pudo eliminar", str(error))
            return
        self.refrescar()
