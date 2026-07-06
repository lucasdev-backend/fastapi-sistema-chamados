import sqlite3
from fastapi import FastAPI, HTTPException

app = FastAPI(title="API com Relacionamentos - Nível Europa")


def inicializar_banco():
    # Mudamos o nome aqui para forçar um arquivo totalmente novo e limpo
    conexao = sqlite3.connect("banco_europa.db")
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessoes_estudo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            materia TEXT NOT NULL,
            horas INTEGER NOT NULL,
            usuario_id INTEGER,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    """)

    conexao.commit()
    conexao.close()


inicializar_banco()


@app.post("/usuarios")
def criar_usuario(nome: str, email: str):
    conexao = sqlite3.connect("banco_europa.db")
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (nome, email) VALUES (?, ?)", (nome, email)
        )
        conexao.commit()
        return {"mensagem": "Usuário criado com sucesso!"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado.")
    finally:
        conexao.close()


@app.post("/sessoes")
def criar_sessao(materia: str, horas: int, usuario_id: int):
    conexao = sqlite3.connect("banco_europa.db")
    cursor = conexao.cursor()

    cursor.execute("SELECT id FROM usuarios WHERE id = ?", (usuario_id,))
    usuario_existe = cursor.fetchone()

    if usuario_existe is None:
        conexao.close()
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado! Não é possível criar a sessão.",
        )

    cursor.execute(
        "INSERT INTO sessoes_estudo (materia, horas, usuario_id) VALUES (?, ?, ?)",
        (materia, horas, usuario_id),
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Sessão de estudos vinculada com sucesso!"}
