import random

class SimuladorLinhaProducao:
    """Simula a física e oa sensores de uma esteria industrial com ventilação."""

    TEMP_AMBIENTE = 25.0 # Temperatura ambiente da fábrica (°C)
    TEMP_MAXIMA_SEGURA = 80.0 # Limite de alerta crítico (°C)

    def __init__(self):
        self.temperatura = 28.0
        self.rpm_atual = 0.0
        self.pct_ventilador_atual = 0.0
        self.status = "NORMAL"

        def avancar_ciclo(self, meta_tpm: float, meta_ventilador: float, modo_automatico: bool) -> dict:
            """
            Avança a simulação em 1 segundo.
            Retorna um dicionário com os as leituras atualizadas dos sensores.
            """
            # 1. Inércia da Esteira: aproxima gradualmente o RPM atual da meta desejada
            self.rpm_atual += (meta_rpm - self.rpm_atual) * 0.35

            # 2. Lógica de controle Automático de Resfriamento (CLP)
            ventilador_efetivo = meta_ventilador
            if modo_automatico:
                if self.temperatura >= 70.0:
                    ventilador_efetivo = 100.0
                elif self.temperatura >= 55.0:
                        ventilador_efetivo = 75.0
                elif self.temperatura >= 42.0:
                        ventilador_efetivo = 45.0
                else:
                    ventilador_efetivo = 20.0

            # Inércia do Ventilador
            self.pct_ventilador_atual += (ventilador_efetivo - self.pct_ventilador_atual)* 0.5

            # 3. Balanço Térmico (Calor gerado pelo Motor VS Resfriamento)
            calor_gerado = (self.rpm_atual / 100.0) * 2.8
            efeito_resfriamento = (self.pct_ventilador_atual / 100) * 2.4
            dissipacao_natural = (self.temperatura - self.TEMP_AMBIENTE) * 0.05
            ruido_sensor = random.uniform(-0.15, 0.15) #Pequena oscilação real do sensor

            self.temperatura += calor_gerado - efeito_resfriamento - dissipacao_natural + ruido_sensor
            self.temperatura = max(self.TEMP_AMBIENTE, self.temperatura)

            # 4. Classificação do Estado Operacional
            if self.temperatura >= self.TEMP_MAXIMA_SEGURA:
                 self.status = "SUPERAQUECIMENTO_CRITICO"
            elif self.temperatura >= 65.0:
                 self.status = "ALERTA_TEMP_ALTA"
            elif self.rpm_atual <1.0:
                 self.status = "PARADA"
            else:
                self.status = "NORMAL"

            return{
                 "temperatura": self.temperatura,
                 "rpm_esteira": self.rpm_atual,
                 "pct_ventilador": self.pct_ventilador_atual,
                 "status": self.status,
                 "meta_ventilador_aplicada": ventilador_efetivo
            }