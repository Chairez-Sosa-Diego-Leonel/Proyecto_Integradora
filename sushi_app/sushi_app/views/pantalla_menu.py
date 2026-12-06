"""Pantalla 2: menú principal (mockup "Menú principal")."""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from .componentes import PantallaBase, confirmar
from .estilos import ROJO
from .iconos import pixmap_icono
from .imagenes import pixmap_costal, pixmap_platillo


class TarjetaMenu(QPushButton):
    """Tarjeta grande y clicable: icono + título, subtítulo e imagen."""

    TAMANO_IMAGEN = QSize(300, 190)

    def __init__(self, titulo: str, subtitulo: str, nombre_icono: str,
                 imagen: QPixmap, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("tarjetaMenu")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        icono = QLabel()
        icono.setPixmap(pixmap_icono(nombre_icono, ROJO, 30))
        etiqueta_titulo = QLabel(titulo)
        etiqueta_titulo.setObjectName("tarjetaTitulo")
        etiqueta_subtitulo = QLabel(subtitulo)
        etiqueta_subtitulo.setObjectName("tarjetaSubtitulo")
        etiqueta_subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        etiqueta_imagen = QLabel()
        etiqueta_imagen.setPixmap(imagen)
        etiqueta_imagen.setFixedSize(self.TAMANO_IMAGEN)
        etiqueta_imagen.setAlignment(Qt.AlignmentFlag.AlignCenter)

        fila_titulo = QHBoxLayout()
        fila_titulo.setSpacing(10)
        fila_titulo.addStretch(1)
        fila_titulo.addWidget(icono)
        fila_titulo.addWidget(etiqueta_titulo)
        fila_titulo.addStretch(1)

        columna = QVBoxLayout(self)
        columna.setContentsMargins(20, 18, 20, 18)
        columna.setSpacing(4)
        columna.addLayout(fila_titulo)
        columna.addWidget(etiqueta_subtitulo)
        columna.addSpacing(10)
        columna.addWidget(etiqueta_imagen, 0, Qt.AlignmentFlag.AlignHCenter)

        # Los clics deben llegar a la tarjeta, no a las etiquetas de adentro.
        for hijo in (icono, etiqueta_titulo, etiqueta_subtitulo, etiqueta_imagen):
            hijo.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    # QPushButton ignora su layout al calcular el tamaño: se usa el del layout.
    def sizeHint(self) -> QSize:
        return self.layout().sizeHint()

    def minimumSizeHint(self) -> QSize:
        return self.layout().minimumSize()


class PantallaMenuPrincipal(PantallaBase):
    TEXTO_AYUDA = ("Elige PEDIDOS para registrar una venta de rollos o INVENTARIO para "
                   "ver y editar las existencias.\n\nCon la flecha de arriba cierras tu sesión.")

    pedidos_solicitado = pyqtSignal()
    inventario_solicitado = pyqtSignal()
    cierre_sesion_solicitado = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        titulo = QLabel("ご注文")
        titulo.setObjectName("tituloPildora")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.agregar_encabezado(centro=titulo, atras=True, tooltip_atras="Cerrar sesión")
        self.atras_solicitado.connect(self._pedir_cierre_sesion)

        tarjeta_pedidos = TarjetaMenu("PEDIDOS", "Hacer un pedido", "lista", pixmap_platillo(
            TarjetaMenu.TAMANO_IMAGEN))
        self.tarjeta_inventario = tarjeta_inventario = TarjetaMenu("INVENTARIO", "Ver y editar existencias", "tabla",
                                         pixmap_costal(QSize(150, 190)))
        tarjeta_pedidos.clicked.connect(self.pedidos_solicitado)
        tarjeta_inventario.clicked.connect(self.inventario_solicitado)

        tarjetas = QHBoxLayout()
        tarjetas.setSpacing(36)
        tarjetas.addStretch(1)
        tarjetas.addWidget(tarjeta_pedidos)
        tarjetas.addWidget(tarjeta_inventario)
        tarjetas.addStretch(1)

        self.raiz.addStretch(1)
        self.raiz.addLayout(tarjetas)
        self.raiz.addStretch(2)

    def establecer_admin(self, es_admin: bool) -> None:
        """El inventario solo lo ve el administrador."""
        self.tarjeta_inventario.setVisible(es_admin)

    def _pedir_cierre_sesion(self) -> None:
        if confirmar(self, "Cerrar sesión", "¿Quieres cerrar tu sesión?"):
            self.cierre_sesion_solicitado.emit()
