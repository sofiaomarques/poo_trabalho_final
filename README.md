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
        +VACINAS_OBRIGATORIAS
        +INTERVALO_BANHO_DIAS
        +PERCENTUAL_PESO_DIETA
        -nome
        -idade
        -peso_kg
        -vacinas : list~Vacina~
        -ultima_alimentacao
        -ultimo_banho
        +get_nome() / set_nome()
        +get_idade() / set_idade()
        +get_peso_kg() / set_peso_kg()
        +get_vacinas()
        +get_ultima_alimentacao()
        +get_ultimo_banho()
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
    class Golfinho {
        +get_dieta()
    }
    class Tubarao {
        +get_dieta()
    }
    class TartarugaMarinha {
        +get_dieta()
    }
    class Pinguim {
        +get_dieta()
    }
    class PeixeBoi {
        +get_dieta()
    }
    class Vacina {
        +nome
        +data_aplicacao
        +validade_dias
        +valida_em()
        +get_vence_em()
        +para_dicionario()
        +de_dicionario()
    }
    class Tanque {
        -nome
        -capacidade
        -profundidade_m
        -agua_salgada
        -animais : list~AnimalAquatico~
        +get_nome()
        +get_capacidade()
        +get_animais()
        +adicionar()
        +remover()
        +para_dicionario()
        +de_dicionario()
    }
    class Zoologico {
        -nome
        -animais : list~Animal~
        -tanques : list~Tanque~
        +get_nome()
        +get_animais()
        +get_tanques()
        +cadastrar_animal()
        +cadastrar_tanque()
        +buscar_animal()
        +buscar_tanque()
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
| **Encapsulamento** | Atributos privados (`__nome`, `__peso_kg`...) acessados por `get_x()` e `set_x()`. Os setters validam o valor e lançam `DadoInvalidoError` (por exemplo, nome vazio, idade negativa ou peso menor ou igual a zero). A conversão do que o usuário digita fica no menu: `int()` e `float()` lançam `ValueError` se vier texto, e o menu mostra a mensagem de erro. Listas internas são entregues como `tuple`, para quem está de fora não alterá-las. `Vacina` é imutável (`frozen`). |
| **Herança** | `Animal → AnimalAquatico → Golfinho / Tubarao / TartarugaMarinha / Pinguim / PeixeBoi`. Vacina, alimentação e banho são escritos uma única vez em `Animal` e herdados por todas as espécies. |
| **Collection** | `list` em `Animal` (vacinas), `Tanque` (animais) e `Zoologico` (animais e tanques), além de dicionários e tuplas. |
| **Polimorfismo** | `get_dieta()` é abstrato em `Animal` e cada espécie devolve a sua. `dar_banho()` é sobrescrito em `AnimalAquatico` (higieniza o tanque). Atributos de classe como `VACINAS_OBRIGATORIAS` e `INTERVALO_BANHO_DIAS` mudam por espécie, e `Animal` usa o valor certo sem saber qual espécie é. `Zoologico` só conhece `Animal`. |
| **Estruturas básicas** | Laços, condicionais, funções, dicionários, compreensões de lista, tipos com anotação. |
| **Exceções** | Hierarquia própria com base em `ZooError` (ver diagrama). O menu captura `ZooError` e `ValueError` e mostra a mensagem. Qualquer outro erro inesperado também é capturado: o menu avisa e continua, sem encerrar o programa. |

Classes abstratas: `Animal` não pode ser instanciada diretamente, porque `get_dieta()` é abstrato.

### 2.3 Regras 

- **Vacinado:** o animal está vacinado se, para cada vacina obrigatória da espécie, existe uma aplicação ainda dentro da validade.
- **Nome da vacina:** só são aceitas as vacinas da lista da espécie. A comparação ignora maiúsculas e espaços nas pontas (`morbilivírus` vale como `Morbilivírus`), mas não ignora acentos: `morbilivirus` sem acento é recusado. Quando o nome não bate, a mensagem de erro mostra as vacinas aceitas para a espécie. A vacina é gravada com o nome oficial. Um nome fora da lista lança `DadoInvalidoError`.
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

- **Encapsulamento em Python:** a linguagem não tem `private` como Java. Tivemos que entender o *name mangling* dos atributos com `__` e por que `de_dicionario()` consegue preencher esses atributos (ele é um método da própria classe).
- **Gravar relações entre objetos em JSON:** um tanque guarda objetos `Animal`, mas o JSON só guarda texto e números. A solução foi gravar o nome de cada animal no tanque e, ao carregar, recriar primeiro os animais e depois religar cada nome ao objeto certo.
- **Regras que dependem da data:** alimentação, banho e validade das vacinas mudam com o dia. Para testar sem esperar o dia seguinte, os métodos passaram a receber `hoje` como parâmetro opcional.
- **Pensar na expansão desde o início:** decidir o que fica em `Animal`, o que fica em `AnimalAquatico` e o que é de cada espécie levou algumas versões até o diagrama ficar estável.
- **Saber até onde validar:** no começo colocamos checagem de tipo em todos os setters e uma comparação de vacina que ignorava acentos. Depois vimos que isso deixava o código mais difícil de ler sem ganhar muito, porque o menu já converte a entrada com `int()` e `float()`. Acabamos tirando essas checagens e deixando só as validações de valor.

### Reflexão sobre a aprendizagem

O projeto foi maior do que os exercícios que fizemos durante o período, e foi aí que muita coisa vista em sala fez sentido de verdade. Com a herança, vacina, alimentação e banho foram escritos uma única vez em `Animal` e passaram a valer para todas as espécies. O polimorfismo ficou claro com `get_dieta()` e com os atributos de classe que cada espécie sobrescreve: o `Zoologico` trata todos os animais da mesma forma, sem saber qual é a espécie.

Também aprendemos que criar exceções próprias deixa o código mais organizado: as classes de modelo só lançam o erro, e o menu decide como mostrar a mensagem ao usuário. Em relação ao Python, a linguagem é simples de começar, mas exige disciplina para manter as convenções de orientação a objetos, já que ela não obriga o uso de atributos privados nem de tipos.

Outra coisa que aprendemos foi usar o Git direito. Trabalhando em quatro, precisamos usar branches e pull requests para um não apagar o que o outro fez, e revisar o PR antes de juntar na `main` ajudou a pegar erros cedo.

### Feedback e sugestões para a disciplina

Gostamos de ter um projeto final livre, em que o grupo escolhe o tema. Isso deu mais vontade de trabalhar e obrigou a gente a pensar na modelagem do zero, em vez de só seguir um enunciado pronto. As aulas com exemplos de código rodando também ajudaram bastante, principalmente nas partes de herança e polimorfismo.

Algumas sugestões:

- Ter mais exercícios práticos com exceções e com leitura e gravação de arquivos antes do projeto. Foram as partes em que mais travamos.
- Fazer um checkpoint no meio do projeto, com uma conversa rápida sobre o diagrama de classes. Um retorno nessa fase teria evitado algumas mudanças grandes que fizemos depois.
