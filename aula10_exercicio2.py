import sqlite3
from fastapi import FastAPI, HTTPException

# Crindo titulo da API
app = FastAPI(title="Controle_de_Frota")


# Construindo Banco de Dados
def inicializar_banco():
    conexao = sqlite3.connect("frota.db")
    cursor = conexao.cursor()

    # Criando tabela 'motorista'
    cursor.execute(""" CREATE TABLE IF NOT EXISTS motoristas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            carteira_motorista TEXT UNIQUE NOT NULL
        )
    """)

    # Criando tabela 'veiculos'
    cursor.execute(""" CREATE TABLE IF NOT EXISTS veiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            modelo TEXT NOT NULL,
            placa TEXT NOT NULL,
            motorista_id INTEGER,
            FOREIGN KEY (motorista_id) REFERENCES motoristas(id)
        )
    """)

    conexao.commit()
    conexao.close()


inicializar_banco()


# Rota/motorista
@app.post("/motoristas")
def criar_motoristas(nome: str, carteira_motorista: str):
    conexao = sqlite3.connect("frota.db")
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO motoristas (nome, carteira_motorista) VALUES (?, ?)",
            (nome, carteira_motorista),
        )
        conexao.commit()
        return {"mensagem": "Motorista criado com sucesso!"}
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400, detail="Esta carteira de motorista já está cadastrada."
        )
    finally:
        conexao.close()


# Rota/veiculo
@app.post("/veiculos")
def criar_veiculos(modelo: str, placa: str, motorista_id: int):
    conexao = sqlite3.connect("frota.db")
    cursor = conexao.cursor()

    cursor.execute("SELECT id FROM motoristas WHERE id = ?", (motorista_id,))
    motorista_existe = cursor.fetchone()

    if motorista_existe is None:
        conexao.close()
        raise HTTPException(
            status_code=404,
            detail="Motorista não encontrado! Não é possível salvar veiculo!.",
        )

    cursor.execute(
        "INSERT INTO veiculos (modelo, placa, motorista_id ) VALUES (?, ?, ?)",
        (modelo, placa, motorista_id),
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Novo veiculo cadastrado com sucesso!"}
