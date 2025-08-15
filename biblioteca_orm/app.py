# app.py
from __future__ import annotations
from typing import Optional, List
from contextlib import contextmanager

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from db import get_engine_and_session
from models import Libro

# Inicializa engine y fábrica de sesiones
engine, SessionLocal = get_engine_and_session()

# Helper de manejo de sesión (commit/rollback/cierre)
@contextmanager
def session_scope():
    s = SessionLocal()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()

# ------------------- Operaciones CRUD -------------------

def agregar_libro(titulo: str, autor: str, genero: str, leido: bool = False) -> None:
    try:
        with session_scope() as s:
            s.add(Libro(titulo=titulo.strip(), autor=autor.strip(), genero=genero.strip(), leido=leido))
        print("✅ Libro agregado correctamente.")
    except SQLAlchemyError as e:
        print(f"❌ Error al agregar libro: {e}")

def actualizar_libro(libro_id: int, *, titulo: Optional[str] = None,
                     autor: Optional[str] = None, genero: Optional[str] = None,
                     leido: Optional[bool] = None) -> None:
    try:
        with session_scope() as s:
            libro = s.get(Libro, libro_id)
            if not libro:
                print("⚠️  Libro no encontrado.")
                return
            if titulo is not None and titulo.strip():
                libro.titulo = titulo.strip()
            if autor is not None and autor.strip():
                libro.autor = autor.strip()
            if genero is not None and genero.strip():
                libro.genero = genero.strip()
            if leido is not None:
                libro.leido = bool(leido)
        print("✅ Libro actualizado.")
    except SQLAlchemyError as e:
        print(f"❌ Error al actualizar: {e}")

def eliminar_libro(libro_id: int) -> None:
    try:
        with session_scope() as s:
            libro = s.get(Libro, libro_id)
            if not libro:
                print("⚠️  Libro no encontrado.")
                return
            s.delete(libro)
        print("🗑️  Libro eliminado.")
    except SQLAlchemyError as e:
        print(f"❌ Error al eliminar: {e}")

def listar_libros() -> None:
    try:
        with session_scope() as s:
            result = s.execute(select(Libro).order_by(Libro.id)).scalars().all()
        if not result:
            print("No hay libros registrados.")
            return
        print("\nID | TÍTULO                              | AUTOR                 | GÉNERO          | ESTADO")
        print("-"*95)
        for l in result:
            estado = "Leído" if l.leido else "No leído"
            print(f"{l.id:>2} | {l.titulo[:34]:<34} | {l.autor[:20]:<20} | {l.genero[:14]:<14} | {estado}")
        print()
    except SQLAlchemyError as e:
        print(f"❌ Error al listar: {e}")

def buscar_libros(texto: str, campo: str = "titulo") -> None:
    try:
        texto = f"%{texto.strip()}%"
        with session_scope() as s:
            if campo == "autor":
                q = select(Libro).where(Libro.autor.like(texto)).order_by(Libro.id)
            elif campo == "genero":
                q = select(Libro).where(Libro.genero.like(texto)).order_by(Libro.id)
            else:
                q = select(Libro).where(Libro.titulo.like(texto)).order_by(Libro.id)
            result: List[Libro] = s.execute(q).scalars().all()
        if not result:
            print("Sin coincidencias.")
            return
        for l in result:
            print(l)
    except SQLAlchemyError as e:
        print(f"❌ Error en búsqueda: {e}")

# ------------------- Menú CLI -------------------

def input_bool(prompt: str) -> bool:
    val = input(prompt + " [s/n]: ").strip().lower()
    return val in ("s", "si", "sí", "y", "yes", "1", "true")

def menu():
    opciones = {
        "1": "Agregar nuevo libro",
        "2": "Actualizar información de un libro",
        "3": "Eliminar libro existente",
        "4": "Ver listado de libros",
        "5": "Buscar libros (por título / autor / género)",
        "6": "Salir"
    }
    while True:
        print("\n=== BIBLIOTECA (MariaDB + SQLAlchemy) ===")
        for k, v in opciones.items():
            print(f"{k}. {v}")
        op = input("Elige una opción: ").strip()

        if op == "1":
            titulo = input("Título: ")
            autor = input("Autor: ")
            genero = input("Género: ")
            leido = input_bool("¿Leído?")
            agregar_libro(titulo, autor, genero, leido)

        elif op == "2":
            try:
                libro_id = int(input("ID del libro a actualizar: "))
            except ValueError:
                print("ID inválido.")
                continue
            print("Deja el campo vacío para NO modificarlo.")
            titulo = input("Nuevo título: ")
            autor = input("Nuevo autor: ")
            genero = input("Nuevo género: ")
            leido_raw = input("Nuevo estado (leído: s/n, vacío = sin cambio): ").strip().lower()
            leido = None
            if leido_raw in ("s", "si", "sí", "y", "yes", "1", "true", "n", "no", "0", "false"):
                leido = leido_raw in ("s", "si", "sí", "y", "yes", "1", "true")
            actualizar_libro(libro_id, titulo=titulo or None, autor=autor or None,
                             genero=genero or None, leido=leido)

        elif op == "3":
            try:
                libro_id = int(input("ID del libro a eliminar: "))
            except ValueError:
                print("ID inválido.")
                continue
            eliminar_libro(libro_id)

        elif op == "4":
            listar_libros()

        elif op == "5":
            campo = input("Campo (titulo/autor/genero) [titulo]: ").strip().lower() or "titulo"
            texto = input(f"Texto a buscar en {campo}: ")
            buscar_libros(texto, campo)

        elif op == "6":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    menu()
