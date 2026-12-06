"""Imágenes de la interfaz: tus archivos reales si existen, marcadores dibujados si no.

Copia tus imágenes (png, jpg, jpeg o webp) a la carpeta "assets" o "imagenes",
junto a main.py, con estos nombres:

    logo                                    logotipo (esquina de cada pantalla)
    menu_pedidos   (o platillo_sushi)       imagen de la tarjeta PEDIDOS
    menu_inventario (o costal_arroz)        imagen de la tarjeta INVENTARIO
    rollo_1, rollo_2, ...                   foto de cada rollo; el número es el
                                            id del rollo en la tabla `productos`

Si un archivo no existe se dibuja un marcador de posición, así que la
aplicación siempre se ve completa.
"""
from __future__ import annotations

import math
from pathlib import Path

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPixmap

from .estilos import ROJO, TINTA

CARPETA_BASE = Path(__file__).resolve().parent.parent
CARPETAS_IMAGENES = (CARPETA_BASE / "assets", CARPETA_BASE / "imagenes")
EXTENSIONES = (".png", ".jpg", ".jpeg", ".webp")


def _buscar_imagen(nombres: str | tuple[str, ...], tamano: QSize) -> QPixmap | None:
    """Busca la primera imagen existente entre los nombres dados y la ajusta al tamaño."""
    if isinstance(nombres, str):
        nombres = (nombres,)
    for nombre in nombres:
        for carpeta in CARPETAS_IMAGENES:
            for extension in EXTENSIONES:
                ruta = carpeta / f"{nombre}{extension}"
                if ruta.is_file():
                    pixmap = QPixmap(str(ruta))
                    if not pixmap.isNull():
                        return pixmap.scaled(
                            tamano,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation,
                        )
    return None


def _lienzo(tamano: QSize) -> tuple[QPixmap, QPainter]:
    pixmap = QPixmap(tamano)
    pixmap.fill(Qt.GlobalColor.transparent)
    pintor = QPainter(pixmap)
    pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
    pintor.setPen(Qt.PenStyle.NoPen)
    return pixmap, pintor


RELLENOS = ["#F4845F", "#8BBF5A", "#E8695B", "#C2403D", "#F2B33D", "#7CC47F", "#F7A8B8"]


def _dibujar_pieza(p: QPainter, cx: float, cy: float, radio: float, relleno: str) -> None:
    """Una pieza de sushi vista de frente: alga, arroz y relleno."""
    p.setBrush(QColor("#1F2A22"))
    p.drawEllipse(QPointF(cx, cy), radio, radio)
    p.setBrush(QColor("#FFFDF7"))
    p.drawEllipse(QPointF(cx, cy), radio * 0.80, radio * 0.80)
    p.setBrush(QColor(relleno))
    p.drawEllipse(QPointF(cx, cy), radio * 0.38, radio * 0.38)


def pixmap_logo(lado: int = 64) -> QPixmap:
    tamano = QSize(lado, lado)
    imagen = _buscar_imagen("logo", tamano)
    if imagen:
        return imagen
    pixmap, p = _lienzo(tamano)
    cx, cy = lado / 2, lado * 0.58
    radio = lado * 0.30
    p.setBrush(QColor(ROJO))                                   # sol rojo
    p.drawEllipse(QPointF(cx, cy), radio, radio)

    fuente = QFont()
    fuente.setBold(True)
    fuente.setPixelSize(max(int(lado * 0.36), 8))              # kanji 智
    p.setFont(fuente)
    p.setPen(QColor(TINTA))
    p.drawText(QRectF(cx - radio, cy - radio, radio * 2, radio * 2),
               Qt.AlignmentFlag.AlignCenter, "智")

    fuente.setPixelSize(max(int(lado * 0.13), 6))              # "CHIE SUSHI" en arco
    p.setFont(fuente)
    metricas = QFontMetricsF(fuente)
    texto, radio_arco = "CHIE SUSHI", lado * 0.40
    anchos = [metricas.horizontalAdvance(letra) for letra in texto]
    angulo = -sum(anchos) / (2 * radio_arco)                   # radianes, centrado arriba
    p.save()
    p.translate(cx, cy)
    for letra, ancho in zip(texto, anchos):
        medio = angulo + ancho / (2 * radio_arco)
        p.save()
        p.rotate(math.degrees(medio))
        p.drawText(QPointF(-ancho / 2, -radio_arco), letra)
        p.restore()
        angulo += ancho / radio_arco
    p.restore()
    p.end()
    return pixmap


def pixmap_rollo(rollo_id: int, tamano: QSize = QSize(170, 78)) -> QPixmap:
    imagen = _buscar_imagen(f"rollo_{rollo_id}", tamano)
    if imagen:
        return imagen
    pixmap, p = _lienzo(tamano)
    ancho, alto = tamano.width(), tamano.height()
    p.setBrush(QColor("#2B2B2B"))                              # plato
    p.drawRoundedRect(QRectF(0, alto * 0.34, ancho, alto * 0.62), alto * 0.30, alto * 0.30)
    piezas, radio = 4, alto * 0.20
    inicio, tramo = ancho * 0.12 + radio, ancho * 0.76 - 2 * radio
    for i in range(piezas):
        _dibujar_pieza(p, inicio + i * tramo / (piezas - 1), alto * 0.58, radio,
                       RELLENOS[(rollo_id + i) % len(RELLENOS)])
    p.end()
    return pixmap


def pixmap_platillo(tamano: QSize = QSize(230, 170)) -> QPixmap:
    imagen = _buscar_imagen(("menu_pedidos", "platillo_sushi"), tamano)
    if imagen:
        return imagen
    pixmap, p = _lienzo(tamano)
    ancho, alto = tamano.width(), tamano.height()
    cx, cy = ancho / 2, alto / 2
    p.setBrush(QColor("#8B5E3C"))                              # tabla de madera
    p.drawEllipse(QPointF(cx, cy), ancho * 0.48, alto * 0.48)
    p.setBrush(QColor("#C9935F"))
    p.drawEllipse(QPointF(cx, cy), ancho * 0.42, alto * 0.42)
    for anillo, radio, cantidad in ((0.30, 0.15, 8), (0.0, 0.14, 1)):
        for i in range(cantidad):
            angulo = 2 * math.pi * i / max(cantidad, 1)
            _dibujar_pieza(
                p,
                cx + math.cos(angulo) * ancho * anillo,
                cy + math.sin(angulo) * alto * anillo * 0.95,
                min(ancho, alto) * radio,
                RELLENOS[i % len(RELLENOS)],
            )
    p.end()
    return pixmap


def pixmap_costal(tamano: QSize = QSize(150, 190)) -> QPixmap:
    imagen = _buscar_imagen(("menu_inventario", "costal_arroz"), tamano)
    if imagen:
        return imagen
    pixmap, p = _lienzo(tamano)
    ancho, alto = tamano.width(), tamano.height()
    p.setBrush(QColor("#FDFDFD"))
    p.drawRoundedRect(QRectF(6, 6, ancho - 12, alto - 12), 14, 14)
    p.setBrush(QColor(ROJO))
    p.drawRoundedRect(QRectF(6, alto * 0.30, ancho - 12, alto * 0.26), 4, 4)
    fuente = QFont()
    fuente.setBold(True)
    fuente.setPixelSize(int(alto * 0.12))
    p.setFont(fuente)
    p.setPen(QColor("white"))
    p.drawText(QRectF(6, alto * 0.30, ancho - 12, alto * 0.26),
               Qt.AlignmentFlag.AlignCenter, "ARROZ\nSUSHI")
    fuente.setPixelSize(int(alto * 0.10))
    p.setFont(fuente)
    p.setPen(QColor(TINTA))
    p.drawText(QRectF(6, alto * 0.62, ancho - 12, alto * 0.25),
               Qt.AlignmentFlag.AlignCenter, "5 kg")
    p.end()
    return pixmap
