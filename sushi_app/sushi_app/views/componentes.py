"""Componentes reutilizables y pantalla base."""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from .iconos import icono
from .imagenes import pixmap_logo


class BotonPrimario(QPushButton):
    """Botón rojo en forma de píldora (ENTRAR, FINALIZAR, ACEPTAR...).
    Con chico=True se usa la versión pequeña (por ejemplo "Ver pedido")."""

    def __init__(self, texto: str, chico: bool = False, parent: QWidget | None = None,
                 grande: bool = False) -> None:
        super().__init__(texto, parent)
        self.setObjectName("botonChico" if chico else "botonGrande" if grande else "botonPrimario")
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class BotonCircular(QPushButton):
    """Botón rojo circular con un icono vectorial (regresar, etc.)."""

    def __init__(self, nombre_icono: str, tooltip: str = "", tamano: int = 42,
                 parent: QWidget | None = None, grande: bool = False) -> None:
        super().__init__(parent)
        lado_icono = 30 if grande else 22
        if grande:
            tamano = 60
        self.setObjectName("botonCircularGrande" if grande else "botonCircular")
        self.setIcon(icono(nombre_icono, "#FFFFFF", lado_icono))
        self.setIconSize(QSize(lado_icono, lado_icono))
        self.setFixedSize(tamano, tamano)
        self.setToolTip(tooltip)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class BotonAyuda(QPushButton):
    """Círculo rojo con "?" (esquina superior derecha de cada pantalla)."""

    def __init__(self, parent: QWidget | None = None, grande: bool = False) -> None:
        super().__init__("?", parent)
        self.setObjectName("botonAyudaGrande" if grande else "botonAyuda")
        self.setFixedSize(54 if grande else 38, 54 if grande else 38)
        self.setToolTip("Ayuda")
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class EtiquetaLogo(QLabel):
    """Logo del restaurante (imagen real si existe, marcador dibujado si no)."""

    def __init__(self, lado: int = 64, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setPixmap(pixmap_logo(lado))
        self.setFixedSize(lado, lado)


class Pildora(QFrame):
    """Píldora roja que agrupa varios botones con icono (− + ✎)."""

    def __init__(self, parent: QWidget | None = None, grande: bool = False) -> None:
        super().__init__(parent)
        self._grande = grande
        self.setObjectName("pildoraGrande" if grande else "pildora")
        self._disposicion = QHBoxLayout(self)
        self._disposicion.setContentsMargins(10, 4, 10, 4)
        self._disposicion.setSpacing(2)

    def agregar_boton(self, nombre_icono: str, tooltip: str = "") -> QPushButton:
        boton = QPushButton()
        lado = 30 if self._grande else 20
        boton.setObjectName("botonPildoraGrande" if self._grande else "botonPildora")
        boton.setIcon(icono(nombre_icono, "#FFFFFF", lado))
        boton.setIconSize(QSize(lado, lado))
        boton.setToolTip(tooltip)
        boton.setCursor(Qt.CursorShape.PointingHandCursor)
        self._disposicion.addWidget(boton)
        return boton


def confirmar(padre: QWidget, titulo: str, texto: str) -> bool:
    cuadro = QMessageBox(QMessageBox.Icon.Question, titulo, texto, parent=padre)
    si = cuadro.addButton("Sí", QMessageBox.ButtonRole.AcceptRole)
    cuadro.addButton("No", QMessageBox.ButtonRole.RejectRole)
    cuadro.exec()
    return cuadro.clickedButton() is si


class VistaFoto(QLabel):
    """Recuadro cuadrado que muestra la foto de un producto (o «Sin imagen»)."""

    def __init__(self, lado: int = 340, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._lado = lado
        self.setObjectName("vistaFoto")
        self.setFixedSize(lado, lado)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mostrar(None)

    def mostrar(self, ruta: str | None) -> None:
        foto = QPixmap(ruta) if ruta else QPixmap()
        if foto.isNull():
            self.setPixmap(QPixmap())
            self.setText("Sin imagen")
        else:
            self.setText("")
            self.setPixmap(foto.scaled(self._lado - 24, self._lado - 24,
                                       Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation))


def crear_titulo(texto: str, grande: bool = False) -> QLabel:
    etiqueta = QLabel(texto)
    etiqueta.setObjectName("tituloGrande" if grande else "tituloPantalla")
    etiqueta.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return etiqueta


class PantallaBase(QWidget):
    """Pantalla base: fondo crema y encabezado como en el mockup:
    logo + flecha a la izquierda, título al centro y "?" de ayuda a la derecha.

    Los controladores usan advertir() e informar() para mostrar mensajes sin
    tocar widgets de Qt directamente."""

    ANCHO_LATERAL = 170
    TEXTO_AYUDA = "Sin ayuda disponible para esta pantalla."

    atras_solicitado = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("pantalla")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.raiz = QVBoxLayout(self)
        self.raiz.setContentsMargins(28, 20, 28, 26)
        self.raiz.setSpacing(16)

    def agregar_encabezado(self, centro: QWidget | None = None, atras: bool = False,
                           tooltip_atras: str = "Regresar", ayuda: bool = True,
                           lado_logo: int = 64, grande: bool = False) -> None:
        """grande=True: encabezado más grande (inventario y ticket, pensado para 1920x1080)."""
        if grande:
            lado_logo = 96
        izquierda: list[QWidget] = [EtiquetaLogo(lado_logo)]
        if atras:
            self.boton_atras = BotonCircular("flecha", tooltip_atras, grande=grande)
            self.boton_atras.clicked.connect(self.atras_solicitado)
            izquierda.append(self.boton_atras)
        derecha: list[QWidget] = []
        if ayuda:
            self.boton_ayuda = BotonAyuda(grande=grande)
            self.boton_ayuda.clicked.connect(self._mostrar_ayuda)
            derecha.append(self.boton_ayuda)

        encabezado = QHBoxLayout()
        ancho = 280 if grande else self.ANCHO_LATERAL
        encabezado.addWidget(self._lateral(izquierda, Qt.AlignmentFlag.AlignLeft, ancho))
        if centro is not None:
            encabezado.addWidget(centro, 1, Qt.AlignmentFlag.AlignCenter)
        else:
            encabezado.addStretch(1)
        encabezado.addWidget(self._lateral(derecha, Qt.AlignmentFlag.AlignRight, ancho))
        self.raiz.addLayout(encabezado)

    @classmethod
    def _lateral(cls, widgets: list[QWidget], alineacion: Qt.AlignmentFlag,
                 ancho: int | None = None) -> QWidget:
        """Zona de ancho fijo: así el título del centro queda siempre centrado."""
        zona = QWidget()
        zona.setFixedWidth(ancho or cls.ANCHO_LATERAL)
        disposicion = QHBoxLayout(zona)
        disposicion.setContentsMargins(0, 0, 0, 0)
        disposicion.setSpacing(10)
        if alineacion == Qt.AlignmentFlag.AlignRight:
            disposicion.addStretch(1)
        for widget in widgets:
            disposicion.addWidget(widget, 0, Qt.AlignmentFlag.AlignVCenter)
        if alineacion == Qt.AlignmentFlag.AlignLeft:
            disposicion.addStretch(1)
        return zona

    # ── Mensajes ─────────────────────────────────────────────
    def advertir(self, titulo: str, texto: str) -> None:
        QMessageBox.warning(self, titulo, texto)

    def informar(self, titulo: str, texto: str) -> None:
        QMessageBox.information(self, titulo, texto)

    def _mostrar_ayuda(self) -> None:
        self.informar("Ayuda", self.TEXTO_AYUDA)
