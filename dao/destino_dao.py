import pymysql
from config.database import DatabaseConnection
from models.destino import Destino


class DestinoDAO:
    def __init__(self):
        self.db = DatabaseConnection()

    def crear(self, destino: Destino) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor() as cursor:
                sql = """
                    INSERT INTO destinos (nombre, pais, ciudad, descripcion, actividades, costo_base_dia, activo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                valores = (
                    destino.nombre,
                    destino.pais,
                    destino.ciudad,
                    destino.descripcion,
                    destino.actividades,
                    destino.costo_base_dia,
                    True,
                )
                cursor.execute(sql, valores)
            conexion.commit()
            return True
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] No se pudo crear el destino: {e}")
            return False
        finally:
            conexion.close()

    def listar_todos(self) -> list[Destino]:
        conexion = self.db.get_connection()
        destinos = []
        if not conexion:
            return destinos
        try:
            with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = "SELECT * FROM destinos WHERE activo = 1 ORDER BY id_destino ASC"
                cursor.execute(sql)
                for fila in cursor.fetchall():
                    destinos.append(
                        Destino(
                            id_destino=fila["id_destino"],
                            nombre=fila["nombre"],
                            pais=fila["pais"],
                            ciudad=fila["ciudad"],
                            descripcion=fila["descripcion"],
                            actividades=fila["actividades"],
                            costo_base_dia=float(fila["costo_base_dia"]),
                            activo=bool(fila["activo"]),
                        )
                    )
            return destinos
        except pymysql.MySQLError as e:
            print(f"[ERROR BD] Error al listar destinos: {e}")
            return destinos
        finally:
            conexion.close()

    def actualizar(self, destino: Destino) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor() as cursor:
                sql = """
                    UPDATE destinos
                    SET nombre = %s, pais = %s, ciudad = %s, descripcion = %s,
                        actividades = %s, costo_base_dia = %s
                    WHERE id_destino = %s AND activo = 1
                """
                valores = (
                    destino.nombre,
                    destino.pais,
                    destino.ciudad,
                    destino.descripcion,
                    destino.actividades,
                    destino.costo_base_dia,
                    destino.id_destino,
                )
                cursor.execute(sql, valores)
            conexion.commit()
            return cursor.rowcount > 0
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] Error al actualizar destino: {e}")
            return False
        finally:
            conexion.close()

    def eliminar(self, id_destino: int) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor() as cursor:
                sql = "UPDATE destinos SET activo = 0 WHERE id_destino = %s"
                cursor.execute(sql, (id_destino,))
            conexion.commit()
            return cursor.rowcount > 0
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] Error al eliminar destino: {e}")
            return False
        finally:
            conexion.close()
