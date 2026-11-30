import pymysql
from config.database import DatabaseConnection
from models.usuario import Usuario


class UsuarioDAO:
    def __init__(self):
        self.db = DatabaseConnection()

    def registrar(self, usuario: Usuario) -> bool:
        conexion = self.db.get_connection()
        if not conexion:
            return False
        try:
            with conexion.cursor() as cursor:
                sql = """
                    INSERT INTO usuarios (nombre, email, telefono, password_hash, rol)
                    VALUES (%s, %s, %s, %s, %s)
                """
                valores = (
                    usuario.nombre,
                    usuario.email,
                    usuario.telefono,
                    usuario.password_hash,
                    usuario.rol,
                )
                cursor.execute(sql, valores)
            conexion.commit()
            return True
        except pymysql.MySQLError as e:
            conexion.rollback()
            print(f"[ERROR BD] No se pudo registrar el usuario: {e}")
            return False
        finally:
            conexion.close()

    def buscar_por_email(self, email: str) -> Usuario | None:
        conexion = self.db.get_connection()
        if not conexion:
            return None
        try:
            with conexion.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = "SELECT * FROM usuarios WHERE email = %s"
                cursor.execute(sql, (email,))
                fila = cursor.fetchone()
                if fila:
                    return Usuario(
                        id_usuario=fila["id_usuario"],
                        nombre=fila["nombre"],
                        email=fila["email"],
                        telefono=fila["telefono"],
                        password_hash=fila["password_hash"],
                        rol=fila["rol"],
                    )
            return None
        except pymysql.MySQLError as e:
            print(f"[ERROR BD] Error al buscar usuario: {e}")
            return None
        finally:
            conexion.close()
