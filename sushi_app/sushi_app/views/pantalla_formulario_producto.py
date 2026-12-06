"""Pantalla 7: formularios AGREGAR y MODIFICAR producto (mockups "agregar" y "modificar")."""
from __future__ import annotations

from datetime import date

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget,
)

from .componentes import BotonPrimario, PantallaBase, crear_titulo

CAMPOS = (              # (clave, etiqueta, texto de ejemplo)
    ("codigo", "Código", "Ej. SUS-011"),
    ("producto", "Producto", "Nombre del producto"),
    ("categoria", "Categoría", "Ej. Verduras"),
    ("almacen", "Almacén", "Ej. Bodega 1"),
    ("fecha_ingreso", "Fecha ingreso", "dd/mm/aaaa"),
    ("ultimo_conteo", "Últ. conteo", "dd/mm/aaaa"),
)


class PantallaFormularioProducto(PantallaBase):
    """Formulario base: etiquetas + campos de texto + CANCELAR / ACEPTAR."""

    TITULO = ""
    TEXTO_AYUDA = ("Escribe los datos del producto: el código y el nombre son obligatorios.\n\n"
                   "Las fechas van como día/mes/año (por ejemplo 25/10/2026). Si dejas el último "
                   "conteo vacío se usa la fecha de ingreso.")

    cancelado = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.agregar_encabezado(centro=crear_titulo(self.TITULO, grande=True), atras=True, grande=True)
        self.atras_solicitado.connect(self.cancelado)

        tarjeta = QFrame()
        tarjeta.setObjectName("tarjetaFormulario")
        tarjeta.setMinimumWidth(800)
        tarjeta.setMaximumWidth(1000)
        izquierda = QWidget()
        formulario = QFormLayout(izquierda)
        formulario.setContentsMargins(0, 0, 0, 0)
        formulario.setVerticalSpacing(18)
        formulario.setHorizontalSpacing(28)
        formulario.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        formulario.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        self.campos: dict[str, QLineEdit] = {}
        for clave, etiqueta, ejemplo in CAMPOS:
            texto = QLabel(etiqueta)
            texto.setObjectName("etiquetaCampo")
            campo = QLineEdit()
            campo.setPlaceholderText(ejemplo)
            formulario.addRow(texto, campo)
            self.campos[clave] = campo

        columnas = QHBoxLayout(tarjeta)
        columnas.setContentsMargins(48, 36, 48, 36)
        columnas.addWidget(izquierda, 1)

        claves = list(self.campos)
        for clave in claves[:-1]:                      # Enter pasa al siguiente campo
            self.campos[clave].returnPressed.connect(self.focusNextChild)
        self.campos[claves[-1]].returnPressed.connect(self._aceptar)

        boton_cancelar = BotonPrimario("CANCELAR", grande=True)
        boton_aceptar = BotonPrimario("ACEPTAR", grande=True)
        boton_cancelar.clicked.connect(self.cancelado)
        boton_aceptar.clicked.connect(self._aceptar)
        botones = QHBoxLayout()
        botones.setSpacing(48)
        botones.addStretch(1)
        botones.addWidget(boton_cancelar)
        botones.addWidget(boton_aceptar)
        botones.addStretch(1)

        self.raiz.addStretch(1)
        self.raiz.addWidget(tarjeta, 0, Qt.AlignmentFlag.AlignHCenter)
        self.raiz.addSpacing(6)
        self.raiz.addLayout(botones)
        self.raiz.addStretch(2)

    def valores(self) -> dict[str, str]:
        return {clave: campo.text().strip() for clave, campo in self.campos.items()}

    def limpiar(self) -> None:
        for campo in self.campos.values():
            campo.clear()
        self.campos["codigo"].setFocus()

    def _aceptar(self) -> None:
        raise NotImplementedError


class PantallaAgregarProducto(PantallaFormularioProducto):
    TITULO = "AGREGAR"
    aceptado = pyqtSignal(dict)                 # valores del formulario

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.limpiar()

    def limpiar(self) -> None:
        super().limpiar()
        hoy = date.today().strftime("%d/%m/%Y")
        self.campos["fecha_ingreso"].setText(hoy)
        self.campos["ultimo_conteo"].setText(hoy)

    def _aceptar(self) -> None:
        self.aceptado.emit(self.valores())


class PantallaModificarProducto(PantallaFormularioProducto):
    TITULO = "MODIFICAR"
    aceptado = pyqtSignal(int, dict)            # id del producto, valores nuevos

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._producto_id = 0

    def cargar_producto(self, producto_id: int, registro: dict) -> None:
        # Se recuerda el id: así se puede cambiar el código sin perder el producto.
        self._producto_id = producto_id
        for clave, campo in self.campos.items():
            campo.setText(str(registro.get(clave) or ""))
        self.campos["producto"].setFocus()

    def _aceptar(self) -> None:
        self.aceptado.emit(self._producto_id, self.valores())
