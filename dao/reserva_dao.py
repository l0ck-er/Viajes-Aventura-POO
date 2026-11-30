import pymysql
from config.database import DatabaseConnection
from models.reserva import Reserva


class ReservaDAO:
    def __init__(self):
        self.db = DatabaseConnection()

    def crear(self, reserva: Reserva) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(
                    "SELECT cupos_disponibles FROM paquetes WHERE id_paquete = %s AND activo = 1 FOR UPDATE",
                    (reserva.id_paquete,),
                )
                paquete = cursor.fetchone()
                if not paquete or paquete["cupos_disponibles"] < reserva.cantidad_pasajeros:
                    conexion.rollback()
                    print("[AVISO] No hay cupos suficientes para realizar esta reserva.")
                    return False

                sql_reserva = """
                    INSERT INTO reservas (id_usuario, id_paquete, cantidad_pasajeros, monto_total, estado)
                    VALUES (%s, %s, %s, %s, 'CONFIRMADA')
                """
                cursor.execute(
                    sql_reserva,
                    (
                        reserva.id_usuario,
                        reserva.id_paquete,
                        reserva.cantidad_pasajeros,
                        reserva.monto_total,
                    ),
                )

                sql_cupos = """
                    UPDATE paquetes
                    SET cupos_disponibles = cupos_disponibles - %s
                    WHERE id_paquete = %s
                """
                cursor.execute(sql_cupos, (reserva.cantidad_pasajeros, reserva.id_paquete))

            conexion.commit()
            return True
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] No se pudo procesar la reserva: {e}")
            return False
        finally:
            conexion.close()

    def obtener_por_usuario(self, id_usuario: int) -> list[dict]:
        conexion = self.db.get_connection()
        historial = []
        if not conexion:
            return historial
        try:
            with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = """
                    SELECT r.id_reserva, p.nombre AS paquete, r.cantidad_pasajeros,
                           r.monto_total, r.estado, r.fecha_reserva
                    FROM reservas r
                    INNER JOIN paquetes p ON r.id_paquete = p.id_paquete
                    WHERE r.id_usuario = %s
                    ORDER BY r.fecha_reserva DESC
                """
                cursor.execute(sql, (id_usuario,))
                historial = cursor.fetchall()
            return historial
        except pymysql.MySQLError as e:
            print(f"[ERROR BD] Error al consultar historial: {e}")
            return historial
        finally:
            conexion.close()

    def cancelar(self, id_reserva: int, id_usuario: int) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
                sql_buscar = """
                    SELECT id_paquete, cantidad_pasajeros, estado
                    FROM reservas
                    WHERE id_reserva = %s AND id_usuario = %s FOR UPDATE
                """
                cursor.execute(sql_buscar, (id_reserva, id_usuario))
                reserva = cursor.fetchone()

                if not reserva or reserva["estado"] != "CONFIRMADA":
                    conexion.rollback()
                    return False

                cursor.execute(
                    "UPDATE reservas SET estado = 'CANCELADA' WHERE id_reserva = %s",
                    (id_reserva,),
                )
                cursor.execute(
                    "UPDATE paquetes SET cupos_disponibles = cupos_disponibles + %s WHERE id_paquete = %s",
                    (reserva["cantidad_pasajeros"], reserva["id_paquete"]),
                )

            conexion.commit()
            return True
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] Error al cancelar reserva: {e}")
            return False
        finally:
            conexion.close()

    def listar_todas(self) -> list[dict]:
        conexion = self.db.get_connection()
        reservas = []
        if not conexion:
            return reservas
        try:
            with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = """
                    SELECT r.id_reserva, u.nombre AS cliente, u.email, p.nombre AS paquete,
                           r.cantidad_pasajeros, r.monto_total, r.estado, r.fecha_reserva
                    FROM reservas r
                    INNER JOIN usuarios u ON r.id_usuario = u.id_usuario
                    INNER JOIN paquetes p ON r.id_paquete = p.id_paquete
                    ORDER BY r.fecha_reserva DESC
                """
                cursor.execute(sql)
                reservas = cursor.fetchall()
            return reservas
        except pymysql.MySQLError as e:
            print(f"[ERROR BD] Error al listar todas las reservas: {e}")
            return reservas
        finally:
            conexion.close()
