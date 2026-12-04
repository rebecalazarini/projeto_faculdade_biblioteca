"""Testes do serviço (regras de negócio + banco SQL).
Execute dentro da pasta backend:  python -m unittest discover -v
"""
import os
import tempfile
import unittest

from excecoes import *
from servicos.biblioteca import Biblioteca


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        self.arq = os.path.join(tempfile.mkdtemp(), "teste.db")  # banco temporário
        self.b = Biblioteca(self.arq)
        self.livro = self.b.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, 1)
        self.b.cadastrar_usuario("100", "Ana", "ana@email.com")
        self.b.cadastrar_usuario("200", "Bruno", "11 99999-0000")

    def copias(self, livro_id=1):
        return [l for l in self.b.listar_livros() if l.id == livro_id][0].copias_disponiveis

    def test_emprestimo_atualiza_copias(self):
        self.b.emprestar(1, "100")
        self.assertEqual(self.copias(), 0)

    def test_livro_indisponivel(self):
        self.b.emprestar(1, "100")
        with self.assertRaises(LivroIndisponivelError):
            self.b.emprestar(1, "200")

    def test_devolucao_atualiza_copias(self):
        self.b.emprestar(1, "100")
        self.b.devolver(1, "100")
        self.assertEqual(self.copias(), 1)

    def test_devolucao_sem_emprestimo(self):
        with self.assertRaises(EmprestimoNaoEncontradoError):
            self.b.devolver(1, "100")

    def test_livro_inexistente(self):
        with self.assertRaises(LivroNaoEncontradoError):
            self.b.emprestar(99, "100")

    def test_usuario_inexistente(self):
        with self.assertRaises(UsuarioNaoEncontradoError):
            self.b.emprestar(1, "999")

    def test_usuario_duplicado(self):
        with self.assertRaises(UsuarioDuplicadoError):
            self.b.cadastrar_usuario("100", "Outro", "x")

    def test_mesmo_livro_duas_vezes(self):
        self.b.cadastrar_livro("Outro", "Autor", 2000, 3)
        self.b.emprestar(2, "100")
        with self.assertRaises(EmprestimoDuplicadoError):
            self.b.emprestar(2, "100")

    def test_dados_invalidos(self):
        for args in [("", "X", 2000, 1), ("X", "Y", 2000, 0),
                     ("X", "Y", "abc", 1), ("X", "Y", 3000, 1)]:
            with self.assertRaises(DadosInvalidosError):
                self.b.cadastrar_livro(*args)
        with self.assertRaises(DadosInvalidosError):
            self.b.cadastrar_usuario("", "Nome", "x")

    def test_consultas(self):
        self.assertEqual(len(self.b.consultar(titulo="casmurro")), 1)
        self.assertEqual(len(self.b.consultar(autor="machado")), 1)
        self.assertEqual(len(self.b.consultar(ano="1899")), 1)
        self.assertEqual(self.b.consultar(titulo="inexistente"), [])
        with self.assertRaises(DadosInvalidosError):
            self.b.consultar()

    def test_sql_injection_nao_funciona(self):
        self.assertEqual(self.b.consultar(titulo="' OR '1'='1"), [])
        self.assertEqual(len(self.b.listar_livros()), 1)

    def test_relatorios(self):
        self.b.emprestar(1, "100")
        self.assertEqual(self.b.livros_disponiveis(), [])
        ativos = self.b.emprestimos_ativos()
        self.assertEqual(len(ativos), 1)
        self.assertEqual(ativos[0]["nome"], "Ana")
        self.assertEqual(len(self.b.lista_usuarios()), 2)

    def test_persistencia_no_banco(self):
        self.b.emprestar(1, "100")
        b2 = Biblioteca(self.arq)  # reabre o mesmo arquivo .db
        self.assertEqual(b2.listar_livros()[0].copias_disponiveis, 0)
        self.assertEqual(len(b2.emprestimos_ativos()), 1)


if __name__ == "__main__":
    unittest.main()
