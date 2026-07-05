from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

app = FastAPI(title="Minha API Segura para a Europa")
security = HTTPBasic()


# 1. Função que valida se o usuário e senha estão corretos
def verificar_seguranca(credentials: HTTPBasicCredentials = Depends(security)):
    # Na prática, buscariamos esses dados criptografados no Banco de Dados
    usuario_correto = credentials.username == "lucasdev"
    senha_correta = credentials.password == "europa2026"

    if not (usuario_correto and senha_correta):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos!",
            headers={"WWW-Authenticate": "basic"},
        )
    return credentials.username


# 2. Rota Aberta (Qualquer um acessa)
@app.get("/")
def rota_publica():
    return {"mensagem": f"Olá! Você acessou uma rota pública."}


# 3. Rota Protegida (Exige o Token/Credenciais)
@app.get("/dados-secretos")
def rota_privada(usuario: str = Depends(verificar_seguranca)):
    return {
        "mensagem": f"Olá {usuario}! Você acessounuma rota protegida de nível europeu.",
        "dados_confidenciais": [
            "Faturamento da Empresa",
            "Tokens de produção",
            "Acessos master",
        ],
    }
