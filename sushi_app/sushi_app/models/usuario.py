"""Modelo de usuarios: tabla `usuarios` (id, usuario, clave_hash, nombre, rol)."""
from __future__ import annotations

import hashlib
import hmac
import os

from .base import ModeloBase

_ITERACIONES = 200_000
_PREFIJO = "pbkdf2_sha256"


def _generar_hash(contrasena: str, sal: bytes, iteraciones: int = _ITERACIONES) -> str:
    resumen = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, iteraciones)
    return f"{_PREFIJO}${iteraciones}${sal.hex()}${resumen.hex()}"


def _verificar_hash(contrasena: str, guardado: str) -> bool:
    def _verificar_formato_heredado() -> bool:
        sha256 = hashlib.sha256(contrasena.encode("utf-8")).hexdigest()
        return (
            hmac.compare_digest(sha256, guardado.lower())
            or hmac.compare_digest(contrasena, guardado)
        )

    try:
        prefijo, iteraciones, sal, resumen = guardado.split("$")
        if prefijo != _PREFIJO:
            return _verificar_formato_heredado()
        calculado = _generar_hash(contrasena, bytes.fromhex(sal), int(iteraciones))
    except ValueError:
        return _verificar_formato_heredado()
    return hmac.compare_digest(calculado, guardado)


class ModeloUsuario(ModeloBase):
    # Usuario de prueba que se crea si la tabla está vacía (cámbialo o elimínalo).
    USUARIO_EJEMPLO = ("admin", "1234", "Administrador")

    def __init__(self, conexion) -> None:
        super().__init__(conexion)
        self._ejecutar(
            """CREATE TABLE IF NOT EXISTS usuarios (
                   id         INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
                   usuario    VARCHAR(30)  NOT NULL UNIQUE,
                   clave_hash VARCHAR(200) NOT NULL,
                   nombre     VARCHAR(60)  NOT NULL,
                   rol        VARCHAR(20)  NOT NULL DEFAULT 'empleado'
               ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"""
        )
        # Si la tabla ya existía sin la columna "rol", se agrega (no toca las contraseñas).
        # El usuario con el id más bajo queda como admin; los demás como empleado.
        if not self._consultar("SHOW COLUMNS FROM usuarios LIKE 'rol'"):
            self._ejecutar("ALTER TABLE usuarios ADD COLUMN rol VARCHAR(20) NOT NULL DEFAULT 'empleado'")
            self._ejecutar("UPDATE usuarios SET rol = 'admin' "
                           "WHERE id = (SELECT m FROM (SELECT MIN(id) AS m FROM usuarios) t)")

    def sembrar_ejemplos(self) -> None:
        if self._tabla_vacia("usuarios"):
            self.crear(*self.USUARIO_EJEMPLO, rol="admin")

    def crear(self, usuario: str, contrasena: str, nombre: str, rol: str = "empleado") -> int:
        clave_hash = _generar_hash(contrasena, os.urandom(16))
        return self._ejecutar(
            "INSERT INTO usuarios (usuario, clave_hash, nombre, rol) VALUES (%s, %s, %s, %s)",
            (usuario, clave_hash, nombre, rol),
        )

    def autenticar(self, usuario: str, contrasena: str) -> dict | None:
        """Devuelve {"id", "usuario", "nombre", "rol"} si los datos son correctos.
        Solo LEE la base: nunca cambia la contraseña guardada."""
        if not usuario:
            return None
        fila = self._consultar_uno(
            "SELECT id, usuario, clave_hash, nombre, rol FROM usuarios WHERE usuario = %s",
            (usuario,),
        )
        if fila is None:
            return None
        if not _verificar_hash(contrasena, fila["clave_hash"]):
            return None
        return {"id": fila["id"], "usuario": fila["usuario"], "nombre": fila["nombre"],
                "rol": (fila["rol"] or "").lower()}
