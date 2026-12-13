import sqlite3
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from modelos import ComandoEsteira, ComandoVentilador

app = FastAPI(
    title="API Industrial SCADA",
    description="Interface REST para monitoramento de telemetria e controle da linha de produção.",
    version="1.0.0"
)

# Libera o acesso do Frontend (Módulo 3) a esta API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Aponta exatamente para o banco gerado pelo Módulo 1
PASTA_RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_BANCO = PASTA_RAIZ / "01-simulador-clp" / "fabrica.db"

def obter_conexao() -> sqlite3.Connection:
    if not CAMINHO_BANCO.exists():
        raise HTTPException(
            status_code=503,
            detail="Banco 'fabrica.db' não encontrado. Inicie o Módulo 1 (controlador.py) primeiro."
        )
    conexao = sqlite3.connect(CAMINHO_BANCO, timeout=10.0)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA journal_mode=WAL;")
    return conexao

@app.get("/status")
def consultar_status_atual():
    """Retorna os comandos configurados e a última leitura registrada dos sensores."""
    with obter_conexao() as conexao:
        cursor = conexao.cursor()
        
        cursor.execute("SELECT * FROM estado_maquina WHERE id = 1")
        estado = cursor.fetchone()
        
        cursor.execute("SELECT * FROM telemetria ORDER BY id DESC LIMIT 1")
        ultima_leitura = cursor.fetchone()

    return {
        "comandos": dict(estado) if estado else {},
        "telemetria_atual": dict(ultima_leitura) if ultima_leitura else {}
    }

@app.get("/telemetria")
def listar_historico_telemetria(limite: int = 30):
    """Retorna as últimas leituras para alimentar os gráficos do dashboard."""
    with obter_conexao() as conexao:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT * FROM telemetria ORDER BY id DESC LIMIT ?",
            (limite,)
        )
        linhas = cursor.fetchall()
    
    # Inverte a lista para ficar em ordem cronológica (do mais antigo para o mais recente)
    return [dict(linha) for linha in reversed(linhas)]

@app.post("/controle/esteira")
def definir_velocidade_esteira(comando: ComandoEsteira):
    """Envia uma nova meta de RPM para a esteira industrial."""
    agora = datetime.now().isoformat(timespec="seconds")
    with obter_conexao() as conexao:
        conexao.execute(
            "UPDATE estado_maquina SET meta_rpm_esteira = ?, atualizado_em = ? WHERE id = 1",
            (comando.meta_rpm, agora)
        )
        conexao.commit()
    return {"mensagem": f"Velocidade da esteira ajustada para {comando.meta_rpm} RPM"}

@app.post("/controle/ventilador")
def definir_controle_ventilador(comando: ComandoVentilador):
    """Altera a potência do ventilador ou alterna entre modo manual e automático."""
    agora = datetime.now().isoformat(timespec="seconds")
    modo_int = 1 if comando.modo_automatico else 0
    with obter_conexao() as conexao:
        conexao.execute(
            """
            UPDATE estado_maquina 
            SET meta_pct_ventilador = ?, resfriamento_automatico = ?, atualizado_em = ? 
            WHERE id = 1
            """,
            (comando.meta_pct, modo_int, agora)
        )
        conexao.commit()
    modo_texto = "AUTOMÁTICO" if comando.modo_automatico else f"MANUAL ({comando.meta_pct}%)"
    return {"mensagem": f"Ventilador configurado para modo {modo_texto}"}
