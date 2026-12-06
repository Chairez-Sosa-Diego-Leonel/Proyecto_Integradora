"""Conexión a MySQL / MariaDB (base de datos "chie_sushi").

Requisitos:  pip install PyQt6 mysql-connector-python

Ajusta los datos de abajo a tu servidor (o usa variables de entorno):
    XAMPP / MySQL normal ->  puerto 3306, usuario "root", contraseña vacía
    MAMP                 ->  puerto 8889, usuario "root", contraseña "root"

Si la base de datos o las tablas no existen, la aplicación las crea sola la
primera vez (nunca borra ni modifica tablas que ya existan).
"""
from __future__ import annotations

import os

import mysql.connector
from mysql.connector import Error as ErrorMySQL

__all__ = ["obtener_conexion", "ErrorMySQL", "CARGAR_DATOS_DE_EJEMPLO"]

SERVIDOR = {
    "host": os.environ.get("CHIE_DB_HOST", "localhost"),
    "port": int(os.environ.get("CHIE_DB_PUERTO", "3306")),
    "user": os.environ.get("CHIE_DB_USUARIO", "root"),
    "password": os.environ.get("CHIE_DB_CLAVE", ""),
}
NOMBRE_BD = os.environ.get("CHIE_DB_NOMBRE", "chie_sushi")

# Si las tablas están vacías, se cargan datos de ejemplo (usuario admin / 1234,
# los 8 rollos del menú y el inventario del mockup). Ponlo en False para evitarlo.
CARGAR_DATOS_DE_EJEMPLO = os.environ.get("CHIE_DATOS_EJEMPLO", "1") != "0"


def obtener_conexion():
    """Abre la conexión a la base de datos (la crea si falta)."""
    # 1) Conexión temporal al servidor solo para crear la base si no existe.
    temporal = mysql.connector.connect(**SERVIDOR, charset="utf8mb4", connection_timeout=8)
    cursor = temporal.cursor()
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{NOMBRE_BD}` "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
    )
    cursor.close()
    temporal.close()
    # 2) Conexión definitiva, ya con la base indicada: si el servidor corta la
    #    conexión por inactividad, mysql-connector reconecta y conserva la base.
    return mysql.connector.connect(
        **SERVIDOR, database=NOMBRE_BD, charset="utf8mb4", autocommit=True,
        connection_timeout=8,
    )
