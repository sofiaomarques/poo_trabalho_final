from dataclasses import dataclass
from datetime import date, timedelta

from zoo.excecoes import DadoInvalidoError

@dataclass(frozen=True)
class Vacina:
    """Registro de uma vacina aplicada (frozen = encapsulamento por imutabilidade)."""
    nome: str
    data_aplicacao: date
    validade_dias: int = 365

    def __post_init__(self):
        if not self.nome or not self.nome.strip():
            raise DadoInvalidoError("O nome da vacina não pode ser vazio.")
        if self.validade_dias <= 0:
            raise DadoInvalidoError("A validade da vacina deve ser positiva.")

    def para_dicionario(self) -> dict:
        return {
            "nome": self.nome,
            "data_aplicacao": self.data_aplicacao.isoformat(),
            "validade_dias": self.validade_dias,
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> "Vacina":
        return cls(dados["nome"], date.fromisoformat(dados["data_aplicacao"]), dados["validade_dias"])

    def get_vence_em(self) -> date:
        return self.data_aplicacao + timedelta(days=self.validade_dias)

    def valida_em(self, dia: date) -> bool:
        return self.data_aplicacao <= dia <= self.get_vence_em()
