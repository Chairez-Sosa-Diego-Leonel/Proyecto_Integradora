"""Pantalla 1: inicio de sesión (mockup "Inicio de sesión")."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QLabel, QLineEdit, QVBoxLayout, QWidget

from .componentes import BotonPrimario, PantallaBase


class PantallaInicioSesion(PantallaBase):
    """Solo captura usuario y contraseña; el controlador decide si son válidos."""

    TEXTO_AYUDA = "Escribe tu usuario y tu contraseña; después pulsa Entrar."

    inicio_sesion_solicitado = pyqtSignal(str, str)       # usuario, contraseña

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.agregar_encabezado()

        titulo = QLabel("Bienvenido")
        titulo.setObjectName("tituloBienvenida")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitulo = QLabel("ようこそ")
        subtitulo.setObjectName("subtituloBienvenida")
        subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.campo_usuario = QLineEdit()
        self.campo_usuario.setPlaceholderText("Ej. cajero01")
        self.campo_contrasena = QLineEdit()
        self.campo_contrasena.setPlaceholderText("Escribe tu contraseña")
        self.campo_contrasena.setEchoMode(QLineEdit.EchoMode.Password)
        for campo in (self.campo_usuario, self.campo_contrasena):
            campo.returnPressed.connect(self._intentar_inicio_sesion)
            campo.textChanged.connect(self.ocultar_error)

        self.mensaje_error = QLabel()
        self.mensaje_error.setObjectName("mensajeError")
        self.mensaje_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mensaje_error.setWordWrap(True)
        self.mensaje_error.hide()

        boton_entrar = BotonPrimario("Entrar")
        boton_entrar.clicked.connect(self._intentar_inicio_sesion)

        formulario = QWidget()
        formulario.setFixedWidth(380)
        columna = QVBoxLayout(formulario)
        columna.setContentsMargins(0, 0, 0, 0)
        columna.setSpacing(6)
        columna.addWidget(self._etiqueta("Usuario"))
        columna.addWidget(self.campo_usuario)
        columna.addSpacing(8)
        columna.addWidget(self._etiqueta("Contraseña"))
        columna.addWidget(self.campo_contrasena)
        columna.addSpacing(4)
        columna.addWidget(self.mensaje_error)

        ayuda = QLabel(f"?  Ayuda: {self.TEXTO_AYUDA[0].lower()}{self.TEXTO_AYUDA[1:]}")
        ayuda.setObjectName("textoAyuda")
        ayuda.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.raiz.addStretch(1)
        self.raiz.addWidget(titulo)
        self.raiz.addWidget(subtitulo)
        self.raiz.addSpacing(14)
        self.raiz.addWidget(formulario, 0, Qt.AlignmentFlag.AlignHCenter)
        self.raiz.addSpacing(6)
        self.raiz.addWidget(boton_entrar, 0, Qt.AlignmentFlag.AlignHCenter)
        self.raiz.addStretch(2)
        self.raiz.addWidget(ayuda)

    @staticmethod
    def _etiqueta(texto: str) -> QLabel:
        etiqueta = QLabel(texto)
        etiqueta.setObjectName("etiquetaCampo")
        return etiqueta

    # ── API pública (la usa ControladorAutenticacion) ────────
    def limpiar(self) -> None:
        self.campo_usuario.clear()
        self.campo_contrasena.clear()
        self.ocultar_error()
        self.campo_usuario.setFocus()

    def limpiar_contrasena(self) -> None:
        # Sin señales: si no, borrar el texto ocultaría de inmediato el mensaje de error.
        self.campo_contrasena.blockSignals(True)
        self.campo_contrasena.clear()
        self.campo_contrasena.blockSignals(False)
        self.campo_contrasena.setFocus()

    def mostrar_error(self, texto: str) -> None:
        self.mensaje_error.setText(texto)
        self.mensaje_error.show()

    def ocultar_error(self) -> None:
        self.mensaje_error.hide()

    def _intentar_inicio_sesion(self) -> None:
        self.inicio_sesion_solicitado.emit(
            self.campo_usuario.text().strip(), self.campo_contrasena.text())
