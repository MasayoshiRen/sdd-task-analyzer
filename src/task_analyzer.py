"""Análise de tarefas e indicadores de produtividade (TaskAnalyzer).

Implementação orientada pelo contrato em specs/task_analyzer_spec.md.
As decisões ainda não estabelecidas no contrato devem ser revisadas antes
que esta implementação seja homologada.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Literal, NotRequired, TypedDict


logger = logging.getLogger(__name__)

Prioridade = Literal["baixa", "media", "alta"]
Status = Literal["concluida", "pendente", "cancelada"]
PRIORIDADES: tuple[Prioridade, ...] = ("baixa", "media", "alta")
STATUS_VALIDOS: tuple[Status, ...] = ("concluida", "pendente", "cancelada")


class TaskValidationError(ValueError):
    """Indica que os dados de uma tarefa não atendem ao contrato."""


class TaskInput(TypedDict):
    """Estrutura de entrada especificada para cada tarefa."""

    id_tarefa: int
    data_criacao: datetime
    prazo: datetime
    prioridade: Prioridade
    status: Status
    data_inicio: NotRequired[datetime | None]
    data_conclusao: NotRequired[datetime | None]


class IndicadoresPrioridade(TypedDict):
    """Indicadores associados a uma classificação de prioridade."""

    quantidade_concluidas: int
    tmp_medio_conclusao_min: float
    tax_percent_atraso: float


class TaskOutput(TypedDict):
    """Saídas do contrato executável do TaskAnalyzer."""

    tmp_medio_conclusao_min: float
    tax_percent_atraso: float
    qntdd_tarefas: int
    index_prioridade: dict[str, IndicadoresPrioridade]


def _validar_data_utc(valor: object, campo: str, id_tarefa: int) -> datetime:
    """Verifica se um valor é uma data e hora no fuso UTC.

    Args:
        valor: Valor recebido no campo da tarefa.
        campo: Nome do campo de data.
        id_tarefa: Identificador para contextualizar erros.

    Returns:
        Valor validado como datetime em UTC.

    Raises:
        TaskValidationError: Se o valor não representar um datetime em UTC.
    """
    if (
        not isinstance(valor, datetime)
        or valor.tzinfo is None
        or valor.utcoffset() != timedelta(0)
    ):
        raise TaskValidationError(
            f"Tarefa {id_tarefa}: '{campo}' deve ser datetime com fuso UTC."
        )
    return valor


def _validar_tarefa(tarefa: TaskInput, ids_encontrados: set[int]) -> None:
    """Valida os campos obrigatórios, as opções e a ordem das datas.

    Args:
        tarefa: Registro a ser validado.
        ids_encontrados: Identificadores das tarefas já verificadas.

    Raises:
        TaskValidationError: Se os dados violarem o contrato.
    """
    if not isinstance(tarefa, dict):
        raise TaskValidationError("Cada tarefa deve ser um dicionário.")

    obrigatorios = (
        "id_tarefa", "data_criacao", "prazo", "prioridade", "status"
    )
    for campo in obrigatorios:
        if campo not in tarefa or tarefa[campo] is None:
            raise TaskValidationError(f"Campo obrigatório ausente: '{campo}'.")

    identificador = tarefa["id_tarefa"]
    if type(identificador) is not int:
        raise TaskValidationError("'id_tarefa' deve ser um inteiro.")
    if identificador in ids_encontrados:
        raise TaskValidationError(f"Identificador repetido: {identificador}.")
    ids_encontrados.add(identificador)

    if tarefa["prioridade"] not in PRIORIDADES:
        raise TaskValidationError(
            f"Tarefa {identificador}: prioridade deve ser baixa, media ou alta."
        )
    if tarefa["status"] not in STATUS_VALIDOS:
        raise TaskValidationError(
            f"Tarefa {identificador}: status inválido."
        )

    criacao = _validar_data_utc(
        tarefa["data_criacao"], "data_criacao", identificador
    )
    _validar_data_utc(tarefa["prazo"], "prazo", identificador)

    inicio = tarefa.get("data_inicio")
    conclusao = tarefa.get("data_conclusao")
    if inicio is not None:
        inicio = _validar_data_utc(inicio, "data_inicio", identificador)
    if conclusao is not None:
        conclusao = _validar_data_utc(
            conclusao, "data_conclusao", identificador
        )
        if conclusao < criacao:
            raise TaskValidationError(
                f"Tarefa {identificador}: conclusão anterior à criação."
            )
        if inicio is not None and conclusao < inicio:
            raise TaskValidationError(
                f"Tarefa {identificador}: conclusão anterior ao início."
            )


def _duracao_em_minutos(tarefa: TaskInput) -> float:
    """Calcula o tempo de execução de uma tarefa concluída.

    Args:
        tarefa: Tarefa cujo status é 'concluida'.

    Returns:
        Duração em minutos.

    Raises:
        TaskValidationError: Se faltarem datas necessárias ao cálculo.
    """
    inicio = tarefa.get("data_inicio")
    conclusao = tarefa.get("data_conclusao")
    if inicio is None or conclusao is None:
        # O contrato permite datas opcionais, mas não define como calcular
        # a duração de uma tarefa concluída quando elas estiverem ausentes.
        raise TaskValidationError(
            f"Tarefa {tarefa['id_tarefa']}: o contrato não define o cálculo "
            "para tarefa concluída sem data_inicio ou data_conclusao."
        )
    return (conclusao - inicio).total_seconds() / 60


def _resumir_concluidas(tarefas: list[TaskInput]) -> IndicadoresPrioridade:
    """Calcula os indicadores de um grupo de tarefas concluídas.

    Args:
        tarefas: Tarefas concluídas de um mesmo conjunto.

    Returns:
        Quantidade, média em minutos e percentual de atraso.
    """
    quantidade = len(tarefas)
    if quantidade == 0:
        # Convenção proposta para percentuais sem denominador; o contrato
        # ainda deve estabelecer formalmente esse resultado.
        return {
            "quantidade_concluidas": 0,
            "tmp_medio_conclusao_min": 0.0,
            "tax_percent_atraso": 0.0,
        }

    total_minutos = sum(_duracao_em_minutos(tarefa) for tarefa in tarefas)
    quantidade_atrasadas = sum(
        tarefa["data_conclusao"] > tarefa["prazo"] for tarefa in tarefas
    )
    return {
        "quantidade_concluidas": quantidade,
        "tmp_medio_conclusao_min": round(total_minutos / quantidade, 2),
        "tax_percent_atraso": round(
            quantidade_atrasadas * 100 / quantidade, 2
        ),
    }
def analyze_tasks(tasks: list[TaskInput]) -> TaskOutput:
    """Analisa tarefas segundo os indicadores especificados no contrato.

    Somente tarefas com status 'concluida' entram nos cálculos de tempo
    e atraso. Outras tarefas podem ser recebidas, mas não entram nessas
    médias. O processamento não grava informações em arquivos.

    Args:
        tasks: Lista de tarefas com os campos definidos no contrato.

    Returns:
        Dicionário com média em minutos, taxa de atraso, quantidade de
        tarefas atrasadas e indicadores por prioridade.

    Raises:
        TaskValidationError: Se uma tarefa violar as regras de validação.
    """
    if not isinstance(tasks, list):
        raise TaskValidationError("A entrada deve ser uma lista de tarefas.")

    logger.info("evento=analise_iniciada total_tarefas=%d", len(tasks))
    ids_encontrados: set[int] = set()
    for tarefa in tasks:
        _validar_tarefa(tarefa, ids_encontrados)

    concluidas = [
        tarefa for tarefa in tasks if tarefa["status"] == "concluida"
    ]
    geral = _resumir_concluidas(concluidas)
    atrasadas = sum(
        tarefa["data_conclusao"] > tarefa["prazo"] for tarefa in concluidas
    )
    por_prioridade = {
        prioridade: _resumir_concluidas(
            [
                tarefa
                for tarefa in concluidas
                if tarefa["prioridade"] == prioridade
            ]
        )
        for prioridade in PRIORIDADES
    }

    logger.info(
        "evento=analise_concluida total_concluidas=%d total_atrasadas=%d",
        len(concluidas), atrasadas,
    )
    return {
        "tmp_medio_conclusao_min": geral["tmp_medio_conclusao_min"],
        "tax_percent_atraso": geral["tax_percent_atraso"],
        "qntdd_tarefas": atrasadas,
        "index_prioridade": por_prioridade,
    }