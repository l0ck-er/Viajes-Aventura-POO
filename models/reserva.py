class Reserva:
    def __init__(
        self,
        id_usuario: int,
        id_paquete: int,
        cantidad_pasajeros: int,
        monto_total: float,
        estado: str = "CONFIRMADA",
        fecha_reserva: str | None = None,
        id_reserva: int | None = None,
    ):
        self.__id_reserva = id_reserva
        self.__id_usuario = id_usuario
        self.__id_paquete = id_paquete
        self.__cantidad_pasajeros = int(cantidad_pasajeros)
        self.__monto_total = float(monto_total)
        self.__estado = estado
        self.__fecha_reserva = fecha_reserva

    @property
    def id_reserva(self) -> int | None:
        return self.__id_reserva

    @property
    def id_usuario(self) -> int:
        return self.__id_usuario

    @property
    def id_paquete(self) -> int:
        return self.__id_paquete

    @property
    def cantidad_pasajeros(self) -> int:
        return self.__cantidad_pasajeros

    @property
    def monto_total(self) -> float:
        return self.__monto_total

    @property
    def estado(self) -> str:
        return self.__estado

    @property
    def fecha_reserva(self) -> str | None:
        return self.__fecha_reserva
