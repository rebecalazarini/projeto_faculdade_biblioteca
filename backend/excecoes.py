"""Exceções personalizadas do sistema de biblioteca."""


class BibliotecaError(Exception):
    """Classe base de todos os erros previstos pelo sistema."""


class DadosInvalidosError(BibliotecaError):
    """Dados informados são inválidos (vazios, negativos, tipo errado...)."""


class LivroNaoEncontradoError(BibliotecaError):
    """Nenhum livro com o código informado."""


class UsuarioNaoEncontradoError(BibliotecaError):
    """Nenhum usuário com o número de identificação informado."""


class UsuarioDuplicadoError(BibliotecaError):
    """Já existe usuário com esse número de identificação."""


class LivroIndisponivelError(BibliotecaError):
    """Não há cópias disponíveis para empréstimo."""


class EmprestimoNaoEncontradoError(BibliotecaError):
    """O usuário não possui empréstimo ativo desse livro."""


class EmprestimoDuplicadoError(BibliotecaError):
    """O usuário já está com uma cópia desse livro."""
