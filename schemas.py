from pydantic import BaseModel

class IngredienteCreate(BaseModel):
    nombre: str
    costo: float
    comentarios: str | None = None


class IngredienteUpdate(BaseModel):
    nombre: str
    costo: float
    comentarios: str | None = None


class IngredienteResponse(BaseModel):
    id: int
    nombre: str
    costo: float
    comentarios: str | None = None

    class Config:
        from_attributes = True


class RecetaIngredienteCreate(BaseModel):
    ingrediente_id: int
    porcentaje: float


class RecetaIngredienteResponse(BaseModel):
    id: int
    ingrediente_id: int
    porcentaje: float
    ingrediente: IngredienteResponse

    class Config:
        from_attributes = True


class RecetaCreate(BaseModel):
    nombre: str
    descripcion: str | None = None
    fermentacion_inicial: int | None = None
    fermentacion_final: int | None = None
    descanso_mesa: int | None = None
    temperatura_horneado: int | None = None
    tiempo_horneado: int | None = None
    barniz_corte: str | None = None
    ingredientes: list[RecetaIngredienteCreate]


class RecetaResponse(BaseModel):
    id: int
    nombre: str
    descripcion: str | None = None
    fermentacion_inicial: int | None = None
    fermentacion_final: int | None = None
    descanso_mesa: int | None = None
    temperatura_horneado: int | None = None
    tiempo_horneado: int | None = None
    barniz_corte: str | None = None
    ingredientes: list[RecetaIngredienteResponse]

    class Config:
        from_attributes = True


class UsuarioCreate(BaseModel):
    username: str
    password: str
    role: str  # 'admin' or 'invitado'


class UsuarioLogin(BaseModel):
    username: str
    password: str


class UsuarioResponse(BaseModel):
    id: int
    username: str
    role: str

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    token: str
    username: str
    role: str


class UsuarioChangePassword(BaseModel):
    current_password: str
    new_password: str

