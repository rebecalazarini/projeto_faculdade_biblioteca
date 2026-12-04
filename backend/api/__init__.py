"""Criação da aplicação Flask (API + entrega dos arquivos do front-end)."""
from pathlib import Path

from flask import Flask

from api.rotas import api
from banco.conexao import BANCO_PADRAO
from servicos.biblioteca import Biblioteca

PASTA_WEB = Path(__file__).resolve().parents[2] / "web"


def criar_app(caminho_db=BANCO_PADRAO):
    app = Flask(__name__, static_folder=str(PASTA_WEB), static_url_path="")
    app.json.ensure_ascii = False  # mantém acentos no JSON
    app.config["BIBLIOTECA"] = Biblioteca(caminho_db)
    app.register_blueprint(api, url_prefix="/api")

    @app.get("/")
    def pagina_inicial():
        return app.send_static_file("index.html")

    @app.after_request
    def liberar_cors(resposta):
        # Permite abrir o front-end em outra origem (ex.: arquivo local)
        resposta.headers["Access-Control-Allow-Origin"] = "*"
        resposta.headers["Access-Control-Allow-Headers"] = "Content-Type"
        resposta.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        return resposta

    return app
