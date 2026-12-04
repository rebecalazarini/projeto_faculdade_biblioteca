"""Rotas da API REST (retornam JSON)."""
from flask import Blueprint, current_app, jsonify, request

from excecoes import (BibliotecaError, DadosInvalidosError, EmprestimoDuplicadoError,
                      EmprestimoNaoEncontradoError, LivroIndisponivelError,
                      LivroNaoEncontradoError, UsuarioDuplicadoError,
                      UsuarioNaoEncontradoError)

api = Blueprint("api", __name__)

# Código HTTP para cada tipo de erro
STATUS_ERROS = {
    DadosInvalidosError: 400,
    LivroNaoEncontradoError: 404,
    UsuarioNaoEncontradoError: 404,
    EmprestimoNaoEncontradoError: 404,
    UsuarioDuplicadoError: 409,
    LivroIndisponivelError: 409,
    EmprestimoDuplicadoError: 409,
}


def servico():
    return current_app.config["BIBLIOTECA"]


def corpo():
    """Lê o JSON enviado pelo front-end."""
    return request.get_json(silent=True) or {}


@api.errorhandler(BibliotecaError)
def tratar_erro(erro):
    return jsonify(erro=str(erro)), STATUS_ERROS.get(type(erro), 400)


# ----- Livros -----
@api.get("/livros")
def listar_ou_consultar_livros():
    titulo = request.args.get("titulo")
    autor = request.args.get("autor")
    ano = request.args.get("ano")
    if any(v and v.strip() for v in (titulo, autor, ano)):
        livros = servico().consultar(titulo, autor, ano)
    else:
        livros = servico().listar_livros()
    return jsonify([l.para_dict() for l in livros])


@api.post("/livros")
def cadastrar_livro():
    d = corpo()
    livro = servico().cadastrar_livro(d.get("titulo"), d.get("autor"),
                                      d.get("ano"), d.get("copias"))
    return jsonify(livro.para_dict()), 201


@api.get("/livros/disponiveis")
def livros_disponiveis():
    return jsonify([l.para_dict() for l in servico().livros_disponiveis()])


# ----- Usuários -----
@api.get("/usuarios")
def listar_usuarios():
    return jsonify([u.para_dict() for u in servico().lista_usuarios()])


@api.post("/usuarios")
def cadastrar_usuario():
    d = corpo()
    usuario = servico().cadastrar_usuario(d.get("identificacao"), d.get("nome"),
                                          d.get("contato"))
    return jsonify(usuario.para_dict()), 201


# ----- Empréstimos e devoluções -----
@api.get("/emprestimos")
def emprestimos_ativos():
    return jsonify(servico().emprestimos_ativos())


@api.post("/emprestimos")
def emprestar():
    d = corpo()
    livro, usuario = servico().emprestar(d.get("livro_id"), d.get("identificacao"))
    return jsonify(mensagem=f"'{livro.titulo}' emprestado a {usuario.nome}.",
                   livro=livro.para_dict()), 201


@api.post("/devolucoes")
def devolver():
    d = corpo()
    livro, usuario = servico().devolver(d.get("livro_id"), d.get("identificacao"))
    return jsonify(mensagem=f"'{livro.titulo}' devolvido por {usuario.nome}.",
                   livro=livro.para_dict())
