import sqlite3
from fastapi import FastAPI, HTTPException
import os

# Isso descobre a pasta exata onde este arquivo .py está salvo
DIRETORIO_ATUAL = os.path.dirname(os.path.abspath(__file__))
CAMINHO_BANCO = os.path.join(DIRETORIO_ATUAL, "exercivios.db")

# Criamos titulo da api
app = FastAPI(title="Suporte técnico dos clientes")


# Criamos o Banco de Dados
def inicializar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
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
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO clientes (nome, email) VALUES (?, ?)", (nome, email)
        )
        conexao.commit()

        # Pegamos o ID logo após o commit do INSERT
        id_gerado = cursor.lastrowid

        return {"mensagem": "Cliente criado com sucesso!", "id_cliente": id_gerado}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado.")
    finally:
        conexao.close()


# Criando rota 'Chamados'
@app.post("/Chamados")
def criar_chamado(descricao_problema: str, status: str, cliente_id: int):
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute("SELECT id FROM clientes WHERE id = ?", (cliente_id,))
    cliente_existe = cursor.fetchone()

    if cliente_existe is None:
        conexao.close()
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado! Não é possível criar a chamado.",
        )

    cursor.execute(
        "INSERT INTO chamados (descricao_problema, status, cliente_id) VALUES (?, ?, ?)",
        (descricao_problema, status, cliente_id),
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Novo chamado aberto com sucesso!"}


# Criando nova Rota  que vai listar todos os chamados já trazendo os nomes dos clientes grudados nele.(INNER JOIN)
@app.get("/chamados/detalhados")
def listar_chamados_detalhados():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    # O chamado SQL que faz a mágica de juntar as tabelas
    comando_sql = """ SELECT 
    chamados.id, 
    chamados.descricao_problema, 
    chamados.status, 
    clientes.nome, 
    clientes.email 
    FROM chamados 
    INNER JOIN clientes ON chamados.cliente_id = clientes.id 
    """
    cursor.execute(comando_sql)
    resultado = cursor.fetchall()
    conexao.close()

    return {"chamados_detalhados": resultado}


# Estrutura da nova Rota no FastAPI
@app.put("/chamados/{chamado_id}/status")
def atualizar_status_chamado(chamado_id: int, novo_status: str):
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    # 1. Primeiro, vamos verificar se o chamado com esse ID realmente exixte
    cursor.execute("SELECT id FROM chamados WHERE id = ?", (chamado_id,))
    chamado_exixte = cursor.fetchone()

    if chamado_exixte is None:
        conexao.close()
        raise HTTPException(
            status_code=404,
            detail="chamado não encontrado! Não foi possível atualizar o status.",
        )

    # 2. Se ele exixtir, fazemos o UPDATE usando o WHERE para salvar apenas no ID certo
    cursor.execute(
        "UPDATE chamados SET status = ? WHERE id = ?", (novo_status, chamado_id)
    )

    conexao.commit()
    conexao.close()

    return {
        "mensagem": f"Status do chamado {chamado_id} atualizado com sucesso para '{novo_status}'!"
    }


# Rota delete
@app.delete("/chamados/{chamado_id}")
def deletar_chamado(chamado_id: int):
    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    # Verificamos se o chamado realmente exixte antes de deletarmos
    cursor.execute("SELECT id FROM chamados WHERE id = ?", (chamado_id,))
    chamado_exixte = cursor.fetchone()

    if chamado_exixte is None:
        conexao.close()
        raise HTTPException(
            status_code=404, detail="Chamado não encontrado! Não foi possível deletar."
        )

    # 2. Se exixtir, deletamos usando WHERE para apagar apenas o ID selecionado
    cursor.execute("DELETE FROM chamados WHERE id = ?", (chamado_id,))

    conexao.commit()
    conexao.close()

    return {"mensagem": f"chamado {chamado_id} deletado com sucesso do sistema!"}
