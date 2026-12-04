"""Conexão com o banco SQLite e criação das tabelas."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ARQUIVO_SCHEMA = PASTA / "schema.sql"
BANCO_PADRAO = PASTA / "biblioteca.db"


def inicializar_banco(caminho=BANCO_PADRAO):
    """Cria as tabelas (se ainda não existirem) a partir do schema.sql."""
    conn = sqlite3.connect(caminho)
    try:
        conn.executescript(ARQUIVO_SCHEMA.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()


@contextmanager
def conexao(caminho=BANCO_PADRAO):
    """Abre uma conexão como transação: confirma (commit) se tudo der certo
    e desfaz (rollback) se ocorrer qualquer erro."""
    conn = sqlite3.connect(caminho)
    conn.row_factory = sqlite3.Row           # permite acessar colunas pelo nome
    conn.execute("PRAGMA foreign_keys = ON")  # ativa as chaves estrangeiras
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
