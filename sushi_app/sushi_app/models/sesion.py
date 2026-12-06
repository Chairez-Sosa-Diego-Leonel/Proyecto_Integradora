"""Sesión actual: quién inició sesión (la usan los controladores)."""
from __future__ import annotations


class Sesion:
    def __init__(self) -> None:
        self.usuario: dict | None = None      # {"id", "usuario", "nombre", "rol"}

    def iniciar(self, usuario: dict) -> None:
        self.usuario = usuario

    def cerrar(self) -> None:
        self.usuario = None

    @property
    def es_admin(self) -> bool:
        return self.usuario is not None and self.usuario.get("rol") == "admin"

    @property
    def activa(self) -> bool:
        return self.usuario is not None
