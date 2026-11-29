from datetime import date, time

import bleach
from pydantic import BaseModel, PositiveInt, field_validator


class EventoQuery(BaseModel):
    nome: str = ""
    data: date | None = None
    usuario_id: PositiveInt | None = None
    page: PositiveInt = 1
    per_page: PositiveInt = 10

    @field_validator("per_page")
    @classmethod
    def validar_per_page(cls, value):
        if value > 100:
            raise ValueError("deve ser no máximo 100")
        return value


class EventoCreate(BaseModel):
    titulo: str
    local: str
    data: date
    hora: time | None = None
    descricao: str = ""

    @field_validator("titulo", "local")
    @classmethod
    def validar_obrigatorio(cls, value):
        value = bleach.clean(value.strip(), tags=[], strip=True)  # remove tags HTML (XSS)
        if not value:
            raise ValueError("é obrigatório")
        if len(value) > 120:
            raise ValueError("deve ter no máximo 120 caracteres")
        return value

    @field_validator("descricao")
    @classmethod
    def validar_descricao(cls, value):
        return bleach.clean(value.strip(), tags=[], strip=True)
