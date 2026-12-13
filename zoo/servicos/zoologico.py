from datetime import date

from zoo.excecoes import AnimalJaAlimentadoError, AnimalNaoEncontradoError, DadoInvalidoError
from zoo.modelos.animal import Animal
from zoo.modelos.tanque import Tanque


class Zoologico:
    """Administra animais e tanques. Trabalha com `Animal` (não com espécies
    específicas), então qualquer nova subclasse funciona sem alterar esta classe."""

    def __init__(self, nome: str):
        self.__nome = nome
        self.__animais: list[Animal] = []
        self.__tanques: list[Tanque] = []

    def get_nome(self) -> str:
        return self.__nome

    def get_animais(self) -> tuple[Animal, ...]:
        return tuple(self.__animais)

    def get_tanques(self) -> tuple[Tanque, ...]:
        return tuple(self.__tanques)

    # ---------- cadastro ----------
    def cadastrar_animal(self, animal: Animal) -> None:
        if any(a.get_nome().lower() == animal.get_nome().lower() for a in self.__animais):
            raise DadoInvalidoError(f"Já existe um animal chamado '{animal.get_nome()}'.")
        self.__animais.append(animal)

    def cadastrar_tanque(self, tanque: Tanque) -> None:
        if any(t.get_nome().lower() == tanque.get_nome().lower() for t in self.__tanques):
            raise DadoInvalidoError(f"Já existe um tanque chamado '{tanque.get_nome()}'.")
        self.__tanques.append(tanque)

    def buscar_animal(self, nome: str) -> Animal:
        for animal in self.__animais:
            if animal.get_nome().lower() == nome.strip().lower():
                return animal
        raise AnimalNaoEncontradoError(f"Animal '{nome}' não encontrado.")

    def buscar_tanque(self, nome: str) -> Tanque:
        for tanque in self.__tanques:
            if tanque.get_nome().lower() == nome.strip().lower():
                return tanque
        raise DadoInvalidoError(f"Tanque '{nome}' não encontrado.")

    def alojar(self, nome_animal: str, nome_tanque: str) -> None:
        animal = self.buscar_animal(nome_animal)
        # Se já estava em outro tanque, só sai de lá depois de entrar no novo.
        atual = None
        for tanque in self.__tanques:
            if animal in tanque.get_animais():
                atual = tanque
        self.buscar_tanque(nome_tanque).adicionar(animal)
        if atual is not None:
            atual.remover(animal)

    # ---------- rotina ----------
    def alimentar_todos(self, hoje: date | None = None) -> list[str]:
        """Alimenta quem ainda não comeu; ignora (sem parar) quem já foi alimentado."""
        log = []
        for animal in self.__animais:
            try:
                kg = animal.alimentar(hoje)
                log.append(f"{animal.get_nome()}: {kg} kg de {animal.get_dieta().lower()}")
            except AnimalJaAlimentadoError as erro:
                log.append(str(erro))
        return log

    def relatorio_pendencias(self, hoje: date | None = None) -> dict[str, list[str]]:
        """{nome do animal: [pendências]} apenas dos animais com algo a fazer."""
        return {a.get_nome(): p for a in self.__animais if (p := a.pendencias(hoje))}
