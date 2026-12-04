"""Inicia o servidor: python executar_api.py  ->  http://localhost:5000"""
from api import criar_app

if __name__ == "__main__":
    criar_app().run(host="127.0.0.1", port=5000, debug=True)
