"""Iconos vectoriales (SVG dibujados con trazo redondeado): nítidos a cualquier tamaño."""
from __future__ import annotations

from PyQt6.QtCore import QByteArray, Qt
from PyQt6.QtGui import QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

# Formas sobre una cuadrícula de 24 x 24 (solo trazo, sin relleno).
_FORMAS = {
    "flecha": '<path d="M20 12H5"/><path d="M11 5l-7 7 7 7"/>',
    "mas": '<path d="M12 5v14M5 12h14"/>',
    "menos": '<path d="M5 12h14"/>',
    "editar": ('<path d="M4 20l1.2-4.4L16.6 4.2a2.4 2.4 0 0 1 3.4 3.4L8.6 19z"/>'
               '<path d="M14.5 6.3l3.2 3.2"/>'),
    "papelera": ('<path d="M4 7h16"/><path d="M9 7V4.5h6V7"/>'
                 '<path d="M6.5 7l.9 12.5h9.2L17.5 7"/><path d="M10 11v5M14 11v5"/>'),
    "lista": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4 6h.01M4 12h.01M4 18h.01"/>',
    "tabla": ('<rect x="3.5" y="4.5" width="17" height="15" rx="2"/>'
              '<path d="M3.5 10h17M3.5 15h17M9.5 4.5v15"/>'),
    "buscar": '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    "cerrar": '<path d="M6 6l12 12M18 6L6 18"/>',
    "carrito": ('<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/>'
                '<path d="M3 4h2.5l2.2 11h11l1.8-8H6.3"/>'),
}


def pixmap_icono(nombre: str, color: str = "#FFFFFF", tamano: int = 22) -> QPixmap:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{color}" stroke-width="2.2" stroke-linecap="round" '
           f'stroke-linejoin="round">{_FORMAS[nombre]}</svg>')
    renderizador = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    lado = tamano * 2                                  # se dibuja al doble y Qt lo reduce suave
    pixmap = QPixmap(lado, lado)
    pixmap.fill(Qt.GlobalColor.transparent)
    pintor = QPainter(pixmap)
    renderizador.render(pintor)
    pintor.end()
    return pixmap


def icono(nombre: str, color: str = "#FFFFFF", tamano: int = 22) -> QIcon:
    return QIcon(pixmap_icono(nombre, color, tamano))
