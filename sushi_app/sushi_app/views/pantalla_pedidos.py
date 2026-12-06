"""Pantalla 3: pedido de rollos con carrito (mockup "Rollos")."""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QScrollArea, QVBoxLayout, QWidget,
)

from .componentes import BotonPrimario, Pildora, PantallaBase, confirmar, crear_titulo
from .estilos import ROJO
from .iconos import pixmap_icono
from .imagenes import pixmap_rollo


class FilaRollo(QFrame):
    """Un rollo del menú: foto, nombre · precio, botones − + quitar y cantidad."""

    cantidad_cambiada = pyqtSignal()
    MAXIMO = 99

    def __init__(self, rollo: dict, parent: QWidget | None = None) -> None:
        """rollo = {"id", "nombre", "precio_texto"}"""
        super().__init__(parent)
        self.setObjectName("filaRollo")
        self.producto_id: int = rollo["id"]
        self.cantidad = 0

        foto = QLabel()
        foto.setPixmap(pixmap_rollo(self.producto_id, QSize(170, 78)))
        foto.setFixedSize(170, 78)

        nombre = QLabel(f"{rollo['nombre']}  ·  {rollo['precio_texto']}")
        nombre.setObjectName("nombreRollo")

        pildora = Pildora()
        boton_menos = pildora.agregar_boton("menos", "Quitar uno")
        boton_mas = pildora.agregar_boton("mas", "Agregar uno")
        boton_quitar = pildora.agregar_boton("papelera", "Quitar del pedido")
        boton_menos.clicked.connect(lambda: self.establecer_cantidad(self.cantidad - 1))
        boton_mas.clicked.connect(lambda: self.establecer_cantidad(self.cantidad + 1))
        boton_quitar.clicked.connect(lambda: self.establecer_cantidad(0))

        nota = QLabel("Solo cantidades enteras mayores que 0")
        nota.setObjectName("textoSecundario")

        self.campo_cantidad = QLineEdit("0")
        self.campo_cantidad.setObjectName("campoCantidad")
        self.campo_cantidad.setFixedWidth(66)
        self.campo_cantidad.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.campo_cantidad.setValidator(QIntValidator(0, self.MAXIMO))
        self.campo_cantidad.editingFinished.connect(self._al_editar)

        centro = QVBoxLayout()
        centro.setSpacing(5)
        centro.addWidget(nombre)
        centro.addWidget(pildora, 0, Qt.AlignmentFlag.AlignLeft)
        centro.addWidget(nota)

        fila = QHBoxLayout(self)
        fila.setContentsMargins(14, 10, 18, 10)
        fila.setSpacing(16)
        fila.addWidget(foto)
        fila.addLayout(centro, 1)
        fila.addWidget(self.campo_cantidad, 0, Qt.AlignmentFlag.AlignVCenter)

    def establecer_cantidad(self, valor: int, emitir: bool = True) -> None:
        valor = max(0, min(self.MAXIMO, valor))
        cambio = valor != self.cantidad
        self.cantidad = valor
        self.campo_cantidad.setText(str(valor))
        if cambio and emitir:
            self.cantidad_cambiada.emit()

    def _al_editar(self) -> None:
        texto = self.campo_cantidad.text().strip()
        self.establecer_cantidad(int(texto) if texto.isdigit() else 0)


class PantallaPedidos(PantallaBase):
    TEXTO_AYUDA = ("Usa + y − para elegir cuántos rollos quieres de cada uno (solo cantidades "
                   "enteras mayores que 0); el bote de basura quita el rollo del pedido.\n\n"
                   "Con «Ver pedido» revisas el detalle. Pulsa CONTINUAR para capturar los "
                   "datos del cliente o CANCELAR para descartar el pedido.")

    pedido_cambiado = pyqtSignal(dict)          # {producto_id: cantidad}
    ver_pedido_solicitado = pyqtSignal()
    cancelar_solicitado = pyqtSignal()
    continuar_solicitado = pyqtSignal(dict)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.agregar_encabezado(centro=crear_titulo("ROLLOS"), atras=True,
                                tooltip_atras="Cancelar pedido")
        self.atras_solicitado.connect(self._cancelar)
        self._filas: list[FilaRollo] = []

        contenido = QWidget()
        contenido.setObjectName("contenidoDesplazable")
        contenido.setMaximumWidth(780)
        self._lista = QVBoxLayout(contenido)
        self._lista.setContentsMargins(4, 4, 4, 4)
        self._lista.setSpacing(12)
        self._lista.addStretch(1)

        desplazable = QScrollArea()
        desplazable.setWidgetResizable(True)
        desplazable.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        desplazable.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        desplazable.setWidget(contenido)
        desplazable.viewport().setAutoFillBackground(False)
        self.raiz.addWidget(desplazable, 1)

        carrito = QFrame()
        carrito.setObjectName("carrito")
        carrito.setFixedWidth(772)               # mismo ancho que las filas de rollos
        icono_carrito = QLabel()
        icono_carrito.setPixmap(pixmap_icono("carrito", ROJO, 22))
        self.texto_carrito = QLabel()
        self.texto_carrito.setObjectName("textoCarrito")
        boton_ver = BotonPrimario("Ver pedido", chico=True)
        boton_ver.clicked.connect(self.ver_pedido_solicitado)
        fila_carrito = QHBoxLayout(carrito)
        fila_carrito.setContentsMargins(18, 8, 14, 8)
        fila_carrito.setSpacing(10)
        fila_carrito.addWidget(icono_carrito)
        fila_carrito.addWidget(self.texto_carrito, 1)
        fila_carrito.addWidget(boton_ver)
        self.raiz.addWidget(carrito, 0, Qt.AlignmentFlag.AlignHCenter)

        boton_cancelar = BotonPrimario("CANCELAR")
        boton_continuar = BotonPrimario("CONTINUAR")
        boton_cancelar.clicked.connect(self._cancelar)
        boton_continuar.clicked.connect(self._continuar)
        botones = QHBoxLayout()
        botones.setSpacing(36)
        botones.addStretch(1)
        botones.addWidget(boton_cancelar)
        botones.addWidget(boton_continuar)
        botones.addStretch(1)
        self.raiz.addLayout(botones)

        self.actualizar_carrito(0, "$0.00")

    # ── API pública (la usa ControladorPedidos) ──────────────
    def cargar_rollos(self, rollos: list[dict]) -> None:
        """rollos = [{"id", "nombre", "precio_texto"}]; reemplaza la lista completa."""
        for fila in self._filas:
            self._lista.removeWidget(fila)
            fila.deleteLater()
        self._filas = []
        for rollo in rollos:
            fila = FilaRollo(rollo)
            fila.cantidad_cambiada.connect(self._al_cambiar_fila)
            self._lista.insertWidget(self._lista.count() - 1, fila)
            self._filas.append(fila)

    def obtener_pedido(self) -> dict[int, int]:
        return {fila.producto_id: fila.cantidad for fila in self._filas if fila.cantidad > 0}

    def reiniciar(self) -> None:
        for fila in self._filas:
            fila.establecer_cantidad(0, emitir=False)
        self.pedido_cambiado.emit({})

    def actualizar_carrito(self, cantidad: int, importe_texto: str) -> None:
        palabra = "rollo" if cantidad == 1 else "rollos"
        self.texto_carrito.setText(f"Carrito  ·  {cantidad} {palabra}  ·  {importe_texto}")

    # ── Acciones internas ────────────────────────────────────
    def _al_cambiar_fila(self) -> None:
        self.pedido_cambiado.emit(self.obtener_pedido())

    def _cancelar(self) -> None:
        if self.obtener_pedido() and not confirmar(
                self, "Cancelar pedido", "¿Descartar el pedido y volver al menú?"):
            return
        self.cancelar_solicitado.emit()

    def _continuar(self) -> None:
        pedido = self.obtener_pedido()
        if not pedido:
            self.informar("Pedido vacío",
                          "Agrega al menos un rollo con el botón + para continuar.")
            return
        self.continuar_solicitado.emit(pedido)
