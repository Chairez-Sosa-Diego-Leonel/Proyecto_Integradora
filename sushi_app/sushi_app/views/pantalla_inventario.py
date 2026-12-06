"""Pantalla 6: tabla de inventario con buscador (mockup "Inventario")."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView, QHBoxLayout, QHeaderView, QLineEdit, QSizePolicy,
    QTableWidget, QTableWidgetItem, QWidget,
)

from .componentes import Pildora, PantallaBase, confirmar, crear_titulo
from .estilos import GRIS_TEXTO
from .iconos import icono

COLUMNAS = (            # (clave en los datos, encabezado)
    ("codigo", "Código"),
    ("producto", "Producto"),
    ("categoria", "Categoría"),
    ("almacen", "Almacén"),
    ("ultimo_conteo", "Últ. conteo"),
)


class PantallaInventario(PantallaBase):
    """La tabla es solo una vista: los datos viven en ModeloInventario y el
    controlador los carga con establecer_productos()."""

    TEXTO_AYUDA = ("Escribe en el buscador para filtrar por código, producto, categoría o almacén.\n\n"
                   "Selecciona una fila y usa − para eliminarla, + para agregar un producto "
                   "nuevo o el lápiz para modificar el seleccionado.")

    agregar_solicitado = pyqtSignal()
    editar_solicitado = pyqtSignal(int)         # id del producto seleccionado
    eliminar_solicitado = pyqtSignal(int)       # id del producto a eliminar
    busqueda_cambiada = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.campo_busqueda = QLineEdit()
        self.campo_busqueda.setObjectName("campoBusqueda")
        self.campo_busqueda.setPlaceholderText("Buscar producto...")
        self.campo_busqueda.setClearButtonEnabled(True)
        self.campo_busqueda.setFixedWidth(440)
        self.campo_busqueda.addAction(
            icono("buscar", GRIS_TEXTO, 26), QLineEdit.ActionPosition.LeadingPosition)
        self.campo_busqueda.textChanged.connect(self.busqueda_cambiada)

        centro = QWidget()
        centro.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        fila_centro = QHBoxLayout(centro)
        fila_centro.setContentsMargins(0, 0, 0, 0)
        fila_centro.addStretch(1)
        fila_centro.addWidget(crear_titulo("INVENTARIO", grande=True))
        fila_centro.addStretch(1)
        fila_centro.addSpacing(36)
        fila_centro.addWidget(self.campo_busqueda)
        self.agregar_encabezado(centro=centro, atras=True, grande=True)

        self.tabla = QTableWidget(0, len(COLUMNAS))
        self.tabla.setHorizontalHeaderLabels([titulo for _, titulo in COLUMNAS])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.verticalHeader().setDefaultSectionSize(60)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.raiz.addWidget(self.tabla, 1)

        pildora = Pildora(grande=True)
        boton_eliminar = pildora.agregar_boton("menos", "Eliminar el producto seleccionado")
        boton_agregar = pildora.agregar_boton("mas", "Agregar producto")
        boton_editar = pildora.agregar_boton("editar", "Modificar el producto seleccionado")
        boton_eliminar.clicked.connect(self._eliminar_seleccionado)
        boton_agregar.clicked.connect(self.agregar_solicitado)
        boton_editar.clicked.connect(self._editar_seleccionado)
        self.raiz.addWidget(pildora, 0, Qt.AlignmentFlag.AlignHCenter)

    # ── API pública (la usa ControladorInventario) ───────────
    def establecer_productos(self, filas: list[dict]) -> None:
        """Reemplaza todo el contenido de la tabla. Cada fila trae su "id"."""
        self.tabla.setRowCount(0)
        for datos in filas:
            numero = self.tabla.rowCount()
            self.tabla.insertRow(numero)
            for columna, (clave, _) in enumerate(COLUMNAS):
                celda = QTableWidgetItem(str(datos[clave] or ""))
                celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if columna == 0:
                    celda.setData(Qt.ItemDataRole.UserRole, datos["id"])
                self.tabla.setItem(numero, columna, celda)

    def texto_busqueda(self) -> str:
        return self.campo_busqueda.text()

    # Acciones que también usa la barra de menú
    def pedir_agregar(self) -> None:
        self.agregar_solicitado.emit()

    def pedir_editar(self) -> None:
        self._editar_seleccionado()

    def pedir_eliminar(self) -> None:
        self._eliminar_seleccionado()

    # ── Acciones internas ────────────────────────────────────
    def _fila_seleccionada(self) -> int:
        filas = self.tabla.selectionModel().selectedRows()
        return filas[0].row() if filas else -1

    def _id_de(self, fila: int) -> int:
        return self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)

    def _editar_seleccionado(self) -> None:
        fila = self._fila_seleccionada()
        if fila < 0:
            self.informar("Selecciona un producto",
                          "Toca una fila de la tabla para modificar ese producto.")
            return
        self.editar_solicitado.emit(self._id_de(fila))

    def _eliminar_seleccionado(self) -> None:
        fila = self._fila_seleccionada()
        if fila < 0:
            self.informar("Selecciona un producto",
                          "Toca una fila de la tabla para eliminar ese producto.")
            return
        nombre = self.tabla.item(fila, 1).text()
        if confirmar(self, "Eliminar producto", f"¿Eliminar «{nombre}» del inventario?"):
            self.eliminar_solicitado.emit(self._id_de(fila))
