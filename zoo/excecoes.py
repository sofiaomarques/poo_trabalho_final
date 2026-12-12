"""Exceções do domínio do zoológico.

Todas herdam de ZooError, então quem chama pode capturar tudo de uma vez
(`except ZooError`) ou tratar cada caso separado
"""

class ZooError(Exception):
    """Erro base do sistema."""

class DadoInvalidoError(ZooError):
    """Valor inválido (nome vazio, peso negativo, data incoerente...)."""


class AnimalNaoEncontradoError(ZooError):
    """Nenhum animal cadastrado com o nome informado."""

class AnimalJaAlimentadoError(ZooError):
    """O animal já foi alimentado no dia."""


class TanqueCheioError(ZooError):
    """O tanque atingiu a capacidade máxima de animais."""


class HabitatIncompativelError(ZooError):
    """O tanque não atende às necessidades da espécie (água, profundidade)."""


class ArquivoZooError(ZooError):
    """Falha ao ler ou gravar o arquivo de dados (inexistente, corrompido, sem permissão)."""
