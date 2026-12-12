"""Espécies concretas. Valores (dieta, vacinas, intervalos) são ilustrativos."""

from zoo.modelos.animal_aquatico import AnimalAquatico

class Golfinho(AnimalAquatico):
    VACINAS_OBRIGATORIAS = ("Polivalente", "Morbilivírus")
    INTERVALO_BANHO_DIAS = 3
    PERCENTUAL_PESO_DIETA = 0.05
    PROFUNDIDADE_MINIMA_M = 4.0

    def get_dieta(self) -> str:
        return "Peixes e lulas"

class Tubarao(AnimalAquatico):
    VACINAS_OBRIGATORIAS = ("Polivalente",)
    INTERVALO_BANHO_DIAS = 10
    PERCENTUAL_PESO_DIETA = 0.02
    PROFUNDIDADE_MINIMA_M = 5.0

    def get_dieta(self) -> str:
        return "Peixes e crustáceos"


class TartarugaMarinha(AnimalAquatico):
    VACINAS_OBRIGATORIAS = ("Polivalente",)
    INTERVALO_BANHO_DIAS = 15
    PERCENTUAL_PESO_DIETA = 0.01
    PROFUNDIDADE_MINIMA_M = 1.5

    def get_dieta(self) -> str:
        return "Algas, águas-vivas e crustáceos"


class Pinguim(AnimalAquatico):
    VACINAS_OBRIGATORIAS = ("Polivalente", "Aspergilose")
    INTERVALO_BANHO_DIAS = 5
    PERCENTUAL_PESO_DIETA = 0.15
    PROFUNDIDADE_MINIMA_M = 1.5

    def get_dieta(self) -> str:
        return "Sardinhas e krill"


class PeixeBoi(AnimalAquatico):
    """Exemplo de espécie de água doce, para testar compatibilidade de tanque."""

    AGUA_SALGADA = False
    VACINAS_OBRIGATORIAS = ("Polivalente",)
    INTERVALO_BANHO_DIAS = 7
    PERCENTUAL_PESO_DIETA = 0.08
    PROFUNDIDADE_MINIMA_M = 2.0

    def get_dieta(self) -> str:
        return "Plantas aquáticas"


# Registro pra criar os animais pelo nome da espécie
ESPECIES = {
    "golfinho": Golfinho,
    "tubarao": Tubarao,
    "tartaruga": TartarugaMarinha,
    "pinguim": Pinguim,
    "peixe-boi": PeixeBoi,
}
