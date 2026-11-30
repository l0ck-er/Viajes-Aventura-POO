import getpass
from dao.destino_dao import DestinoDAO
from dao.paquete_dao import PaqueteDAO
from dao.reserva_dao import ReservaDAO
from dao.usuario_dao import UsuarioDAO
from models.destino import Destino
from models.paquete import PaqueteTuristico
from models.reserva import Reserva
from models.usuario import Usuario
from utils.security import SecurityHelper
from utils.validators import Validators


class SistemaViajesAventura:
    def __init__(self):
        self.usuario_dao = UsuarioDAO()
        self.destino_dao = DestinoDAO()
        self.paquete_dao = PaqueteDAO()
        self.reserva_dao = ReservaDAO()
        self.usuario_actual: Usuario | None = None

    def ejecutar(self):
        while True:
            print("\n" + "=" * 50)
            print("   AGENCIA DE TURISMO - VIAJES AVENTURA")
            print("=" * 50)
            if not self.usuario_actual:
                self.menu_publico()
            elif self.usuario_actual.es_admin():
                self.menu_admin()
            else:
                self.menu_cliente()

    def menu_publico(self):
        print("1. Iniciar Sesión")
        print("2. Registrarse como Cliente")
        print("3. Registrar Administrador (Setup Inicial)")
        print("0. Salir")
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "1":
            self.iniciar_sesion()
        elif opcion == "2":
            self.registrar_usuario(rol="CLIENTE")
        elif opcion == "3":
            self.registrar_usuario(rol="ADMIN")
        elif opcion == "0":
            print("Saliendo del sistema...")
            exit(0)
        else:
            print("[ERROR] Opción inválida.")

    def registrar_usuario(self, rol: str):
        print(f"\n--- REGISTRO DE {rol} ---")
        nombre = input("Nombre completo: ").strip()
        email = input("Correo electrónico: ").strip()
        telefono = input("Teléfono: ").strip()
        password = getpass.getpass("Contraseña (mín. 8 caracteres): ")

        if not Validators.validar_texto_no_vacio(nombre):
            print("[ERROR] El nombre no puede estar vacío.")
            return
        if not Validators.validar_email(email):
            print("[ERROR] Formato de correo electrónico inválido.")
            return
        if not Validators.validar_password(password):
            print("[ERROR] La contraseña debe tener al menos 8 caracteres.")
            return

        if self.usuario_dao.buscar_por_email(email):
            print("[ERROR] Ya existe una cuenta registrada con ese correo.")
            return

        password_hash = SecurityHelper.hash_password(password)
        nuevo_usuario = Usuario(nombre, email, telefono, password_hash, rol=rol)
        if self.usuario_dao.registrar(nuevo_usuario):
            print(f"[OK] Usuario '{nombre}' registrado exitosamente como {rol}.")

    def iniciar_sesion(self):
        print("\n--- INICIO DE SESIÓN ---")
        email = input("Correo electrónico: ").strip()
        password = getpass.getpass("Contraseña: ")

        usuario = self.usuario_dao.buscar_por_email(email)
        if usuario and SecurityHelper.verify_password(password, usuario.password_hash):
            self.usuario_actual = usuario
            print(f"[OK] Bienvenido/a, {usuario.nombre} ({usuario.rol}).")
        else:
            print("[ERROR] Credenciales incorrectas.")

    def menu_admin(self):
        print(f"Panel Administrador | Sesión: {self.usuario_actual.nombre}")
        print("1. Registrar Nuevo Destino")
        print("2. Listar Destinos Activos")
        print("3. Actualizar Destino")
        print("4. Eliminar Destino")
        print("5. Crear Paquete Turístico")
        print("6. Listar Paquetes Activos")
        print("7. Anular Paquete Turístico")
        print("8. Ver Historial Global de Reservas")
        print("9. Cerrar Sesión")
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "1":
            self.admin_crear_destino()
        elif opcion == "2":
            self.listar_destinos()
        elif opcion == "3":
            self.admin_actualizar_destino()
        elif opcion == "4":
            self.admin_eliminar_destino()
        elif opcion == "5":
            self.admin_crear_paquete()
        elif opcion == "6":
            self.listar_paquetes()
        elif opcion == "7":
            self.admin_anular_paquete()
        elif opcion == "8":
            self.admin_ver_reservas()
        elif opcion == "9":
            self.usuario_actual = None
            print("[OK] Sesión cerrada.")
        else:
            print("[ERROR] Opción inválida.")

    def admin_crear_destino(self):
        print("\n--- REGISTRAR DESTINO ---")
        nombre = input("Nombre del destino: ").strip()
        pais = input("País: ").strip()
        ciudad = input("Ciudad: ").strip()
        descripcion = input("Descripción: ").strip()
        actividades = input("Actividades incluidas: ").strip()
        try:
            costo = float(input("Costo base por día ($): ").strip())
            if costo <= 0:
                raise ValueError
        except ValueError:
            print("[ERROR] El costo debe ser un número mayor a 0.")
            return

        destino = Destino(nombre, pais, ciudad, descripcion, actividades, costo)
        if self.destino_dao.crear(destino):
            print("[OK] Destino registrado correctamente.")

    def listar_destinos(self):
        print("\n--- DESTINOS DISPONIBLES ---")
        destinos = self.destino_dao.listar_todos()
        if not destinos:
            print("No hay destinos registrados.")
            return destinos
        for d in destinos:
            print(d)
        return destinos

    def admin_actualizar_destino(self):
        destinos = self.listar_destinos()
        if not destinos:
            return
        try:
            id_dest = int(input("\nID del destino a modificar: ").strip())
            nombre = input("Nuevo nombre: ").strip()
            pais = input("Nuevo país: ").strip()
            ciudad = input("Nueva ciudad: ").strip()
            descripcion = input("Nueva descripción: ").strip()
            actividades = input("Nuevas actividades: ").strip()
            costo = float(input("Nuevo costo base por día ($): ").strip())
        except ValueError:
            print("[ERROR] Datos numéricos inválidos.")
            return

        destino = Destino(nombre, pais, ciudad, descripcion, actividades, costo, id_destino=id_dest)
        if self.destino_dao.actualizar(destino):
            print("[OK] Destino actualizado.")
        else:
            print("[ERROR] No se encontró el destino indicado.")

    def admin_eliminar_destino(self):
        destinos = self.listar_destinos()
        if not destinos:
            return
        try:
            id_dest = int(input("\nID del destino a eliminar: ").strip())
        except ValueError:
            print("[ERROR] ID inválido.")
            return
        if self.destino_dao.eliminar(id_dest):
            print("[OK] Destino eliminado (desactivado).")
        else:
            print("[ERROR] No se pudo eliminar el destino.")

    def admin_crear_paquete(self):
        destinos = self.listar_destinos()
        if not destinos:
            print("[AVISO] Debe registrar al menos un destino primero.")
            return

        print("\n--- CREAR PAQUETE TURÍSTICO ---")
        nombre = input("Nombre del paquete: ").strip()
        fecha_inicio = input("Fecha inicio (YYYY-MM-DD): ").strip()
        fecha_fin = input("Fecha fin (YYYY-MM-DD): ").strip()
        if not (Validators.validar_fecha(fecha_inicio) and Validators.validar_fecha(fecha_fin)):
            print("[ERROR] Formato de fecha inválido. Use YYYY-MM-DD.")
            return

        try:
            cupos = int(input("Cupos disponibles: ").strip())
            ids_str = input("IDs de destinos separados por coma (ej: 1,2): ").strip()
            ids_elegidos = [int(x.strip()) for x in ids_str.split(",") if x.strip()]
        except ValueError:
            print("[ERROR] Cupos o IDs inválidos.")
            return

        mapa_destinos = {d.id_destino: d for d in destinos}
        destinos_seleccionados = [mapa_destinos[i] for i in ids_elegidos if i in mapa_destinos]
        if not destinos_seleccionados:
            print("[ERROR] Ninguno de los IDs ingresados corresponde a un destino activo.")
            return

        paquete = PaqueteTuristico(nombre, fecha_inicio, fecha_fin, cupos, destinos=destinos_seleccionados)
        costo_calculado = paquete.calcular_costo_total()
        print(f"Costo total calculado automáticamente por persona (incl. margen 15%): ${costo_calculado:,.0f}")

        if self.paquete_dao.crear_con_destinos(paquete, [d.id_destino for d in destinos_seleccionados]):
            print("[OK] Paquete turístico creado y asociado a sus destinos.")

    def listar_paquetes(self):
        print("\n--- PAQUETES TURÍSTICOS VIGENTES ---")
        paquetes = self.paquete_dao.listar_activos()
        if not paquetes:
            print("No hay paquetes disponibles.")
            return paquetes
        for p in paquetes:
            print(p)
        return paquetes

    def admin_anular_paquete(self):
        paquetes = self.listar_paquetes()
        if not paquetes:
            return
        try:
            id_paq = int(input("\nID del paquete a anular: ").strip())
        except ValueError:
            print("[ERROR] ID inválido.")
            return
        if self.paquete_dao.anular(id_paq):
            print("[OK] Paquete anulado correctamente.")
        else:
            print("[ERROR] No se encontró el paquete.")

    def admin_ver_reservas(self):
        print("\n--- HISTORIAL GLOBAL DE RESERVAS ---")
        reservas = self.reserva_dao.listar_todas()
        if not reservas:
            print("No existen reservas registradas.")
            return
        for r in reservas:
            print(
                f"Reserva #{r['id_reserva']} | Cliente: {r['cliente']} ({r['email']}) | "
                f"Paquete: {r['paquete']} | Pasajeros: {r['cantidad_pasajeros']} | "
                f"Total: ${float(r['monto_total']):,.0f} | Estado: {r['estado']}"
            )

    def menu_cliente(self):
        print(f"Portal Cliente | Sesión: {self.usuario_actual.nombre}")
        print("1. Ver Destinos Disponibles")
        print("2. Ver Paquetes Turísticos y Cupos")
        print("3. Realizar Reserva")
        print("4. Consultar Mis Reservas")
        print("5. Cancelar Reserva Activa")
        print("6. Cerrar Sesión")
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "1":
            self.listar_destinos()
        elif opcion == "2":
            self.listar_paquetes()
        elif opcion == "3":
            self.cliente_realizar_reserva()
        elif opcion == "4":
            self.cliente_ver_historial()
        elif opcion == "5":
            self.cliente_cancelar_reserva()
        elif opcion == "6":
            self.usuario_actual = None
            print("[OK] Sesión cerrada.")
        else:
            print("[ERROR] Opción inválida.")

    def cliente_realizar_reserva(self):
        paquetes = self.listar_paquetes()
        if not paquetes:
            return
        try:
            id_paq = int(input("\nIngrese el ID del paquete a reservar: ").strip())
            pasajeros = int(input("Cantidad de pasajeros: ").strip())
            if pasajeros <= 0:
                raise ValueError
        except ValueError:
            print("[ERROR] Datos inválidos.")
            return

        paquete_sel = next((p for p in paquetes if p.id_paquete == id_paq), None)
        if not paquete_sel:
            print("[ERROR] Paquete no encontrado.")
            return

        monto_total = round(paquete_sel.costo_total * pasajeros, 2)
        print(f"Monto total a pagar por {pasajeros} pasajero(s): ${monto_total:,.0f}")
        confirmar = input("¿Confirmar reserva? (S/N): ").strip().upper()
        if confirmar != "S":
            print("Operación cancelada.")
            return

        reserva = Reserva(
            id_usuario=self.usuario_actual.id_usuario,
            id_paquete=id_paq,
            cantidad_pasajeros=pasajeros,
            monto_total=monto_total,
        )
        if self.reserva_dao.crear(reserva):
            print("[OK] ¡Reserva confirmada exitosamente!")

    def cliente_ver_historial(self):
        print("\n--- MIS RESERVAS ---")
        historial = self.reserva_dao.obtener_por_usuario(self.usuario_actual.id_usuario)
        if not historial:
            print("Aún no tienes reservas registradas.")
            return historial
        for r in historial:
            print(
                f"Reserva #{r['id_reserva']} | Paquete: {r['paquete']} | "
                f"Pasajeros: {r['cantidad_pasajeros']} | Total: ${float(r['monto_total']):,.0f} | "
                f"Estado: {r['estado']} | Fecha: {r['fecha_reserva']}"
            )
        return historial

    def cliente_cancelar_reserva(self):
        historial = self.cliente_ver_historial()
        if not historial:
            return
        try:
            id_res = int(input("\nID de la reserva a cancelar: ").strip())
        except ValueError:
            print("[ERROR] ID inválido.")
            return
        if self.reserva_dao.cancelar(id_res, self.usuario_actual.id_usuario):
            print("[OK] Reserva cancelada y cupos liberados.")
        else:
            print("[ERROR] No se pudo cancelar (verifique que el ID sea suyo y esté CONFIRMADA).")


if __name__ == "__main__":
    app = SistemaViajesAventura()
    app.ejecutar()
