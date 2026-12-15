from datetime import date, timedelta
from pathlib import Path
from zoo.excecoes import ZooError
from zoo.modelos.especies import ESPECIES, Golfinho, Pinguim, TartarugaMarinha, Tubarao
from zoo.modelos.tanque import Tanque
from zoo.servicos.persistencia import salvar
from zoo.servicos.zoologico import Zoologico

def criar_zoologico_exemplo() -> Zoologico:
    """Dados iniciais (a especificação recomenda já vir com cadastros)"""
    hoje = date.today()
    zoo = Zoologico("Zoo Aquático")

    zoo.cadastrar_tanque(Tanque("Oceanário", capacidade=3, profundidade_m=8))
    zoo.cadastrar_tanque(Tanque("Lagoa", capacidade=4, profundidade_m=2))

    sofia = Golfinho("Sofia", 8, 180)
    matheus = Tubarao("Matheus", 12, 400)
    lucas = TartarugaMarinha("Lucas", 40, 150)
    henrique = Pinguim("Henrique", 3, 5)

    sofia.vacinar("Polivalente", hoje - timedelta(days=30))
    sofia.vacinar("Morbilivírus", hoje - timedelta(days=30))
    sofia.alimentar(hoje)
    sofia.dar_banho(hoje - timedelta(days=1))

    matheus.vacinar("Polivalente", hoje - timedelta(days=400))  # vencida
    lucas.vacinar("Polivalente", hoje - timedelta(days=10))
    lucas.dar_banho(hoje - timedelta(days=20))

    for animal in (sofia, matheus, lucas, henrique):
        zoo.cadastrar_animal(animal)
    zoo.alojar("Sofia", "Oceanário")
    zoo.alojar("Matheus", "Oceanário")
    zoo.alojar("Lucas", "Oceanário")
    zoo.alojar("Henrique", "Lagoa")
    return zoo


MENU = """
===== Zoológico — Animais Aquáticos =====
1. Listar animais
2. Cadastrar animal
3. Alimentar um animal
4. Alimentar todos
5. Dar banho / higienizar
6. Vacinar
7. Relatório de pendências
8. Listar tanques
9. Alojar animal em tanque
0. Sair
"""


SOMENTE_LEITURA = {"1", "7", "8"}  # opções que não alteram nada: não precisam gravar


def _escolher_especie() -> type:
    chave = input(f"Espécie {sorted(ESPECIES)}: ").strip().lower()
    if chave not in ESPECIES:
        raise ZooError(f"Espécie '{chave}' desconhecida.")
    return ESPECIES[chave]


def _listar(zoo: Zoologico) -> None:
    hoje = date.today()
    for animal in zoo.get_animais():
        dias = animal.dias_sem_banho(hoje)
        print(f"- {animal}")
        print(f"    alimentado hoje: {'sim' if animal.foi_alimentado_hoje(hoje) else 'não'}"
              f" | vacinado: {'sim' if animal.esta_vacinado(hoje) else 'não'}"
              f" | último banho: {'nunca' if dias is None else f'há {dias} dia(s)'}")


def _cadastrar(zoo: Zoologico) -> None:
    classe = _escolher_especie()
    nome = input("Nome: ")
    idade = int(input("Idade (anos): "))
    peso = float(input("Peso (kg): ").replace(",", "."))
    zoo.cadastrar_animal(classe(nome, idade, peso))
    print("Animal cadastrado.")


def _vacinar(zoo: Zoologico) -> None:
    animal = zoo.buscar_animal(input("Nome do animal: "))
    print(f"Obrigatórias: {', '.join(animal.VACINAS_OBRIGATORIAS)}")
    animal.vacinar(input("Vacina aplicada: "))
    print("Vacina registrada.")


def _alimentar(zoo: Zoologico) -> None:
    animal = zoo.buscar_animal(input("Nome: "))
    kg = animal.alimentar()
    print(f"{animal.get_nome()} recebeu {kg} kg de {animal.get_dieta().lower()}.")


def _dar_banho(zoo: Zoologico) -> None:
    animal = zoo.buscar_animal(input("Nome: "))
    print(animal.dar_banho())


def _alojar(zoo: Zoologico) -> None:
    animal = input("Animal: ")
    tanque = input("Tanque: ")
    zoo.alojar(animal, tanque)
    print(f"{animal} alojado em '{tanque}'.")


def _listar_tanques(zoo: Zoologico) -> None:
    for tanque in zoo.get_tanques():
        print(tanque)


def _pendencias(zoo: Zoologico) -> None:
    relatorio = zoo.relatorio_pendencias()
    if not relatorio:
        print("Nenhuma pendência. Tudo em dia!")
    for nome, itens in relatorio.items():
        print(f"- {nome}: " + "; ".join(itens))


def executar(zoo: Zoologico, arquivo: Path) -> None:
    acoes = {
        "1": _listar,
        "2": _cadastrar,
        "3": _alimentar,
        "4": lambda z: print("\n".join(z.alimentar_todos())),
        "5": _dar_banho,
        "6": _vacinar,
        "7": _pendencias,
        "8": _listar_tanques,
        "9": _alojar,
    }
    while True:
        print(MENU)
        opcao = input("Opção: ").strip()
        if opcao == "0":
            print("Até logo!")
            return
        if opcao not in acoes:
            print("Opção inválida.")
            continue
        try:
            acoes[opcao](zoo)
            if opcao not in SOMENTE_LEITURA:
                salvar(zoo, arquivo)   # grava após cada alteração, para não perder dados
        except ZooError as erro:       # erros de regra do domínio
            print(f"Erro: {erro}")
        except ValueError:             # int()/float() com texto inválido
            print("Erro: valor numérico inválido.")
        except Exception as erro:      # qualquer outro erro: avisa e continua no menu
            print(f"Erro inesperado: {erro}")
