from datetime import date
from zoo.modelos.animal import Animal

class AnimalAquatico(Animal):
    """Animal que depende de água para viver (herda tudo de Animal).

    Acrescenta o que só faz sentido para aquáticos: tipo de água e
    profundidade mínima do habitat. Para expandir o zoológico, basta criar
    outras classes intermediárias (AnimalTerrestre, Ave...) ao lado desta.
    """

    AGUA_SALGADA: bool = True
    PROFUNDIDADE_MINIMA_M: float = 2.0

    def dar_banho(self, hoje: date | None = None) -> str:
        # Polimorfismo: aquático não "toma banho" como terrestre; higieniza o habitat.
        super().dar_banho(hoje)
        return f"{self.get_nome()} foi higienizado (limpeza e troca parcial da água do tanque)."

    def tipo_de_agua(self) -> str:
        return "salgada" if self.AGUA_SALGADA else "doce"
