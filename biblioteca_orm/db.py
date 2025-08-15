# db.py (fragmento)

from __future__ import annotations
import os
from dataclasses import dataclass
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from dotenv import load_dotenv

from models import Base

load_dotenv()

@dataclass
class DBConfig:
    """
    Forzamos credenciales por defecto a bibliouser/bibliopass.
    Si .env está presente, lo puede sobrescribir.
    """
    user: str = os.getenv("DB_USER", "bibliouser")
    password: str = os.getenv("DB_PASS", "bibliopass")
    host: str = os.getenv("DB_HOST", "127.0.0.1")
    port: str = os.getenv("DB_PORT", "3306")
    database: str = os.getenv("DB_NAME", "biblioteca")

    @property
    def url(self) -> str:
        return f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}?charset=utf8mb4"

def ensure_database_exists(cfg: DBConfig) -> None:
    """
    Crea la base si el usuario tiene permiso. Si no, ignora y seguimos
    (asumimos que la base ya existe).
    """
    try:
        server_url = f"mysql+pymysql://{cfg.user}:{cfg.password}@{cfg.host}:{cfg.port}/?charset=utf8mb4"
        server_engine = create_engine(server_url, pool_pre_ping=True)
        with server_engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{cfg.database}` DEFAULT CHARACTER SET utf8mb4"))
            conn.commit()
    except Exception as e:
        # Sin permisos para CREATE DATABASE → lo ignoramos en dev
        print(f"[WARN] No se pudo crear/verificar la BD automáticamente: {e}")

def get_engine_and_session() -> tuple:
    cfg = DBConfig()

    # DEBUG: ver con qué está intentando conectar
    print(f"[DB CFG] user={cfg.user} host={cfg.host} port={cfg.port} db={cfg.database}")

    # Si tu usuario no tiene permiso para crear BD y ya la creaste a mano,
    # puedes comentar la siguiente línea.
    ensure_database_exists(cfg)

    engine = create_engine(cfg.url, echo=False, pool_pre_ping=True)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    return engine, SessionLocal
