"""Classes de domínio (POO): Livro e Usuario, com validação dos dados."""
from datetime import datetime

from excecoes import DadosInvalidosError


def _texto(valor, campo):
    if not isinstance(valor, str) or not valor.strip():
        raise DadosInvalidosError(f"O campo '{campo}' é obrigatório.")
    return valor.strip()


def _inteiro(valor, campo):
    if isinstance(valor, bool):
        raise DadosInvalidosError(f"O campo '{campo}' deve ser um número inteiro.")
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise DadosInvalidosError(f"O campo '{campo}' deve ser um número inteiro.")


def converter_id(valor, campo="código"):
    """Converte um código vindo da tela/API em inteiro."""
    return _inteiro(valor, campo)


class Livro:
    """Livro do acervo."""

    def __init__(self, titulo, autor, ano, copias_total, copias_disponiveis=None, id=None):
        self.id = id
        self.titulo = _texto(titulo, "título")
        self.autor = _texto(autor, "autor")
        self.ano = _inteiro(ano, "ano de publicação")
        self.copias_total = _inteiro(copias_total, "número de cópias")
        if self.ano < 0 or self.ano > datetime.now().year:
            raise DadosInvalidosError("Ano de publicação inválido.")
        if self.copias_total < 1:
            raise DadosInvalidosError("O livro precisa ter ao menos 1 cópia.")
        self.copias_disponiveis = (self.copias_total if copias_disponiveis is None
                                   else copias_disponiveis)

    def esta_disponivel(self):
        return self.copias_disponiveis > 0

    @classmethod
    def de_linha(cls, linha):
        """Cria um Livro a partir de uma linha retornada pelo banco."""
        return cls(linha["titulo"], linha["autor"], linha["ano"], linha["copias_total"],
                   linha["copias_disponiveis"], linha["id"])

    def para_dict(self):
        return dict(self.__dict__)

    def __str__(self):
        return (f"[{self.id}] {self.titulo} - {self.autor} ({self.ano}) "
                f"| Disponíveis: {self.copias_disponiveis}/{self.copias_total}")


class Usuario:
    """Usuário da biblioteca."""

    def __init__(self, identificacao, nome, contato, id=None):
        self.id = id
        self.identificacao = _texto(identificacao, "número de identificação")
        self.nome = _texto(nome, "nome")
        self.contato = _texto(contato, "contato")

    @classmethod
    def de_linha(cls, linha):
        return cls(linha["identificacao"], linha["nome"], linha["contato"], linha["id"])

    def para_dict(self):
        return dict(self.__dict__)

    def __str__(self):
        return f"[{self.identificacao}] {self.nome} - Contato: {self.contato}"
