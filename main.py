from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import hashlib
import os

from models import Ingrediente, Receta, RecetaIngrediente, Usuario
from dependencies import get_db
from schemas import (
    IngredienteCreate, 
    IngredienteUpdate, 
    IngredienteResponse, 
    RecetaCreate, 
    RecetaResponse,
    UsuarioCreate,
    UsuarioLogin,
    UsuarioResponse,
    TokenResponse,
    UsuarioChangePassword
)

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- SEGURIDAD Y TOKEN AUXILIARES ---

SECRET_KEY = "masamadre-secreto-super-seguro"


def hash_password(password: str, salt: str = None) -> str:
    if not salt:
        salt = os.urandom(16).hex()
    hashed = hashlib.sha256((password + salt).encode("utf-8")).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, hashed = stored.split(":")
        expected = hash_password(password, salt)
        return expected == stored
    except Exception:
        return False


def generate_token(username: str, role: str) -> str:
    signature = hashlib.sha256((username + role + SECRET_KEY).encode("utf-8")).hexdigest()
    return f"{username}:{role}:{signature}"


def verify_token(token: str) -> dict | None:
    try:
        parts = token.split(":")
        if len(parts) != 3:
            return None
        username, role, signature = parts
        expected_signature = hashlib.sha256((username + role + SECRET_KEY).encode("utf-8")).hexdigest()
        if signature == expected_signature:
            return {"username": username, "role": role}
    except Exception:
        pass
    return None


# --- DEPENDENCIAS DE SEGURIDAD ---

def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Falta el token de sesión. Inicie sesión nuevamente."
        )
    token = authorization.split(" ")[1]
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión inválida o expirada. Inicie sesión nuevamente."
        )
    user = db.query(Usuario).filter(Usuario.username == payload["username"]).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado en el sistema."
        )
    return user


def get_admin_user(current_user: Usuario = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado: Se requieren permisos de administrador."
        )
    return current_user


# --- ENDPOINTS AUTH ---

@app.post("/auth/register", response_model=UsuarioResponse)
def registrar_usuario(data: UsuarioCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing = db.query(Usuario).filter(Usuario.username == data.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El nombre de usuario ya está registrado."
        )
    if data.role not in ["admin", "invitado"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rol inválido. Debe ser 'admin' o 'invitado'."
        )
        
    hashed = hash_password(data.password)
    user = Usuario(
        username=data.username,
        hashed_password=hashed,
        role=data.role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=TokenResponse)
def login(data: UsuarioLogin, db: Session = Depends(get_db)):
    user = db.query(Usuario).filter(Usuario.username == data.username).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario o contraseña incorrectos."
        )
        
    token = generate_token(user.username, user.role)
    return {
        "token": token,
        "username": user.username,
        "role": user.role
    }


@app.get("/auth/me", response_model=UsuarioResponse)
def obtener_perfil_activo(current_user: Usuario = Depends(get_current_user)):
    return current_user


@app.post("/auth/change-password")
def cambiar_contrasena(
    data: UsuarioChangePassword,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(get_admin_user)
):
    # Verify current password
    if not verify_password(data.current_password, admin_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña actual es incorrecta."
        )
    
    # Hash and update new password
    admin_user.hashed_password = hash_password(data.new_password)
    db.commit()
    return {"message": "Contraseña actualizada exitosamente."}


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Calculadora de Masas API"}


# --- INGREDIENTES CRUD ---

@app.get("/ingredientes", response_model=list[IngredienteResponse])
def listar_ingredientes(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    ingredientes = db.query(Ingrediente).all()
    return ingredientes


@app.get("/ingredientes/{id}", response_model=IngredienteResponse)
def obtener_ingrediente(
    id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    ingrediente = (
        db.query(Ingrediente)
        .filter(Ingrediente.id == id)
        .first()
    )
    if not ingrediente:
        raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
    return ingrediente


@app.post("/ingredientes", response_model=IngredienteResponse)
def crear_ingrediente(
    data: IngredienteCreate,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(get_admin_user)
):
    ingrediente = Ingrediente(
        nombre=data.nombre,
        costo=data.costo,
        comentarios=data.comentarios
    )
    db.add(ingrediente)
    db.commit()
    db.refresh(ingrediente)
    return ingrediente


@app.put("/ingredientes/{id}", response_model=IngredienteResponse)
def actualizar_ingrediente(
    id: int,
    data: IngredienteUpdate,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(get_admin_user)
):
    ingrediente = (
        db.query(Ingrediente)
        .filter(Ingrediente.id == id)
        .first()
    )
    if not ingrediente:
        raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
    
    ingrediente.nombre = data.nombre
    ingrediente.costo = data.costo
    ingrediente.comentarios = data.comentarios
    
    db.commit()
    db.refresh(ingrediente)
    return ingrediente


@app.delete("/ingredientes/{id}")
def eliminar_ingrediente(
    id: int,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(get_admin_user)
):
    ingrediente = (
        db.query(Ingrediente)
        .filter(Ingrediente.id == id)
        .first()
    )
    if not ingrediente:
        raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
    
    # Check if this ingredient is used in any recipes
    is_used = db.query(RecetaIngrediente).filter(RecetaIngrediente.ingrediente_id == id).first()
    if is_used:
        raise HTTPException(
            status_code=400, 
            detail="No se puede eliminar el ingrediente porque está siendo usado en una o más recetas."
        )

    db.delete(ingrediente)
    db.commit()
    return {"message": "Ingrediente eliminado exitosamente"}


# --- RECETAS CRUD ---

@app.get("/recetas", response_model=list[RecetaResponse])
def listar_recetas(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    recetas = db.query(Receta).all()
    return recetas


@app.get("/recetas/{id}", response_model=RecetaResponse)
def obtener_receta(
    id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    receta = (
        db.query(Receta)
        .filter(Receta.id == id)
        .first()
    )
    if not receta:
        raise HTTPException(status_code=404, detail="Receta no encontrada")
    return receta


@app.post("/recetas", response_model=RecetaResponse)
def crear_receta(
    data: RecetaCreate,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(get_admin_user)
):
    receta = Receta(
        nombre=data.nombre,
        descripcion=data.descripcion,
        fermentacion_inicial=data.fermentacion_inicial,
        fermentacion_final=data.fermentacion_final,
        descanso_mesa=data.descanso_mesa,
        temperatura_horneado=data.temperatura_horneado,
        tiempo_horneado=data.tiempo_horneado,
        barniz_corte=data.barniz_corte
    )
    db.add(receta)
    db.commit()
    db.refresh(receta)

    for ing in data.ingredientes:
        receta_ing = RecetaIngrediente(
            receta_id=receta.id,
            ingrediente_id=ing.ingrediente_id,
            porcentaje=ing.porcentaje
        )
        db.add(receta_ing)
    
    db.commit()
    db.refresh(receta)
    return receta


@app.put("/recetas/{id}", response_model=RecetaResponse)
def actualizar_receta(
    id: int,
    data: RecetaCreate,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(get_admin_user)
):
    receta = (
        db.query(Receta)
        .filter(Receta.id == id)
        .first()
    )
    if not receta:
        raise HTTPException(status_code=404, detail="Receta no encontrada")

    receta.nombre = data.nombre
    receta.descripcion = data.descripcion
    receta.fermentacion_inicial = data.fermentacion_inicial
    receta.fermentacion_final = data.fermentacion_final
    receta.descanso_mesa = data.descanso_mesa
    receta.temperatura_horneado = data.temperatura_horneado
    receta.tiempo_horneado = data.tiempo_horneado
    receta.barniz_corte = data.barniz_corte

    # Clear old ingredients
    db.query(RecetaIngrediente).filter(RecetaIngrediente.receta_id == id).delete()

    # Add new ones
    for ing in data.ingredientes:
        receta_ing = RecetaIngrediente(
            receta_id=receta.id,
            ingrediente_id=ing.ingrediente_id,
            porcentaje=ing.porcentaje
        )
        db.add(receta_ing)

    db.commit()
    db.refresh(receta)
    return receta


@app.delete("/recetas/{id}")
def eliminar_receta(
    id: int,
    db: Session = Depends(get_db),
    admin_user: Usuario = Depends(get_admin_user)
):
    receta = (
        db.query(Receta)
        .filter(Receta.id == id)
        .first()
    )
    if not receta:
        raise HTTPException(status_code=404, detail="Receta no encontrada")

    db.delete(receta)
    db.commit()
    return {"message": "Receta eliminada exitosamente"}