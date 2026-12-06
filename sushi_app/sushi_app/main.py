import sys
import traceback

from PyQt6.QtWidgets import QApplication, QMessageBox

from conexion import ErrorMySQL, NOMBRE_BD, SERVIDOR, obtener_conexion
from controllers.controlador_app import ControladorApp
from views.estilos import HOJA_DE_ESTILOS




def principal() -> None:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")                  # mismo aspecto en Windows, macOS y Linux
    app.setStyleSheet(HOJA_DE_ESTILOS)
    try:
        conexion = obtener_conexion()
    except ErrorMySQL as error:
        QMessageBox.critical(
            None, "No se pudo conectar a la base de datos",
            f"No hay conexión con MySQL en {SERVIDOR['host']}:{SERVIDOR['port']} "
            f"(base «{NOMBRE_BD}»).\n\n"
            "Verifica que el servidor esté encendido (XAMPP / MAMP) y revisa los datos "
            f"de conexion.py.\n\nDetalle: {error}")
        sys.exit(1)
    controlador = ControladorApp(conexion)
    controlador.iniciar()
    codigo_salida = app.exec()
    conexion.close()
    sys.exit(codigo_salida)

if __name__ == "__main__":
    principal()
