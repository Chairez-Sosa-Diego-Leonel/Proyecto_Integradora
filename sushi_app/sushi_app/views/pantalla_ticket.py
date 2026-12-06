"""Pantalla 5: ticket de la venta (mockup "ticket")."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QFontDatabase, QFontMetrics, QGuiApplication, QTextCursor
from PyQt6.QtWidgets import QFileDialog, QFrame, QHBoxLayout, QPlainTextEdit, QVBoxLayout, QWidget

from .componentes import BotonPrimario, PantallaBase


class PantallaTicket(PantallaBase):
    TEXTO_AYUDA = ("Este es el ticket de la venta que ya quedó registrada.\n\n"
                   "Pulsa DESCARGAR TICKET para guardarlo como archivo de texto, o FINALIZAR "
                   "(o la flecha) para volver al menú principal.")
    MARGEN = 32          # espacio entre el borde de la tarjeta y el texto

    finalizado = pyqtSignal()
    descarga_solicitada = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.agregar_encabezado(atras=True, tooltip_atras="Volver al menú", grande=True)
        self.atras_solicitado.connect(self.finalizado)

        self.tarjeta = QFrame()
        self.tarjeta.setObjectName("tarjetaTicket")
        self.tarjeta.setFixedSize(520, 700)
        self.texto = QPlainTextEdit()
        self.texto.setObjectName("textoTicket")
        self.texto.setReadOnly(True)
        self.texto.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        columna = QVBoxLayout(self.tarjeta)
        columna.setContentsMargins(self.MARGEN - 8, self.MARGEN - 8, self.MARGEN - 8, self.MARGEN - 8)
        columna.addWidget(self.texto)

        boton_descargar = BotonPrimario("DESCARGAR TICKET", grande=True)
        boton_descargar.clicked.connect(self.descarga_solicitada)
        boton_finalizar = BotonPrimario("FINALIZAR", grande=True)
        boton_finalizar.clicked.connect(self.finalizado)
        botones = QHBoxLayout()
        botones.setSpacing(48)
        botones.addStretch(1)
        botones.addWidget(boton_descargar)
        botones.addWidget(boton_finalizar)
        botones.addStretch(1)

        self.raiz.addWidget(self.tarjeta, 1, Qt.AlignmentFlag.AlignCenter)
        self.raiz.addLayout(botones)

    def mostrar_ticket(self, texto: str) -> None:
        """Muestra el ticket con la letra más grande con la que cabe completo en la pantalla."""
        lineas = texto.split("\n")
        # El ticket necesita fuente de ancho fijo para que las columnas queden alineadas.
        familia = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont).family()
        libre = self._alto_disponible()
        for px in range(30, 11, -1):
            fuente = QFont(familia)
            fuente.setPixelSize(px)
            medida = QFontMetrics(fuente)
            alto = medida.lineSpacing() * len(lineas) + 2 * self.MARGEN + 12
            if alto <= libre:
                break
        ancho = medida.horizontalAdvance("0") * max(len(l) for l in lineas) + 2 * self.MARGEN + 12
        self.tarjeta.setFixedSize(ancho, alto)
        self.texto.setStyleSheet(f"font-family: '{familia}'; font-size: {px}px;")
        self.texto.setPlainText(texto)
        self.texto.moveCursor(QTextCursor.MoveOperation.Start)

    def _alto_disponible(self) -> int:
        alto = self.height()
        if alto < 400:                       # la pantalla todavía no tiene su tamaño final
            alto = QGuiApplication.primaryScreen().availableGeometry().height()
        margenes = self.raiz.contentsMargins()
        # encabezado grande (96) + botones (60) + separaciones + holgura
        return alto - margenes.top() - margenes.bottom() - 96 - 60 - 2 * self.raiz.spacing() - 30

    def pedir_ruta_guardado(self, nombre_sugerido: str) -> str:
        """Ventana «Guardar como»; devuelve la ruta elegida o "" si se cancela."""
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar ticket", nombre_sugerido,
                                              "Archivo de texto (*.txt)")
        return ruta
