import hashlib
import os
from database import SessionLocal, engine
from models import Base, Ingrediente, Receta, RecetaIngrediente, Usuario


def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    hashed = hashlib.sha256((password + salt).encode("utf-8")).hexdigest()
    return f"{salt}:{hashed}"


db = SessionLocal()

try:
    print("Recreando las tablas de la base de datos...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    print("Insertando usuarios por defecto...")
    admin_user = Usuario(
        username="admin",
        hashed_password=hash_password("admin123"),
        role="admin"
    )
    guest_user = Usuario(
        username="invitado",
        hashed_password=hash_password("invitado123"),
        role="invitado"
    )
    db.add_all([admin_user, guest_user])
    db.commit()

    print("Insertando ingredientes...")
    harina = Ingrediente(id=1, nombre="Harina de Trigo", costo=0.20, comentarios="Harina base 000 / de fuerza")
    agua = Ingrediente(id=2, nombre="Agua", costo=0.00, comentarios="Agua de la llave / purificada")
    levadura = Ingrediente(id=3, nombre="Levadura", costo=4.60, comentarios="Levadura seca o fresca adaptada")
    sal = Ingrediente(id=4, nombre="Sal", costo=0.25, comentarios="Sal de mesa fina")
    azucar = Ingrediente(id=5, nombre="Azúcar", costo=0.30, comentarios="Azúcar blanca refinada")
    mantequilla = Ingrediente(id=6, nombre="Mantequilla", costo=0.70, comentarios="Mantequilla sin sal")
    leche = Ingrediente(id=7, nombre="Leche en Polvo", costo=0.70, comentarios="")
    huevos = Ingrediente(id=8, nombre="Huevos", costo=0.70, comentarios="")
    anis = Ingrediente(id=9, nombre="Semillas de Anis", costo=0.70, comentarios="")

    db.add_all([harina, agua, levadura, sal, azucar, mantequilla, leche, huevos, anis])
    db.commit()

    print("Insertando receta de prueba (Fórmula Panadera)...")
    receta = Receta(
        id=1,
        nombre="Tunjitas de Anis",
        descripcion="Fórmula clásica IEPAN",
        fermentacion_inicial=60,
        fermentacion_final=60,
        descanso_mesa=15,
        temperatura_horneado=180,
        tiempo_horneado=20,
        barniz_corte="Corte en cruz, huevo batido + azúcar"
    )
    db.add(receta)
    db.commit()

    print("Asociando ingredientes y porcentajes a la receta...")
    ingredientes_receta = [
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=harina.id, porcentaje=100.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=agua.id, porcentaje=40.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=levadura.id, porcentaje=4.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=sal.id, porcentaje=1.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=azucar.id, porcentaje=25.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=mantequilla.id, porcentaje=6.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=huevos.id, porcentaje=5.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=leche.id, porcentaje=1.00),
        RecetaIngrediente(receta_id=receta.id, ingrediente_id=anis.id, porcentaje=2.00),
    ]
    db.add_all(ingredientes_receta)
    db.commit()
    
    print("Base de datos recreada y sembrada con éxito.")

except Exception as e:
    db.rollback()
    print(f"Error al sembrar la base de datos: {e}")
finally:
    db.close()
