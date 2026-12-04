"""Testes da API REST usando o cliente de testes do Flask."""
import os
import tempfile
import unittest

from api import criar_app


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.c = criar_app(os.path.join(tempfile.mkdtemp(), "api.db")).test_client()

    def test_fluxo_completo(self):
        r = self.c.post("/api/livros", json={"titulo": "O Cortiço", "autor": "Aluísio Azevedo",
                                             "ano": 1890, "copias": 1})
        self.assertEqual(r.status_code, 201)
        r = self.c.post("/api/usuarios", json={"identificacao": "1", "nome": "Ana", "contato": "a@a.com"})
        self.assertEqual(r.status_code, 201)
        r = self.c.post("/api/emprestimos", json={"livro_id": 1, "identificacao": "1"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.c.get("/api/livros/disponiveis").get_json(), [])
        self.assertEqual(len(self.c.get("/api/emprestimos").get_json()), 1)
        r = self.c.post("/api/devolucoes", json={"livro_id": "1", "identificacao": "1"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(self.c.get("/api/livros/disponiveis").get_json()), 1)

    def test_codigos_de_erro(self):
        self.assertEqual(self.c.post("/api/livros", json={}).status_code, 400)
        self.assertEqual(self.c.post("/api/emprestimos",
                                     json={"livro_id": 9, "identificacao": "1"}).status_code, 404)
        self.c.post("/api/usuarios", json={"identificacao": "1", "nome": "A", "contato": "c"})
        self.assertEqual(self.c.post("/api/usuarios",
                                     json={"identificacao": "1", "nome": "B", "contato": "c"}).status_code, 409)

    def test_busca_por_parametros(self):
        self.c.post("/api/livros", json={"titulo": "Iracema", "autor": "José de Alencar", "ano": 1865, "copias": 2})
        self.assertEqual(len(self.c.get("/api/livros?autor=alencar").get_json()), 1)
        self.assertEqual(len(self.c.get("/api/livros?titulo=xyz").get_json()), 0)

    def test_front_end_servido(self):
        r = self.c.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Biblioteca", r.get_data(as_text=True))
        self.assertEqual(self.c.get("/js/app.js").status_code, 200)


if __name__ == "__main__":
    unittest.main()
