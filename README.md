# Sistema de Gerenciamento de Biblioteca

Python + Flask (API) + SQLite (banco SQL) + HTML/CSS/JavaScript (web).

## Estrutura de pastas

```
projeto/
├── backend/                 # tudo que roda no servidor
│   ├── api/                 # rotas REST (Flask)
│   │   ├── __init__.py      #   cria a aplicação e entrega o front-end
│   │   └── rotas.py         #   endpoints /api/...
│   ├── banco/               # banco de dados SQL
│   │   ├── schema.sql       #   criação das tabelas
│   │   └── conexao.py       #   conexão SQLite (transações)
│   ├── modelos/entidades.py # classes Livro e Usuario (POO)
│   ├── servicos/biblioteca.py  # regras de negócio + comandos SQL
│   ├── tests/               # testes automatizados
│   ├── excecoes.py          # erros personalizados
│   ├── executar_api.py      # inicia o servidor
│   ├── console.py           # menu de console (mesmo banco)
│   └── requirements.txt
└── web/                     # front-end
    ├── index.html
    ├── css/estilo.css
    └── js/app.js
```

## Como executar

```bash
cd backend
pip install -r requirements.txt
python executar_api.py
```

Abra **http://localhost:5000** no navegador. O banco (`backend/banco/biblioteca.db`)
é criado automaticamente na primeira execução.

Menu de console (opcional): `python console.py`
Testes: `python -m unittest discover -v`

## Endpoints da API

| Método | Rota | Função |
|---|---|---|
| GET  | /api/livros?titulo=&autor=&ano= | Lista/consulta livros |
| POST | /api/livros | Cadastra livro |
| GET  | /api/livros/disponiveis | Livros com cópias disponíveis |
| GET  | /api/usuarios | Lista usuários |
| POST | /api/usuarios | Cadastra usuário |
| GET  | /api/emprestimos | Empréstimos em andamento |
| POST | /api/emprestimos | Empresta livro |
| POST | /api/devolucoes | Devolve livro |
