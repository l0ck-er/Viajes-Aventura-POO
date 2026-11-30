from datetime import datetime
from models.destino import Destino


class PaqueteTuristico:
    def __init__(
        self,
        nombre: str,
        fecha_inicio: str,
        fecha_fin: str,
        cupos_disponibles: int,
        destinos: list[Destino] | None = None,
        costo_total: float = 0.0,
        activo: bool = True,
        id_paquete: int | None = None,
    ):
        self.__id_paquete = id_paquete
        self.__nombre = nombre
        self.__fecha_inicio = fecha_inicio
        self.__fecha_fin = fecha_fin
        self.__cupos_disponibles = int(cupos_disponibles)
        self.__destinos = destinos if destinos is not None else []
        self.__costo_total = float(costo_total)
        self.__activo = activo

    @property
    def id_paquete(self) -> int | None:
        return self.__id_paquete

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def fecha_inicio(self) -> str:
        return self.__fecha_inicio

    @property
    def fecha_fin(self) -> str:
        return self.__fecha_fin

    @property
    def cupos_disponibles(self) -> int:
        return self.__cupos_disponibles

    @property
    def destinos(self) -> list[Destino]:
        return self.__destinos

    @property
    def costo_total(self) -> float:
        return self.__costo_total

    @property
    def activo(self) -> bool:
        return self.__activo

    def calcular_dias(self) -> int:
        f_ini = datetime.strptime(self.__fecha_inicio, "%Y-%m-%d")
        f_fin = datetime.strptime(self.__fecha_fin, "%Y-%m-%d")
        dias = (f_fin - f_ini).days
        return max(1, dias)

    def calcular_costo_total(self, margen: float = 1.15) -> float:
        dias = self.calcular_dias()
        suma_diaria = sum(d.costo_base_dia for d in self.__destinos)
        self.__costo_total = round(suma_diaria * dias * margen, 2)
        return self.__costo_total

    def __str__(self) -> str:
        nombres_dest = ", ".join(d.nombre for d in self.__destinos) or "Sin destinos"
        return (
            f"[{self.__id_paquete}] {self.__nombre} | {self.__fecha_inicio} al {self.__fecha_fin} | "
            f"Cupos: {self.__cupos_disponibles} | Precio p/p: ${self.__costo_total:,.0f} | Destinos: {nombres_dest}"
        )
