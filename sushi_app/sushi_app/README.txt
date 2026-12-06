#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chie Sushi · Sistema de gestión (PyQt6 + MySQL, arquitectura MVC).

    conexion.py     -> conexión a la base de datos chie_sushi
    models/         -> datos y reglas de negocio (usuarios, clientes, productos,
                       inventario, ventas)
    views/          -> pantallas y componentes (solo interfaz, sin lógica de negocio)
    controllers/    -> conectan vistas con modelos y manejan la navegación

Requisitos:  pip install PyQt6 mysql-connector-python
Usuario de prueba (se crea solo la primera vez):  admin / 1234
"""
Novedades: barra de menu en INVENTARIO (Archivo / Inventario / Ayuda), solo el ADMIN entra al inventario, confirmacion al agregar / modificar, boton DESCARGAR TICKET (guarda un .txt)
y pantallas grandes pensadas para 1920x1080 (la ventana inicia maximizada).
