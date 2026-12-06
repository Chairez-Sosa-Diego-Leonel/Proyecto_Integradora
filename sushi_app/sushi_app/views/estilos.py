"""Colores y hoja de estilos (QSS) de la aplicación."""
from __future__ import annotations

CREMA = "#F8EAD6"
ROJO = "#FF3333"
ROJO_HOVER = "#E62929"
ROJO_PRESIONADO = "#C41F1F"
ARENA = "#EBCB8B"            # encabezados / filas de tabla (como en Figma)
ARENA_CLARA = "#F3DDAA"
TINTA = "#2B2B2B"
DESACTIVADO = "#BDBDBD"
GRIS_TEXTO = "#7A6F63"
ERROR = "#B42318"

TIPOGRAFIA = '"Segoe UI", "Helvetica Neue", "Noto Sans", Arial, sans-serif'

HOJA_DE_ESTILOS = f"""
* {{
    font-family: {TIPOGRAFIA};
}}
QWidget {{
    color: {TINTA};
    font-size: 14px;
}}
QMainWindow, QStackedWidget, QMessageBox, QDialog {{
    background-color: {CREMA};
}}
#pantalla {{
    background-color: {CREMA};
}}
QLabel {{
    background: transparent;
}}

/* ── Títulos y textos ──────────────────────────────────── */
#tituloPantalla {{
    font-size: 30px;
    font-weight: 800;
}}
#tituloGrande {{
    font-size: 44px;
    font-weight: 800;
}}
#tituloBienvenida {{
    font-size: 46px;
    font-weight: 500;
}}
#subtituloBienvenida {{
    color: {ROJO};
    font-size: 20px;
}}
#tituloPildora {{
    background-color: {ROJO};
    color: white;
    border-radius: 17px;
    padding: 6px 48px;
    font-size: 20px;
    font-weight: 700;
}}
#etiquetaCampo {{
    font-size: 15px;
    font-weight: 700;
}}
#mensajeError {{
    color: {ERROR};
    font-size: 13px;
    font-weight: 600;
}}
#textoAyuda {{
    font-size: 12px;
    font-weight: 600;
}}
#textoSecundario {{
    color: {GRIS_TEXTO};
    font-size: 11px;
}}

/* ── Botones de acción (rojos) ─────────────────────────── */
QPushButton#botonPrimario {{
    background-color: {ROJO};
    color: white;
    border: none;
    border-radius: 21px;              /* = mitad de la altura fija: píldora perfecta */
    padding: 0 44px;
    min-width: 150px;
    min-height: 42px;
    max-height: 42px;
    font-size: 16px;
    font-weight: 800;
}}
QPushButton#botonPrimario:hover   {{ background-color: {ROJO_HOVER}; }}
QPushButton#botonPrimario:pressed {{ background-color: {ROJO_PRESIONADO}; }}
QPushButton#botonPrimario:disabled {{ background-color: {DESACTIVADO}; }}

QPushButton#botonGrande {{
    background-color: {ROJO};
    color: white;
    border: none;
    border-radius: 30px;
    padding: 0 60px;
    min-width: 240px;
    min-height: 60px;
    max-height: 60px;
    font-size: 21px;
    font-weight: 800;
}}
QPushButton#botonGrande:hover   {{ background-color: {ROJO_HOVER}; }}
QPushButton#botonGrande:pressed {{ background-color: {ROJO_PRESIONADO}; }}

QPushButton#botonChico {{
    background-color: {ROJO};
    color: white;
    border: none;
    border-radius: 14px;
    padding: 0 20px;
    min-height: 28px;
    max-height: 28px;
    font-size: 13px;
    font-weight: 700;
}}
QPushButton#botonChico:hover   {{ background-color: {ROJO_HOVER}; }}
QPushButton#botonChico:pressed {{ background-color: {ROJO_PRESIONADO}; }}

QPushButton#botonCircular {{
    background-color: {ROJO};
    border: none;
    border-radius: 21px;
}}
QPushButton#botonCircular:hover   {{ background-color: {ROJO_HOVER}; }}
QPushButton#botonCircular:pressed {{ background-color: {ROJO_PRESIONADO}; }}

QPushButton#botonCircularGrande {{
    background-color: {ROJO};
    border: none;
    border-radius: 30px;
}}
QPushButton#botonCircularGrande:hover   {{ background-color: {ROJO_HOVER}; }}
QPushButton#botonCircularGrande:pressed {{ background-color: {ROJO_PRESIONADO}; }}

QPushButton#botonAyudaGrande {{
    background-color: {ROJO};
    color: white;
    border: none;
    border-radius: 27px;
    font-size: 28px;
    font-weight: 800;
}}
QPushButton#botonAyudaGrande:hover   {{ background-color: {ROJO_HOVER}; }}
QPushButton#botonAyudaGrande:pressed {{ background-color: {ROJO_PRESIONADO}; }}

QPushButton#botonAyuda {{
    background-color: {ROJO};
    color: white;
    border: none;
    border-radius: 19px;
    font-size: 20px;
    font-weight: 800;
}}
QPushButton#botonAyuda:hover   {{ background-color: {ROJO_HOVER}; }}
QPushButton#botonAyuda:pressed {{ background-color: {ROJO_PRESIONADO}; }}

QMessageBox QPushButton {{
    background-color: {ROJO};
    color: white;
    border: none;
    border-radius: 14px;
    padding: 7px 26px;
    min-width: 70px;
    font-weight: 700;
}}
QMessageBox QPushButton:hover {{ background-color: {ROJO_HOVER}; }}

/* ── Píldora con varios botones (− + ✎) ───────────────── */
QFrame#pildora {{
    background-color: {ROJO};
    border-radius: 20px;
}}
QFrame#pildoraGrande {{
    background-color: {ROJO};
    border-radius: 32px;
}}
QPushButton#botonPildoraGrande {{
    background: transparent;
    border: none;
    border-radius: 24px;
    min-width: 72px;
    min-height: 52px;
}}
QPushButton#botonPildoraGrande:hover   {{ background-color: rgba(255, 255, 255, 0.25); }}
QPushButton#botonPildoraGrande:pressed {{ background-color: rgba(0, 0, 0, 0.20); }}

QPushButton#botonPildora {{
    background: transparent;
    border: none;
    border-radius: 15px;
    min-width: 40px;
    min-height: 32px;
}}
QPushButton#botonPildora:hover   {{ background-color: rgba(255, 255, 255, 0.25); }}
QPushButton#botonPildora:pressed {{ background-color: rgba(0, 0, 0, 0.20); }}

/* ── Campos de texto ───────────────────────────────────── */
QLineEdit {{
    background-color: white;
    border: 2px solid transparent;
    border-radius: 18px;
    padding: 9px 16px;
    min-height: 22px;
    selection-background-color: {ROJO};
}}
QLineEdit:focus {{
    border-color: {ROJO};
}}
QLineEdit#campoCantidad {{
    border-radius: 10px;
    padding: 6px 4px;
    font-size: 16px;
    font-weight: 700;
}}
QLineEdit#campoBusqueda {{
    padding: 8px 16px 8px 8px;
    min-height: 30px;
    border-radius: 26px;
    font-size: 19px;
}}

/* ── Menú principal ────────────────────────────────────── */
QPushButton#tarjetaMenu {{
    background: transparent;
    border: 2px solid transparent;
    border-radius: 22px;
}}
QPushButton#tarjetaMenu:hover {{
    background-color: rgba(255, 255, 255, 0.55);
    border-color: {ROJO};
}}
QPushButton#tarjetaMenu:pressed {{
    background-color: rgba(255, 51, 51, 0.12);
}}
#tarjetaTitulo {{
    font-size: 26px;
    font-weight: 800;
}}
#tarjetaSubtitulo {{
    font-size: 15px;
    font-weight: 700;
}}

/* ── Lista de rollos y carrito ─────────────────────────── */
QScrollArea {{
    background: transparent;
    border: none;
}}
#contenidoDesplazable {{
    background: transparent;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 12px;
    margin: 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: {ROJO};
    border-radius: 4px;
    min-height: 40px;
}}
QScrollBar::handle:vertical:hover {{ background: {ROJO_HOVER}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
}}
QFrame#filaRollo, QFrame#carrito {{
    background-color: rgba(255, 255, 255, 0.55);
    border-radius: 18px;
}}
#nombreRollo {{
    font-size: 17px;
    font-weight: 700;
}}
#textoCarrito {{
    font-size: 15px;
    font-weight: 700;
}}

QFrame#tarjetaFormulario {{
    background-color: {ARENA};
    border-radius: 28px;
}}
QFrame#tarjetaFormulario #etiquetaCampo {{
    font-size: 20px;
}}
QFrame#tarjetaFormulario QLineEdit {{
    font-size: 19px;
    min-height: 32px;
    border-radius: 26px;
    padding: 9px 20px;
}}
QLabel#vistaFoto {{
    background-color: rgba(255, 255, 255, 0.55);
    border-radius: 20px;
    color: {GRIS_TEXTO};
    font-size: 22px;
    font-weight: 700;
}}

/* ── Barra de menú (solo en el inventario) ─────────────── */
QMenuBar {{
    background-color: {CREMA};
    font-size: 17px;
    padding: 4px 24px;
}}
QMenuBar::item {{
    background: transparent;
    padding: 8px 20px;
    border-radius: 8px;
}}
QMenuBar::item:selected {{ background-color: {ARENA}; }}
QMenu {{
    background-color: {CREMA};
    border: 1px solid {TINTA};
    font-size: 17px;
}}
QMenu::item {{ padding: 9px 40px 9px 24px; }}
QMenu::item:selected {{ background-color: {ROJO}; color: white; }}
QMenu::separator {{ height: 1px; background: {TINTA}; margin: 4px 10px; }}

/* ── Ticket ────────────────────────────────────────────── */
QFrame#tarjetaTicket {{
    background-color: {ARENA};
    border-radius: 20px;
}}
QPlainTextEdit#textoTicket {{
    background: transparent;
    border: none;
    selection-background-color: {ROJO};
    selection-color: white;
}}

/* ── Tabla de inventario ───────────────────────────────── */
QTableWidget {{
    background-color: {ARENA_CLARA};
    alternate-background-color: {ARENA};
    gridline-color: {TINTA};
    border: 1px solid {TINTA};
    selection-background-color: {ROJO};
    selection-color: white;
    font-size: 19px;
}}
QHeaderView::section {{
    background-color: #E2B96A;
    color: {TINTA};
    border: 1px solid {TINTA};
    padding: 12px;
    font-size: 19px;
    font-weight: 800;
}}
QTableCornerButton::section {{
    background-color: #E2B96A;
}}
"""
