"""Ventana principal: contenedor de pantallas (QStackedWidget).

No contiene lógica de negocio ni conoce a las pantallas por nombre; los
controladores le agregan pantallas y le piden navegar."""
from __future__ import annotations

from PyQt6.QtWidgets import QMainWindow, QStackedWidget, QWidget


class VentanaPrincipal(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Chie Sushi · Sistema de gestión")
        self.resize(1000, 720)
        self.setMinimumSize(900, 660)

        self.pila = QStackedWidget()
        self.setCentralWidget(self.pila)
        self._con_menu: set[QWidget] = set()          # pantallas que muestran la barra de menú
        self.menuBar().setNativeMenuBar(False)        # la barra va dentro de la ventana (también en macOS)
        self.menuBar().setVisible(False)

    def agregar_pantalla(self, pantalla: QWidget) -> None:
        self.pila.addWidget(pantalla)

    def mostrar_menu_en(self, pantalla: QWidget) -> None:
        """La barra de menú solo se ve en esta pantalla."""
        self._con_menu.add(pantalla)

    def ir_a(self, pantalla: QWidget) -> None:
        self.menuBar().setVisible(pantalla in self._con_menu)
        self.pila.setCurrentWidget(pantalla)
