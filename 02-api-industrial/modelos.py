from pydantic import BaseModel, Field

class ComandoEsteira(BaseModel):
    meta_rpm: float = Field(..., ge=0.0, le=150.0, description="Velocidade alvo da esteira (0 a 150 RPM)")

class ComandoVentilador(BaseModel):
    meta_pct: float = Field(..., ge=0.0, le=100.0, description="Potência do ventilador (0 a 100%)")
    modo_automatico: bool = Field(default=False, description="Ativa ou desativa o controle automático do CLP")
