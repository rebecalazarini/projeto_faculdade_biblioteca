"""Regras de negócio da biblioteca. Toda a persistência é feita em SQL."""
import sqlite3

from banco.conexao import BANCO_PADRAO, conexao, inicializar_banco
from excecoes import (DadosInvalidosError, EmprestimoDuplicadoError,
                      EmprestimoNaoEncontradoError, LivroIndisponivelError,
                      LivroNaoEncontradoError, UsuarioDuplicadoError,
                      UsuarioNaoEncontradoError)
from modelos.entidades import Livro, Usuario, converter_id


class Biblioteca:
    """Camada de serviço: cadastros, empréstimos, consultas e relatórios."""

    def __init__(self, caminho_db=BANCO_PADRAO):
        self.caminho_db = caminho_db
        inicializar_banco(caminho_db)

    # ---------- Cadastros ----------
    def cadastrar_livro(self, titulo, autor, ano, copias):
        livro = Livro(titulo, autor, ano, copias)  # valida os dados
        with conexao(self.caminho_db) as conn:
            cur = conn.execute(
                "INSERT INTO livros (titulo, autor, ano, copias_total, copias_disponiveis) "
                "VALUES (?, ?, ?, ?, ?)",
                (livro.titulo, livro.autor, livro.ano, livro.copias_total,
                 livro.copias_disponiveis))
            livro.id = cur.lastrowid
        return livro

    def cadastrar_usuario(self, identificacao, nome, contato):
        usuario = Usuario(identificacao, nome, contato)
        try:
            with conexao(self.caminho_db) as conn:
                cur = conn.execute(
                    "INSERT INTO usuarios (identificacao, nome, contato) VALUES (?, ?, ?)",
                    (usuario.identificacao, usuario.nome, usuario.contato))
                usuario.id = cur.lastrowid
        except sqlite3.IntegrityError:  # violação do UNIQUE
            raise UsuarioDuplicadoError("Já existe usuário com essa identificação.")
        return usuario

    # ---------- Buscas internas ----------
    @staticmethod
    def _buscar_livro(conn, livro_id):
        linha = conn.execute("SELECT * FROM livros WHERE id = ?", (livro_id,)).fetchone()
        if linha is None:
            raise LivroNaoEncontradoError(f"Livro de código {livro_id} não encontrado.")
        return Livro.de_linha(linha)

    @staticmethod
    def _buscar_usuario(conn, identificacao):
        identificacao = str(identificacao).strip()
        linha = conn.execute("SELECT * FROM usuarios WHERE identificacao = ?",
                             (identificacao,)).fetchone()
        if linha is None:
            raise UsuarioNaoEncontradoError(f"Usuário '{identificacao}' não encontrado.")
        return Usuario.de_linha(linha)

    # ---------- Empréstimo e devolução ----------
    def emprestar(self, livro_id, identificacao):
        livro_id = converter_id(livro_id)
        with conexao(self.caminho_db) as conn:
            livro = self._buscar_livro(conn, livro_id)
            usuario = self._buscar_usuario(conn, identificacao)

            # 1) verifica disponibilidade antes de confirmar
            if not livro.esta_disponivel():
                raise LivroIndisponivelError(
                    f"'{livro.titulo}' não possui cópias disponíveis.")

            # 2) o mesmo usuário não pode pegar duas cópias do mesmo livro
            ja_tem = conn.execute(
                "SELECT 1 FROM emprestimos WHERE livro_id = ? AND usuario_id = ? "
                "AND data_devolucao IS NULL", (livro.id, usuario.id)).fetchone()
            if ja_tem:
                raise EmprestimoDuplicadoError(
                    "Este usuário já está com este livro emprestado.")

            # 3) atualiza o estoque (a condição evita ficar negativo)
            cur = conn.execute(
                "UPDATE livros SET copias_disponiveis = copias_disponiveis - 1 "
                "WHERE id = ? AND copias_disponiveis > 0", (livro.id,))
            if cur.rowcount == 0:
                raise LivroIndisponivelError(
                    f"'{livro.titulo}' não possui cópias disponíveis.")

            conn.execute("INSERT INTO emprestimos (livro_id, usuario_id) VALUES (?, ?)",
                         (livro.id, usuario.id))
            livro.copias_disponiveis -= 1
        return livro, usuario

    def devolver(self, livro_id, identificacao):
        livro_id = converter_id(livro_id)
        with conexao(self.caminho_db) as conn:
            livro = self._buscar_livro(conn, livro_id)
            usuario = self._buscar_usuario(conn, identificacao)
            emp = conn.execute(
                "SELECT id FROM emprestimos WHERE livro_id = ? AND usuario_id = ? "
                "AND data_devolucao IS NULL", (livro.id, usuario.id)).fetchone()
            if emp is None:
                raise EmprestimoNaoEncontradoError(
                    "Não há empréstimo ativo desse livro para este usuário.")
            conn.execute("UPDATE emprestimos SET data_devolucao = datetime('now','localtime') "
                         "WHERE id = ?", (emp["id"],))
            conn.execute("UPDATE livros SET copias_disponiveis = copias_disponiveis + 1 "
                         "WHERE id = ?", (livro.id,))
            livro.copias_disponiveis += 1
        return livro, usuario

    # ---------- Consultas ----------
    def listar_livros(self):
        with conexao(self.caminho_db) as conn:
            linhas = conn.execute("SELECT * FROM livros ORDER BY titulo").fetchall()
        return [Livro.de_linha(l) for l in linhas]

    def consultar(self, titulo=None, autor=None, ano=None):
        """Busca livros por título, autor e/ou ano (parte do texto basta)."""
        filtros, parametros = [], []
        if titulo and str(titulo).strip():
            filtros.append("titulo LIKE ?")
            parametros.append(f"%{str(titulo).strip()}%")
        if autor and str(autor).strip():
            filtros.append("autor LIKE ?")
            parametros.append(f"%{str(autor).strip()}%")
        if ano is not None and str(ano).strip():
            filtros.append("CAST(ano AS TEXT) LIKE ?")
            parametros.append(f"%{str(ano).strip()}%")
        if not filtros:
            raise DadosInvalidosError("Informe título, autor ou ano para a consulta.")
        sql = "SELECT * FROM livros WHERE " + " AND ".join(filtros) + " ORDER BY titulo"
        with conexao(self.caminho_db) as conn:
            linhas = conn.execute(sql, parametros).fetchall()
        return [Livro.de_linha(l) for l in linhas]

    # ---------- Relatórios ----------
    def livros_disponiveis(self):
        with conexao(self.caminho_db) as conn:
            linhas = conn.execute("SELECT * FROM livros WHERE copias_disponiveis > 0 "
                                  "ORDER BY titulo").fetchall()
        return [Livro.de_linha(l) for l in linhas]

    def emprestimos_ativos(self):
        """Livros emprestados no momento (junta as três tabelas com JOIN)."""
        with conexao(self.caminho_db) as conn:
            linhas = conn.execute(
                "SELECT e.id, l.id AS livro_id, l.titulo, u.identificacao, u.nome, "
                "       e.data_emprestimo "
                "FROM emprestimos e "
                "JOIN livros l   ON l.id = e.livro_id "
                "JOIN usuarios u ON u.id = e.usuario_id "
                "WHERE e.data_devolucao IS NULL "
                "ORDER BY e.data_emprestimo DESC").fetchall()
        return [dict(l) for l in linhas]

    def lista_usuarios(self):
        with conexao(self.caminho_db) as conn:
            linhas = conn.execute("SELECT * FROM usuarios ORDER BY nome").fetchall()
        return [Usuario.de_linha(l) for l in linhas]
