-- Esquema do banco de dados (SQLite) do Sistema de Biblioteca.
-- Executado automaticamente na primeira inicialização.

CREATE TABLE IF NOT EXISTS livros (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo              TEXT    NOT NULL,
    autor               TEXT    NOT NULL,
    ano                 INTEGER NOT NULL CHECK (ano >= 0),
    copias_total        INTEGER NOT NULL CHECK (copias_total >= 1),
    copias_disponiveis  INTEGER NOT NULL CHECK (copias_disponiveis >= 0),
    CHECK (copias_disponiveis <= copias_total)
);

CREATE TABLE IF NOT EXISTS usuarios (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    identificacao  TEXT NOT NULL UNIQUE,   -- número de identificação do usuário
    nome           TEXT NOT NULL,
    contato        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS emprestimos (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    livro_id          INTEGER NOT NULL REFERENCES livros(id),
    usuario_id        INTEGER NOT NULL REFERENCES usuarios(id),
    data_emprestimo   TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    data_devolucao    TEXT              -- NULL enquanto o livro não foi devolvido
);

CREATE INDEX IF NOT EXISTS idx_livros_titulo ON livros(titulo);
CREATE INDEX IF NOT EXISTS idx_livros_autor ON livros(autor);
CREATE INDEX IF NOT EXISTS idx_emprestimos_ativos ON emprestimos(livro_id, usuario_id, data_devolucao);
