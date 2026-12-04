"""Interface de console (menu) - usa o mesmo serviço e o mesmo banco da API.
Execute: python console.py
"""
from excecoes import BibliotecaError
from servicos.biblioteca import Biblioteca


def ler_inteiro(mensagem):
    """Lê um inteiro, repetindo até o usuário digitar um valor válido."""
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("Entrada inválida: digite um número inteiro.")


def mostrar(titulo, itens):
    print(f"\n--- {titulo} ---")
    if not itens:
        print("Nenhum registro encontrado.")
    for item in itens:
        print(item)


def cadastrar_livro(bib):
    livro = bib.cadastrar_livro(input("Título: "), input("Autor: "),
                                ler_inteiro("Ano de publicação: "),
                                ler_inteiro("Número de cópias: "))
    print(f"Livro cadastrado! Código: {livro.id}")


def cadastrar_usuario(bib):
    bib.cadastrar_usuario(input("Número de identificação: "), input("Nome: "),
                          input("Contato: "))
    print("Usuário cadastrado com sucesso!")


def emprestar(bib):
    livro, usuario = bib.emprestar(ler_inteiro("Código do livro: "),
                                   input("Identificação do usuário: "))
    print(f"'{livro.titulo}' emprestado a {usuario.nome}. "
          f"Cópias disponíveis: {livro.copias_disponiveis}")


def devolver(bib):
    livro, usuario = bib.devolver(ler_inteiro("Código do livro: "),
                                  input("Identificação do usuário: "))
    print(f"'{livro.titulo}' devolvido por {usuario.nome}. "
          f"Cópias disponíveis: {livro.copias_disponiveis}")


def consultar(bib):
    opcao = input("Buscar por: 1-Título  2-Autor  3-Ano: ").strip()
    campos = {"1": "titulo", "2": "autor", "3": "ano"}
    if opcao not in campos:
        print("Opção de busca inválida.")
        return
    termo = input("Termo de busca: ")
    mostrar("Resultado", bib.consultar(**{campos[opcao]: termo}))


def relatorios(bib):
    opcao = input("1-Disponíveis  2-Emprestados  3-Usuários  4-Acervo completo: ").strip()
    if opcao == "1":
        mostrar("Livros disponíveis", bib.livros_disponiveis())
    elif opcao == "2":
        mostrar("Livros emprestados",
                [f"'{e['titulo']}' -> {e['nome']} (desde {e['data_emprestimo']})"
                 for e in bib.emprestimos_ativos()])
    elif opcao == "3":
        mostrar("Usuários cadastrados", bib.lista_usuarios())
    elif opcao == "4":
        mostrar("Acervo completo", bib.listar_livros())
    else:
        print("Opção inválida.")


ACOES = {"1": cadastrar_livro, "2": cadastrar_usuario, "3": emprestar,
         "4": devolver, "5": consultar, "6": relatorios}

MENU = """
===== SISTEMA DE BIBLIOTECA =====
1 - Cadastrar livro        4 - Devolver livro
2 - Cadastrar usuário      5 - Consultar livros
3 - Emprestar livro        6 - Relatórios
0 - Sair
"""


def main():
    bib = Biblioteca()
    while True:
        print(MENU)
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "0":
            print("Até logo!")
            break
        acao = ACOES.get(opcao)
        if acao is None:
            print("Opção inválida.")
            continue
        try:
            acao(bib)
        except BibliotecaError as erro:
            print(f"Erro: {erro}")


if __name__ == "__main__":
    main()
