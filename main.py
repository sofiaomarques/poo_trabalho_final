from pathlib import Path

from zoo.excecoes import ArquivoZooError
from zoo.interface.menu import criar_zoologico_exemplo, executar
from zoo.servicos.persistencia import carregar, salvar

ARQUIVO = Path(__file__).parent / "dados" / "zoo.json"


def iniciar():
    """Carrega os dados salvos; se não existirem (ou estiverem quebrados), usa os de exemplo."""
    if ARQUIVO.exists():
        try:
            return carregar(ARQUIVO)
        except ArquivoZooError as erro:
            copia = ARQUIVO.with_suffix(".corrompido")
            ARQUIVO.replace(copia)
            print(f"Aviso: {erro}\nO arquivo foi guardado como '{copia.name}'; iniciando com dados de exemplo.")
    zoo = criar_zoologico_exemplo()
    salvar(zoo, ARQUIVO)
    return zoo


if __name__ == "__main__":
    executar(iniciar(), ARQUIVO)
