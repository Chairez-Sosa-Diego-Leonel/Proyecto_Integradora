"""Controlador de sesión: inicio y cierre de sesión."""
from __future__ import annotations

from models.base import ErrorDeDatos
from models.sesion import Sesion
from models.usuario import ModeloUsuario
from views.pantalla_inicio_sesion import PantallaInicioSesion
from views.pantalla_menu import PantallaMenuPrincipal
from views.ventana_principal import VentanaPrincipal


class ControladorAutenticacion:
    def __init__(self, ventana: VentanaPrincipal, inicio_sesion: PantallaInicioSesion,
                 menu: PantallaMenuPrincipal, modelo_usuario: ModeloUsuario,
                 sesion: Sesion) -> None:
        self._ventana = ventana
        self._inicio_sesion = inicio_sesion
        self._menu = menu
        self._usuarios = modelo_usuario
        self._sesion = sesion

        inicio_sesion.inicio_sesion_solicitado.connect(self._al_solicitar_inicio_sesion)
        menu.cierre_sesion_solicitado.connect(self.cerrar_sesion)

    def iniciar(self) -> None:
        self._ventana.ir_a(self._inicio_sesion)

    def cerrar_sesion(self) -> None:
        self._sesion.cerrar()
        self._inicio_sesion.limpiar()
        self._ventana.ir_a(self._inicio_sesion)

    def _al_solicitar_inicio_sesion(self, usuario: str, contrasena: str) -> None:
        try:
            datos = self._usuarios.autenticar(usuario, contrasena)
        except ErrorDeDatos as error:
            self._inicio_sesion.advertir("Error de base de datos", str(error))
            return
        if datos is None:
            self._inicio_sesion.mostrar_error("Usuario o contraseña incorrectos. Intenta de nuevo.")
            self._inicio_sesion.limpiar_contrasena()
            return
        self._sesion.iniciar(datos)
        self._menu.establecer_admin(self._sesion.es_admin)
        self._inicio_sesion.limpiar_contrasena()
        self._inicio_sesion.ocultar_error()
        self._ventana.ir_a(self._menu)
