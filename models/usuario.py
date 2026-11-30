class Usuario:
    def __init__(
        self,
        nombre: str,
        email: str,
        telefono: str,
        password_hash: str,
        rol: str = "CLIENTE",
        id_usuario: int | None = None,
    ):
        self.__id_usuario = id_usuario
        self.__nombre = nombre
        self.__email = email
        self.__telefono = telefono
        self.__password_hash = password_hash
        self.__rol = rol.upper()

    @property
    def id_usuario(self) -> int | None:
        return self.__id_usuario

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def email(self) -> str:
        return self.__email

    @property
    def telefono(self) -> str:
        return self.__telefono

    @property
    def password_hash(self) -> str:
        return self.__password_hash

    @property
    def rol(self) -> str:
        return self.__rol

    def es_admin(self) -> bool:
        return self.__rol == "ADMIN"
