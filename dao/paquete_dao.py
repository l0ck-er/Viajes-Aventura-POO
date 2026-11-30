import pymysql
from config.database import DatabaseConnection
from models.destino import Destino
from models.paquete import PaqueteTuristico


class PaqueteDAO:
    def __init__(self):
        self.db = DatabaseConnection()

    def crear_con_destinos(self, paquete: PaqueteTuristico, ids_destinos: list[int]) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor() as cursor:
                sql_paquete = """
                    INSERT INTO paquetes (nombre, fecha_inicio, fecha_fin, cupos_disponibles, costo_total, activo)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(
                    sql_paquete,
                    (
                        paquete.nombre,
                        paquete.fecha_inicio,
                        paquete.fecha_fin,
                        paquete.cupos_disponibles,
                        paquete.costo_total,
                        True,
                    ),
                )
                id_paquete_generado = cursor.lastrowid

                sql_relacion = "INSERT INTO paquete_destinos (id_paquete, id_destino) VALUES (%s, %s)"
                for id_dest in ids_destinos:
                    cursor.execute(sql_relacion, (id_paquete_generado, id_dest))

            conexion.commit()
            return True
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] No se pudo crear el paquete turístico: {e}")
            return False
        finally:
            conexion.close()

    def listar_activos(self) -> list[PaqueteTuristico]:
        conexion = self.db.get_connection()
        paquetes = []
        if not conexion:
            return paquetes
        try:
            with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = "SELECT * FROM paquetes WHERE activo = 1 ORDER BY fecha_inicio ASC"
                cursor.execute(sql)
                filas_paquetes = cursor.fetchall()

                for fila in filas_paquetes:
                    sql_dest = """
                        SELECT d.* FROM destinos d
                        INNER JOIN paquete_destinos pd ON d.id_destino = pd.id_destino
                        WHERE pd.id_paquete = %s
                    """
                    cursor.execute(sql_dest, (fila["id_paquete"],))
                    lista_destinos = [
                        Destino(
                            id_destino=d["id_destino"],
                            nombre=d["nombre"],
                            pais=d["pais"],
                            ciudad=d["ciudad"],
                            descripcion=d["descripcion"],
                            actividades=d["actividades"],
                            costo_base_dia=float(d["costo_base_dia"]),
                            activo=bool(d["activo"]),
                        )
                        for d in cursor.fetchall()
                    ]

                    paquetes.append(
                        PaqueteTuristico(
                            id_paquete=fila["id_paquete"],
                            nombre=fila["nombre"],
                            fecha_inicio=str(fila["fecha_inicio"]),
                            fecha_fin=str(fila["fecha_fin"]),
                            cupos_disponibles=fila["cupos_disponibles"],
                            destinos=lista_destinos,
                            costo_total=float(fila["costo_total"]),
                            activo=bool(fila["activo"]),
                        )
                    )
            return paquetes
        except pymysql.MySQLError as e:
            print(f"[ERROR BD] Error al listar paquetes: {e}")
            return paquetes
        finally:
            conexion.close()

    def anular(self, id_paquete: int) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor() as cursor:
                sql = "UPDATE paquetes SET activo = 0 WHERE id_paquete = %s"
                cursor.execute(sql, (id_paquete,))
            conexion.commit()
            return cursor.rowcount > 0
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] Error al anular paquete: {e}")
            return False
        finally:
            conexion.close()
