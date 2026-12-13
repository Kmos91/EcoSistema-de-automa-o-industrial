import sqlite3
from contextlib import closing


NOME_BANCO = "fabrica.db"


def inicializar_banco():
    with closing(sqlite3.connect(NOME_BANCO)) as conexao:
        with conexao:
            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS comandos_maquina (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    meta_rpm_esteira REAL NOT NULL DEFAULT 0,
                    meta_pct_ventilador REAL NOT NULL DEFAULT 0,
                    resfriamento_automatico INTEGER NOT NULL DEFAULT 0
                        CHECK (resfriamento_automatico IN (0, 1))
                )
                """
            )
            conexao.execute(
                """
                INSERT OR IGNORE INTO comandos_maquina (id)
                VALUES (1)
                """
            )
            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS historico_telemetria (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    data_hora TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    temperatura REAL NOT NULL,
                    rpm_esteira REAL NOT NULL,
                    pct_ventilador REAL NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )


def ler_comandos_maquina():
    with closing(sqlite3.connect(NOME_BANCO)) as conexao:
        conexao.row_factory = sqlite3.Row
        comando = conexao.execute(
            """
            SELECT meta_rpm_esteira, meta_pct_ventilador,
                   resfriamento_automatico
            FROM comandos_maquina
            WHERE id = 1
            """
        ).fetchone()

    if comando is None:
        raise RuntimeError("Os comandos da máquina não foram inicializados.")

    return {
        "meta_rpm_esteira": comando["meta_rpm_esteira"],
        "meta_pct_ventilador": comando["meta_pct_ventilador"],
        "resfriamento_automatico": bool(comando["resfriamento_automatico"]),
    }


def atualizar_comando_ventilador(meta_pct_ventilador):
    with closing(sqlite3.connect(NOME_BANCO)) as conexao:
        with conexao:
            cursor = conexao.execute(
                """
                UPDATE comandos_maquina
                SET meta_pct_ventilador = ?
                WHERE id = 1
                """,
                (meta_pct_ventilador,),
            )

    if cursor.rowcount == 0:
        raise RuntimeError("Os comandos da máquina não foram inicializados.")


def registrar_telemetria(temperatura, rpm_esteira, pct_ventilador, status):
    with closing(sqlite3.connect(NOME_BANCO)) as conexao:
        with conexao:
            conexao.execute(
                """
                INSERT INTO historico_telemetria
                    (temperatura, rpm_esteira, pct_ventilador, status)
                VALUES (?, ?, ?, ?)
                """,
                (temperatura, rpm_esteira, pct_ventilador, status),
            )
