"""Leitura e gravação do zoológico em um arquivo JSON."""

import json
from pathlib import Path

from zoo.excecoes import ArquivoZooError, ZooError
from zoo.modelos.especies import ESPECIES
from zoo.modelos.tanque import Tanque
from zoo.servicos.zoologico import Zoologico

# "Golfinho" -> classe Golfinho, para recriar o objeto certo ao ler o arquivo.
_CLASSES_POR_NOME = {classe.__name__: classe for classe in ESPECIES.values()}


def salvar(zoo: Zoologico, caminho: Path) -> None:
    dados = {
        "nome": zoo.get_nome(),
        "animais": [a.para_dicionario() for a in zoo.get_animais()],
        "tanques": [t.para_dicionario() for t in zoo.get_tanques()],
    }
    temporario = caminho.with_suffix(".tmp")
    try:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        # Grava num arquivo temporário e só então troca: evita deixar o JSON pela metade
        temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
        temporario.replace(caminho)
    except OSError as erro:
        raise ArquivoZooError(f"Não foi possível gravar '{caminho}': {erro}") from erro


def carregar(caminho: Path) -> Zoologico:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        zoo = Zoologico(dados["nome"])
        for item in dados["animais"]:
            classe = _CLASSES_POR_NOME[item["especie"]]
            zoo.cadastrar_animal(classe.de_dicionario(item))
        for item in dados["tanques"]:
            tanque = Tanque.de_dicionario(item)
            zoo.cadastrar_tanque(tanque)
            for nome_animal in item["animais"]:
                tanque.adicionar(zoo.buscar_animal(nome_animal))
        return zoo
    except (OSError, ValueError, KeyError, TypeError, ZooError) as erro:
        # ValueError cobre JSON inválido e datas mal escritas
        raise ArquivoZooError(f"Arquivo '{caminho}' ilegível ou inválido: {erro!r}") from erro
