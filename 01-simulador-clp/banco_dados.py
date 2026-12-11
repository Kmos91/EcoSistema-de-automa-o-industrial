import sqlite3
from pathlib import Path
from datetime import datetime

PASTA_BASE = Path(__file__) .resolve().parent
CAMINHO_BANCO = PASTA_BASE / "fabrica.db"


def obter_conexao() -> sqlite3.Connection:
    """Abre conexão com o SQLite configurada para acesso simultâneo."""
    conexao = sqlite3.connect(CAMINHO_BANCO, timeout= 10.0)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA journal_mode=WAL;")
    return conexao

def inicializar_bancos() -> None:
    """Cria as tabelas de estado de controle e histórico de telemetria."""
    with obter_conexao() as conexao:
        cursor = conexao.cursor()

        # Tabela 1: Estado atual e comandos (Setpoints) da linha de produção
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estado_maquina (
                id INTEGER PRIMARY KEY CHECK (id = 1), meta_rpm_esteira REAL NOT NULL DEFAULT 60.0,
                meta_pct ventilador REAL NOT NULL DEFAULT 30.0,
                resfriamento_automático INTERGER NOT NULLDEFAULT 1,
                atualizado_em TEXT NOT NULL)
                """)
        # Tabela 2: Histórico contínuo de leituras dos sensores (Telemetria)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS telemetria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        temperatura REAL NOT NULL,
        rpm_esteira REAL NOT NULL,
        pct_ventilador REAL NOT NULL,
        status TEXT NOT NULL,
        registrado_em TEXT NOT NULL)
        """)
        # Insere a configuração inicial da máquina (id =1) caso ainda não exista
        agora = datetime.now().isoformat(timespec="seconds")
        cursor.execute("""
            INSERT OR IGNORE INTO estado_maquina
            (id, meta_rpm_esteira, meta_pct_ventilador, resfriamento_automatico, atualizado_em)
            VALUES (1, 60.0, 30.0, 1, ?)
        """, (agora,))

        conexao.commit()

        def ler_comandos_maquina() -> dict:
            """Lê os comandos atuais desejados para a esteira e o ventilador."""
            with obter_conexao() as conexao:
                cursor = conexao.cursor()
                cursor.execute("SELECT * FROM estado_maquina WHERE id = 1")
                linha = cursor.fetchone()
                return dict(linha)

        def atualizar_comando_ventilador(pct_ventilador: float) -> None:
            """Atualiza a poência do ventilador no banco (usado pelo modo automático)."""
            agora = datetime.now() .isoformat(timespec="seconds")
            with obter_conexao() as conexao:
                conexao.execute(
                "UPDATE estado_maquina SET meta_pct_ventilador = ?, atualizado_em = ? WHERE id = 1",
                (round(pct_ventilador, 1), agora)
                )
                conexao.commit()

        def registrar_telemetria(telemetria: float, rpm_esterira: float, pct_ventilador: float, status: str) -> None:
            """Gravar uma nova leitura dos sensores no histórico."""
            agora = datetime.now().isoformat(timespec="seconds")
            with obter_conexao() as conexao:
                conexao.execute(
                    """
                    INSERT INTO telemetria (temperatura, rpm_esteira, pct_ventilador, status, registrado_em)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (round(temperatura, 2), round(rpm_esteira, 1), round(pct_ventilador, 1), status, agora)
                    )
                conexao.commit()