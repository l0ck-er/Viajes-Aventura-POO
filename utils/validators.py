import re
from datetime import datetime


class Validators:
    @staticmethod
    def validar_email(email: str) -> bool:
        patron = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(patron, email.strip()))

    @staticmethod
    def validar_password(password: str) -> bool:
        return len(password) >= 8

    @staticmethod
    def validar_fecha(fecha_str: str) -> bool:
        try:
            datetime.strptime(fecha_str.strip(), "%Y-%m-%d")
            return True
        except ValueError:
            return False

    @staticmethod
    def validar_texto_no_vacio(texto: str) -> bool:
        return bool(texto and texto.strip())
