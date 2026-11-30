class Destino:
    def __init__(
        self,
        nombre: str,
        pais: str,
        ciudad: str,
        descripcion: str,
        actividades: str,
        costo_base_dia: float,
        activo: bool = True,
        id_destino: int | None = None,
    ):
        self.__id_destino = id_destino
        self.__nombre = nombre
        self.__pais = pais
        self.__ciudad = ciudad
        self.__descripcion = descripcion
        self.__actividades = actividades
        self.__costo_base_dia = float(costo_base_dia)
        self.__activo = activo

    @property
    def id_destino(self) -> int | None:
        return self.__id_destino

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def pais(self) -> str:
        return self.__pais

    @property
    def ciudad(self) -> str:
        return self.__ciudad

    @property
    def descripcion(self) -> str:
        return self.__descripcion

    @property
    def actividades(self) -> str:
        return self.__actividades

    @property
    def costo_base_dia(self) -> float:
        return self.__costo_base_dia

    @property
    def activo(self) -> bool:
        return self.__activo

    def __str__(self) -> str:
        return f"[{self.__id_destino}] {self.__nombre} ({self.__ciudad}, {self.__pais}) - ${self.__costo_base_dia:,.0f}/día"
