"""Pantalla 4: datos del cliente (mockup "Finalizar compra" / DATOS PEDIDO)."""
from __future__ import annotations

from PyQt6.QtCore import QRegularExpression, Qt, pyqtSignal
from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtWidgets import QFormLayout, QLabel, QLineEdit, QWidget

from .componentes import BotonPrimario, PantallaBase, crear_titulo


class PantallaDatosPedido(PantallaBase):
    TEXTO_AYUDA = ("Escribe el nombre, el apellido y el teléfono (10 dígitos) del cliente; "
                   "el correo es opcional.\n\nPulsa FINALIZAR para registrar la venta y "
                   "generar el ticket. Con la flecha regresas a los rollos sin perder el pedido.")

    finalizado = pyqtSignal(dict)       # {"nombre", "apellido", "telefono", "correo"}

    CAMPOS = (          # (clave, etiqueta, texto de ejemplo)
        ("nombre", "Nombre", "Nombre(s)"),
        ("apellido", "Apellido", "Apellido(s)"),
        ("telefono", "Teléfono", "10 dígitos"),
        ("correo", "Correo", "Opcional"),
    )

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.agregar_encabezado(centro=crear_titulo("DATOS PEDIDO"), atras=True)

        formulario = QWidget()
        formulario.setFixedWidth(520)
        disposicion = QFormLayout(formulario)
        disposicion.setContentsMargins(0, 0, 0, 0)
        disposicion.setVerticalSpacing(16)
        disposicion.setHorizontalSpacing(24)
        disposicion.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        disposicion.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        self.campos: dict[str, QLineEdit] = {}
        for clave, etiqueta, ejemplo in self.CAMPOS:
            texto = QLabel(etiqueta)
            texto.setObjectName("etiquetaCampo")
            campo = QLineEdit()
            campo.setPlaceholderText(ejemplo)
            disposicion.addRow(texto, campo)
            self.campos[clave] = campo
        self.campos["telefono"].setValidator(
            QRegularExpressionValidator(QRegularExpression(r"[0-9]{0,10}")))

        claves = list(self.campos)
        for clave in claves[:-1]:                      # Enter pasa al siguiente campo
            self.campos[clave].returnPressed.connect(self.focusNextChild)
        self.campos[claves[-1]].returnPressed.connect(self._finalizar)

        boton_finalizar = BotonPrimario("FINALIZAR")
        boton_finalizar.clicked.connect(self._finalizar)

        self.raiz.addStretch(1)
        self.raiz.addWidget(formulario, 0, Qt.AlignmentFlag.AlignHCenter)
        self.raiz.addSpacing(8)
        self.raiz.addWidget(boton_finalizar, 0, Qt.AlignmentFlag.AlignHCenter)
        self.raiz.addStretch(2)

    def limpiar(self) -> None:
        for campo in self.campos.values():
            campo.clear()
        self.campos["nombre"].setFocus()

    def obtener_datos(self) -> dict[str, str]:
        return {clave: campo.text().strip() for clave, campo in self.campos.items()}

    def _finalizar(self) -> None:
        self.finalizado.emit(self.obtener_datos())
