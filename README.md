# Sistema de Administração de Zoológico

**Programação Orientada a Objetos 26.2 — Projeto Final**
Centro de Informática — Universidade Federal da Paraíba

- **Grupo:** Henrique Guimarães, Lucas Todaro, Matheus Brito e Sofia Marques
- **Código-fonte:** https://github.com/sofiaomarques/poo_trabalho_final
- **Linguagem:** Python 3.10+

## Como rodar

Requisito: Python 3.10 ou mais novo. Não precisa instalar nenhuma biblioteca.

```bash
python3 main.py
```

O menu abre com alguns animais e tanques já cadastrados. Digite o número da opção e aperte Enter. Para sair, digite `0`. Os dados são gravados em `dados/zoo.json` a cada alteração; para voltar aos dados de exemplo, apague a pasta `dados`.

---

## 1. Introdução

Zoológicos precisam acompanhar a rotina de cada animal: se tomou as vacinas exigidas para a sua espécie, se foi alimentado no dia e há quanto tempo não toma banho. Fazer esse controle de cabeça ou em planilhas soltas leva a esquecimentos e é muito custoso.

Este projeto é um sistema de console para administrar essa rotina. Para manter o problema com um tamanho viável, a primeira versão cobre **animais aquáticos** (golfinho, tubarão, tartaruga marinha, pinguim e peixe-boi). A modelagem foi pensada para crescer: como o sistema depende da classe-mãe `Animal`, novos grupos (aves, mamíferos terrestres, répteis) podem entrar criando novas subclasses, sem alterar o que já existe.

Funcionalidades:
- cadastrar animais e listar o estado de cada um;
- registrar alimentação (no máximo uma vez por dia) e calcular a ração diária;
- registrar banho/higienização e informar há quantos dias ocorreu o último;
- registrar vacinas, com validade, e apontar as obrigatórias da espécie que faltam ou venceram;
- relatório de pendências do dia;
- tanques com capacidade, profundidade e tipo de água, que recusam animais incompatíveis;
- gravação e leitura dos dados em arquivo JSON.

## 2. Modelagem do problema

### 2.1 Diagrama de classes (UML)
```mermaid
classDiagram
    class Animal {
        <<abstract>>
        -nome
        -idade
        -peso_kg
        -vacinas : list~Vacina~
        -ultima_alimentacao
        -ultimo_banho
        +get_nome() / set_nome()
        +get_idade() / set_idade()
        +get_peso_kg() / set_peso_kg()
        +vacinar()
        +esta_vacinado()
        +vacinas_pendentes()
        +alimentar()
        +foi_alimentado_hoje()
        +racao_diaria_kg()
        +dar_banho()
        +dias_sem_banho()
        +precisa_banho()
        +pendencias()
        +para_dicionario()
        +de_dicionario()
        +get_dieta()*
    }
    class AnimalAquatico {
        +AGUA_SALGADA
        +PROFUNDIDADE_MINIMA_M
        +dar_banho()
        +tipo_de_agua()
    }
    class Golfinho
    class Tubarao
    class TartarugaMarinha
    class Pinguim
    class PeixeBoi
    class Vacina {
        +nome
        +data_aplicacao
        +validade_dias
        +valida_em()
        +get_vence_em()
    }
    class Tanque {
        -nome
        -capacidade
        -profundidade_m
        -agua_salgada
        -animais : list~AnimalAquatico~
        +adicionar()
        +remover()
    }
    class Zoologico {
        -nome
        -animais : list~Animal~
        -tanques : list~Tanque~
        +cadastrar_animal()
        +cadastrar_tanque()
        +buscar_animal()
        +alojar()
        +alimentar_todos()
        +relatorio_pendencias()
    }
    class ZooError {
        <<exception>>
    }

    Animal <|-- AnimalAquatico
    AnimalAquatico <|-- Golfinho
    AnimalAquatico <|-- Tubarao
    AnimalAquatico <|-- TartarugaMarinha
    AnimalAquatico <|-- Pinguim
    AnimalAquatico <|-- PeixeBoi
    Animal "1" o-- "*" Vacina
    Tanque "1" o-- "*" AnimalAquatico
    Zoologico "1" o-- "*" Animal
    Zoologico "1" o-- "*" Tanque
    ZooError <|-- DadoInvalidoError
    ZooError <|-- AnimalNaoEncontradoError
    ZooError <|-- AnimalJaAlimentadoError
    ZooError <|-- TanqueCheioError
    ZooError <|-- HabitatIncompativelError
    ZooError <|-- ArquivoZooError
```

### 2.2 Conceitos de orientação a objetos aplicados

| Conceito | Como aparece no projeto |
|---|---|
| **Classes e pacotes** | Três pacotes: `modelos` (entidades), `servicos` (regras de administração e persistência) e `interface` (menu de console). |
| **Encapsulamento** | Atributos privados (`__nome`, `__peso_kg`...) acessados por `get_x()` e `set_x()`. Os setters validam o tipo e o valor e lançam `DadoInvalidoError` (por exemplo, idade em texto ou peso menor ou igual a zero). Listas internas são entregues como `tuple`, para quem está de fora não alterá-las. `Vacina` é imutável (`frozen`). |
| **Herança** | `Animal → AnimalAquatico → Golfinho / Tubarao / TartarugaMarinha / Pinguim / PeixeBoi`. Vacina, alimentação e banho são escritos uma única vez em `Animal` e herdados por todas as espécies. |
| **Collection** | `list` em `Animal` (vacinas), `Tanque` (animais) e `Zoologico` (animais e tanques), além de dicionários e tuplas. |
| **Polimorfismo** | `get_dieta()` é abstrato em `Animal` e cada espécie devolve a sua. `dar_banho()` é sobrescrito em `AnimalAquatico` (higieniza o tanque). Atributos de classe como `VACINAS_OBRIGATORIAS` e `INTERVALO_BANHO_DIAS` mudam por espécie, e `Animal` usa o valor certo sem saber qual espécie é. `Zoologico` só conhece `Animal`. |
| **Estruturas básicas** | Laços, condicionais, funções, dicionários, compreensões de lista, tipos com anotação. |
| **Exceções** | Hierarquia própria com base em `ZooError` (ver diagrama). O menu captura `ZooError` e `ValueError` e mostra a mensagem, sem encerrar o programa. |

Classes abstratas: `Animal` não pode ser instanciada diretamente, porque `get_dieta()` é abstrato.

### 2.3 Regras 

- **Vacinado:** o animal está vacinado se, para cada vacina obrigatória da espécie, existe uma aplicação ainda dentro da validade.
- **Nome da vacina:** só são aceitas as vacinas da lista da espécie. A comparação ignora maiúsculas e acentos (`morbilivirus` vale como `Morbilivírus`), e a vacina é gravada com o nome oficial. Um nome fora da lista lança `DadoInvalidoError`.
- **Alimentado no dia:** a segunda tentativa de alimentar no mesmo dia lança `AnimalJaAlimentadoError`.
- **Banho:** o sistema calcula os dias desde o último banho e compara com o intervalo da espécie (3 dias no golfinho, 15 na tartaruga, por exemplo). Quem nunca tomou banho sempre aparece como pendente.
- **Tanque:** só aceita animal se houver vaga (`TanqueCheioError`), se o tipo de água combinar e se a profundidade for suficiente (`HabitatIncompativelError`).

### 2.4 Convenções adotadas

- Nomes de classes, métodos e variáveis em português, sem acentos nos identificadores.
- Atributos privados com `__`; acesso por `get_` e `set_`.
- Cada módulo tem uma responsabilidade: modelos não imprimem nada, e só o `menu.py` conversa com o usuário.
- Métodos que dependem da data aceitam `hoje` como parâmetro opcional, o que permite simular outros dias.

---

## 3. Ferramentas utilizadas

- **Linguagem:** Python 3.10 ou mais novo.
- **Bibliotecas:** apenas a biblioteca padrão (`abc`, `dataclasses`, `datetime`, `json`, `pathlib`). Nenhuma instalação extra.
- **IDE/editor:** Visual Studio Code.
- **Controle de versão:** Git e GitHub.
- **Diagrama:** Mermaid, escrito neste próprio README.

### Estrutura de pacotes

```
.
├── main.py                     # ponto de entrada
├── README.md
└── zoo/
    ├── excecoes.py             # ZooError e exceções filhas
    ├── modelos/
    │   ├── vacina.py           # Vacina
    │   ├── animal.py           # Animal (classe abstrata)
    │   ├── animal_aquatico.py  # AnimalAquatico
    │   ├── especies.py         # Golfinho, Tubarao, TartarugaMarinha, Pinguim, PeixeBoi
    │   └── tanque.py           # Tanque
    ├── servicos/
    │   ├── zoologico.py        # administração do zoológico
    │   └── persistencia.py     # leitura e gravação em JSON
    └── interface/
        └── menu.py             # menu de console e dados de exemplo
```

---

## 4. Resultados e considerações finais

### Resultados

O sistema roda pelo terminal e cobre o controle de vacinas, alimentação e banho dos animais aquáticos, com tanques e gravação em arquivo. Todos os conceitos de orientação a objetos pedidos na especificação estão aplicados, e o tratamento de erros evita que uma entrada inválida encerre o programa.

A expansão para o zoológico inteiro foi o critério central da modelagem: para incluir mamíferos terrestres, por exemplo, basta criar `AnimalTerrestre(Animal)` e suas espécies, sem alterar `Animal` nem `Zoologico`.

### Limitações

- Interface apenas em console.
- Não há opções de editar ou excluir um animal pelo menu (os métodos `set_` já existem nas classes).
- Valores de dieta, vacinas e intervalos de banho são ilustrativos, e não dados veterinários.

### Dificuldades encontradas

<!-- RASCUNHO: revisar e ajustar com as experiências reais do grupo -->

- **Encapsulamento em Python:** a linguagem não tem `private` como Java. Tivemos que entender o *name mangling* dos atributos com `__` e por que `de_dicionario()` consegue preencher esses atributos (ele é um método da própria classe).
- **Gravar relações entre objetos em JSON:** um tanque guarda objetos `Animal`, mas o JSON só guarda texto e números. A solução foi gravar o nome de cada animal no tanque e, ao carregar, recriar primeiro os animais e depois religar cada nome ao objeto certo.
- **Regras que dependem da data:** alimentação, banho e validade das vacinas mudam com o dia. Para testar sem esperar o dia seguinte, os métodos passaram a receber `hoje` como parâmetro opcional.
- **Pensar na expansão desde o início:** decidir o que fica em `Animal`, o que fica em `AnimalAquatico` e o que é de cada espécie levou algumas versões até o diagrama ficar estável.
- **Versão do Python:** parte do grupo tinha o Python 3.9 instalado, e a sintaxe de tipos `date | None` só funciona a partir do 3.10. Foi preciso atualizar o Python para rodar o projeto.
- **Trabalho em grupo com Git:** dividir as tarefas e juntar o código de quatro pessoas no mesmo repositório sem conflitos.

### Reflexão sobre a aprendizagem

<!-- RASCUNHO: revisar e ajustar com a percepção real do grupo -->

O projeto mostrou na prática para que servem os conceitos vistos em aula. A herança deixou de ser só um exemplo de livro quando percebemos que vacina, alimentação e banho foram escritos uma única vez em `Animal` e passaram a valer para todas as espécies. O polimorfismo ficou claro com `get_dieta()` e com os atributos de classe que cada espécie sobrescreve: o `Zoologico` trata todos os animais da mesma forma, sem saber qual é a espécie.

Também aprendemos que criar exceções próprias deixa o código mais organizado: as classes de modelo só lançam o erro, e o menu decide como mostrar a mensagem ao usuário. Em relação ao Python, a linguagem é simples de começar, mas exige disciplina para manter as convenções de orientação a objetos, já que ela não obriga o uso de atributos privados nem de tipos.

### Feedback e sugestões para a disciplina

<!-- RASCUNHO: revisar e ajustar com a opinião real do grupo -->

- O projeto final foi a parte que mais ajudou a fixar o conteúdo, porque obriga a tomar decisões de modelagem em vez de só seguir um exemplo.
- Sugerimos começar o projeto mais cedo no período, com uma entrega parcial do diagrama de classes, para receber retorno antes de escrever o código.
- Seria útil ter uma aula curta sobre Git e trabalho em grupo no início da disciplina.
- Mais exercícios práticos sobre exceções e classes abstratas ajudariam antes do projeto.
