import time
from banco_dados import(
    inicializador_banco,
    ler_comandos_maquina,
    atualizar_comando_ventilador,
    registrar_telemetria,
)

from simulador import SimuladorLinhaProducao

def executar_controlador():
    print("=== INICIALIZANDO MÓDULO 1: CLP & GÊMEO DIGITAL ===")
    inicializar_banco()
    fabrica = SimuladorLinhaProducao()

    print("Banco 'fabrica.db' pronto. Pressione Ctrl+C para encerrar. \n")
    try:
        while True:
            # 1. Lê comandos atuais do banco (definidos pelo operador/API)
            comandos = ler_comandos_maquina()
            meta_rpm = comandos["meta_rpm_esteira"]
            meta_ventilador = comandos["meta_pct_ventilador"]
            modo_auto = bool(comandos["resfriamento_automatico"])

            # 2. Executa 1 segundo de simulação física
            leituras = fabrica.avancar_ciclo(
                meta_rpm = meta_rpm,
                meta_ventilador = meta_ventilador,
                modo_automatico = modo_auto
            )

            # 3. Se o modo automático alterou a meta do ventilador, atualiza no banco
            if modo_auto and leituras["meta_ventilador_aplicada"] != meta_ventilador:
                atualizar_comando_ventilador(leituras["meta_ventilador_aplicada"])

            # 4. Grava a telemetria no histórico SQLite
            registrar_telemetria(
                temperatura = leituras["temperatura"],
                rpm_esteira = leituras["rpm_esteira"],
                pct_ventilador = leituras["pct_ventilador"],
                status = leituras["status"]
                )

            # 5. Exibe painel de telemetria no console
            etiqueta_modo = "AUTO" if modo_auto else "MANUAL"
            print(
                f"[{leituras['status']:^24}] "
                f"Temp: {leituras['temperatura']:5.2f}°C | "
                f"Esteira: {leituras['rpm_esteira']:5.1f} RPM |"
                f"Ventilador: {leituras['pct_ventilador']:5.1f}% ({etiqueta_modo})"
            )

            time.sleep(1)
    except KeyboardInterrupt:
        print("\nSimulação encerrada com segurança pelo operador.")

if __name__ == "__main__":
    executar_controlador()