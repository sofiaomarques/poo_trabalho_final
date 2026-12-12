import unicodedata
from abc import ABC, abstractmethod
from datetime import date

from zoo.excecoes import AnimalJaAlimentadoError, DadoInvalidoError
from zoo.modelos.vacina import Vacina


def _dia(hoje: date | None) -> date:
    """Permite injetar a data nos métodos (útil para testes); padrão = hoje."""
    return hoje or date.today()


def _data_para_texto(dia: date | None) -> str | None:
    return dia.isoformat() if dia else None


def _texto_para_data(texto: str | None) -> date | None:
    return date.fromisoformat(texto) if texto else None


def _normalizar(texto: str) -> str:
    """Ignora maiúsculas, acentos e espaços nas pontas ("morbilivirus" == "Morbilivírus")."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.strip().casefold()


class Animal(ABC):
    """Classe-mãe de todos os animais do zoológico.

    Concentra o que é comum a qualquer animal: identificação, vacinas,
    alimentação e banho. As subclasses só definem o que é específico
    (dieta, vacinas obrigatórias, intervalo entre banhos).
    """

    # Valores padrão que as subclasses sobrescrevem (polimorfismo).
    VACINAS_OBRIGATORIAS: tuple[str, ...] = ()
    INTERVALO_BANHO_DIAS: int = 7
    PERCENTUAL_PESO_DIETA: float = 0.02  # fração do peso consumida por dia

    def __init__(self, nome: str, idade: int, peso_kg: float):
        # Atributos privados (name mangling): só acessíveis por getters/setters.
        self.__nome = ""
        self.__idade = 0
        self.__peso_kg = 0.0
        self.__vacinas: list[Vacina] = []
        self.__ultima_alimentacao: date | None = None
        self.__ultimo_banho: date | None = None

        self.set_nome(nome)
        self.set_idade(idade)
        self.set_peso_kg(peso_kg)

    # ---------- encapsulamento: getters e setters com validação ----------
    def get_nome(self) -> str:
        return self.__nome

    def set_nome(self, valor: str) -> None:
        if not isinstance(valor, str):
            raise DadoInvalidoError("O nome do animal deve ser um texto.")
        if not valor.strip():
            raise DadoInvalidoError("O nome do animal não pode ser vazio.")
        self.__nome = valor.strip()

    def get_idade(self) -> int:
        return self.__idade

    def set_idade(self, valor: int) -> None:
        # bool é subclasse de int em Python, por isso é recusado à parte
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise DadoInvalidoError("A idade deve ser um número inteiro.")
        if valor < 0:
            raise DadoInvalidoError("A idade não pode ser negativa.")
        self.__idade = valor

    def get_peso_kg(self) -> float:
        return self.__peso_kg

    def set_peso_kg(self, valor: float) -> None:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise DadoInvalidoError("O peso deve ser um número.")
        if valor <= 0:
            raise DadoInvalidoError("O peso deve ser maior que zero.")
        self.__peso_kg = valor

    def get_vacinas(self) -> tuple[Vacina, ...]:
        """Cópia imutável: quem está de fora não altera a lista interna."""
        return tuple(self.__vacinas)

    def get_ultima_alimentacao(self) -> date | None:
        return self.__ultima_alimentacao

    def get_ultimo_banho(self) -> date | None:
        return self.__ultimo_banho

    # ---------- vacinação ----------
    def vacinar(self, nome_vacina: str, hoje: date | None = None, validade_dias: int = 365) -> Vacina:
        """Registra uma vacina da lista da espécie; recusa nomes que não estão nela."""
        if not isinstance(nome_vacina, str):
            raise DadoInvalidoError("O nome da vacina deve ser um texto.")
        nome_oficial = next(
            (v for v in self.VACINAS_OBRIGATORIAS if _normalizar(v) == _normalizar(nome_vacina)),
            None,
        )
        if nome_oficial is None:
            aceitas = ", ".join(self.VACINAS_OBRIGATORIAS) or "nenhuma"
            raise DadoInvalidoError(
                f"Vacina '{nome_vacina.strip()}' não é usada em {type(self).__name__}. Aceitas: {aceitas}."
            )
        # Guarda sempre o nome oficial, para a checagem de pendências reconhecer a vacina.
        vacina = Vacina(nome_oficial, _dia(hoje), validade_dias)
        self.__vacinas.append(vacina)
        return vacina

    def vacinas_pendentes(self, hoje: date | None = None) -> list[str]:
        """Vacinas obrigatórias da espécie que não existem ou estão vencidas."""
        dia = _dia(hoje)
        return [
            exigida
            for exigida in self.VACINAS_OBRIGATORIAS
            if not any(v.nome == exigida and v.valida_em(dia) for v in self.__vacinas)
        ]

    def esta_vacinado(self, hoje: date | None = None) -> bool:
        return not self.vacinas_pendentes(hoje)

    # ---------- alimentação ----------
    def alimentar(self, hoje: date | None = None) -> float:
        """Registra a refeição do dia e devolve a quantidade (kg) servida."""
        dia = _dia(hoje)
        if self.__ultima_alimentacao == dia:
            raise AnimalJaAlimentadoError(f"{self.get_nome()} já foi alimentado hoje.")
        self.__ultima_alimentacao = dia
        return self.racao_diaria_kg()

    def foi_alimentado_hoje(self, hoje: date | None = None) -> bool:
        return self.__ultima_alimentacao == _dia(hoje)

    def racao_diaria_kg(self) -> float:
        return round(self.get_peso_kg() * self.PERCENTUAL_PESO_DIETA, 2)

    # ---------- banho / higiene ----------
    def dar_banho(self, hoje: date | None = None) -> str:
        self.__ultimo_banho = _dia(hoje)
        return f"{self.get_nome()} tomou banho."

    def dias_sem_banho(self, hoje: date | None = None) -> int | None:
        """Dias desde o último banho; None se nunca tomou."""
        if self.__ultimo_banho is None:
            return None
        return (_dia(hoje) - self.__ultimo_banho).days

    def precisa_banho(self, hoje: date | None = None) -> bool:
        dias = self.dias_sem_banho(hoje)
        return dias is None or dias >= self.INTERVALO_BANHO_DIAS

    # ---------- contrato que cada espécie deve cumprir ----------
    @abstractmethod
    def get_dieta(self) -> str: ...

    # ---------- gravação em JSON ----------
    def para_dicionario(self) -> dict:
        """Estado do animal em tipos simples (texto/número/lista), pronto para virar JSON."""
        return {
            "especie": type(self).__name__,
            "nome": self.__nome,
            "idade": self.__idade,
            "peso_kg": self.__peso_kg,
            "vacinas": [v.para_dicionario() for v in self.__vacinas],
            "ultima_alimentacao": _data_para_texto(self.__ultima_alimentacao),
            "ultimo_banho": _data_para_texto(self.__ultimo_banho),
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> "Animal":
        """Recria o animal; `cls` é a espécie concreta (Golfinho, Tubarao...)."""
        animal = cls(dados["nome"], dados["idade"], dados["peso_kg"])
        animal.__vacinas = [Vacina.de_dicionario(v) for v in dados["vacinas"]]
        animal.__ultima_alimentacao = _texto_para_data(dados["ultima_alimentacao"])
        animal.__ultimo_banho = _texto_para_data(dados["ultimo_banho"])
        return animal

    # ---------- apresentação ----------
    def pendencias(self, hoje: date | None = None) -> list[str]:
        itens = []
        if not self.foi_alimentado_hoje(hoje):
            itens.append("não alimentado hoje")
        if self.precisa_banho(hoje):
            dias = self.dias_sem_banho(hoje)
            itens.append("nunca tomou banho" if dias is None else f"{dias} dias sem banho")
        faltando = self.vacinas_pendentes(hoje)
        if faltando:
            itens.append("vacinas pendentes: " + ", ".join(faltando))
        return itens

    def __str__(self) -> str:
        return f"{type(self).__name__} {self.get_nome()} ({self.get_idade()} anos, {self.get_peso_kg()} kg)"
