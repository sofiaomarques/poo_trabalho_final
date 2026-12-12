from zoo.excecoes import DadoInvalidoError, HabitatIncompativelError, TanqueCheioError
from zoo.modelos.animal_aquatico import AnimalAquatico

class Tanque:
    """Habitat aquático que guarda uma lista de animais."""
    def __init__(self, nome: str, capacidade: int, profundidade_m: float, agua_salgada: bool = True):
        if not nome or not nome.strip():
            raise DadoInvalidoError("O nome do tanque não pode ser vazio.")
        if capacidade <= 0 or profundidade_m <= 0:
            raise DadoInvalidoError("Capacidade e profundidade devem ser positivas.")
        self.__nome = nome.strip()
        self.__capacidade = capacidade
        self.__profundidade_m = profundidade_m
        self.__agua_salgada = agua_salgada
        self.__animais: list[AnimalAquatico] = []

    def get_nome(self) -> str:
        return self.__nome
    def get_capacidade(self) -> int:
        return self.__capacidade
    def get_animais(self) -> tuple[AnimalAquatico, ...]:
        return tuple(self.__animais)

    def adicionar(self, animal: AnimalAquatico) -> None:
        if animal in self.__animais:
            raise DadoInvalidoError(f"{animal.get_nome()} já está neste tanque.")
        if len(self.__animais) >= self.__capacidade:
            raise TanqueCheioError(f"O tanque '{self.__nome}' está cheio ({self.__capacidade}).")
        if animal.AGUA_SALGADA != self.__agua_salgada:
            raise HabitatIncompativelError(
                f"{animal.get_nome()} precisa de água {animal.tipo_de_agua()}, "
                f"mas '{self.__nome}' é de água {'salgada' if self.__agua_salgada else 'doce'}."
            )
        if self.__profundidade_m < animal.PROFUNDIDADE_MINIMA_M:
            raise HabitatIncompativelError(
                f"{animal.get_nome()} precisa de {animal.PROFUNDIDADE_MINIMA_M} m de profundidade; "
                f"'{self.__nome}' tem {self.__profundidade_m} m."
            )
        self.__animais.append(animal)

    def remover(self, animal: AnimalAquatico) -> None:
        if animal not in self.__animais:
            raise DadoInvalidoError(f"{animal.get_nome()} não está no tanque '{self.__nome}'.")
        self.__animais.remove(animal)

    def para_dicionario(self) -> dict:
        # Guarda só os nomes dos animais; quem recarrega religa cada nome ao animal.
        return {
            "nome": self.__nome,
            "capacidade": self.__capacidade,
            "profundidade_m": self.__profundidade_m,
            "agua_salgada": self.__agua_salgada,
            "animais": [a.get_nome() for a in self.__animais],
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> "Tanque":
        """Recria o tanque vazio; os animais são alojados depois, pelo carregador."""
        return cls(dados["nome"], dados["capacidade"], dados["profundidade_m"], dados["agua_salgada"])

    def __str__(self) -> str:
        agua = "salgada" if self.__agua_salgada else "doce"
        return (f"Tanque '{self.__nome}' — água {agua}, {self.__profundidade_m} m, "
                f"{len(self.__animais)}/{self.__capacidade} animais")
