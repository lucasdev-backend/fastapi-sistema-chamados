import sqlite3
from fastapi import FastAPI, HTTPException

# Criamos titulo da api
app = FastAPI(title="Suporte técnico dos clientes")


# Criamos o Banco de Dados
def inicializar_banco():
    conexao = sqlite3.connect("exercicios.db")
    cursor = conexao.cursor()

    # Criando tabela 'Clientes'
    cursor.execute("""    CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    # Criando tabela 'Chamados'
    cursor.execute("""    CREATE TABLE IF NOT EXISTS chamados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao_problema TEXT NOT NULL,
            status TEXT NOT NULL, 
            cliente_id TEXT NOT NULL, 
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
    """)

    conexao.commit()
    conexao.close()


inicializar_banco()


# Crinado rota 'Clientes'
@app.post("/Clientes")
def criar_cliente(nome: str, email: str):
    conexao = sqlite3.connect("exercicios.db")
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO clientes (nome, email) VALUES (?, ?)", (nome, email)
        )
        conexao.commit()
        return {"mensagem": "Cliente criado com sucesso!"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado.")
    finally:
        conexao.close()


# Criando rota 'Chamados'
@app.post("/Chamados")
def criar_chamado(descricao_problema: int, status: int, cliente_id: int):
    conexao = sqlite3.connect("exercicios.db")
    cursor = conexao.cursor()

    cursor.execute("SELECT id FROM chamados WHERE id = ?", (cliente_id,))
    cliente_existe = cursor.fetchone()

    if cliente_existe is None:
        conexao.close()
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado! Não é possível criar a chamado.",
        )

    cursor.execute(
        "INSERT INTO sessoes_estudo (descricao_problema, status, cliente_id) VALUES (?, ?, ?)",
        (descricao_problema, status, cliente_id),
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Novo chamado aberto com sucesso!"}
