import bleach
from pydantic import BaseModel, field_validator


class UsuarioQuery(BaseModel):
    nome: str = ""


class UsuarioCreate(BaseModel):
    nome: str
    email: str
    senha: str

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, value):
        value = bleach.clean(value.strip(), tags=[], strip=True)  # remove tags HTML (XSS)
        if not value:
            raise ValueError("é obrigatório")
        if len(value) > 100:
            raise ValueError("deve ter no máximo 100 caracteres")
        return value

    @field_validator("email")
    @classmethod
    def validar_email(cls, value):
        value = value.strip().lower()
        if "@" not in value or "." not in value or len(value) > 150:
            raise ValueError("deve ser um email válido")
        return value

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, value):
        if len(value) < 6:
            raise ValueError("deve ter pelo menos 6 caracteres")
        return value


class UsuarioLogin(BaseModel):
    email: str
    senha: str

    @field_validator("email")
    @classmethod
    def validar_email(cls, value):
        return value.strip().lower()
