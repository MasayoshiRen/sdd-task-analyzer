"""Testes de aceite do TaskAnalyzer com base na especificação SDD.

Execute a partir da raiz do projeto: python -m pytest -v
Os testes utilizam os nomes de saída e unidades do contrato atualmente enviado.
"""

from datetime import datetime, timezone

from unittest import TestCase

from src.task_analyzer import TaskInput, TaskValidationError, analyze_tasks


def _tarefas_cenario_1() -> list[TaskInput]:
    """Monta as três tarefas descritas nos cenários 1 e 4 da especificação.

    Returns:
        Lista de tarefas com datas em UTC.
    """
    return [
        {
            "id_tarefa": 1,
            "data_criacao": datetime(2026, 11, 5, 8, 0, tzinfo=timezone.utc),
            "data_inicio": datetime(2026, 11, 5, 9, 0, tzinfo=timezone.utc),
            "data_conclusao": datetime(2026, 11, 5, 10, 0, tzinfo=timezone.utc),
            "prazo": datetime(2026, 11, 5, 10, 30, tzinfo=timezone.utc),
            "prioridade": "media",
            "status": "concluida",
        },
        {
            "id_tarefa": 2,
            "data_criacao": datetime(2026, 11, 5, 8, 0, tzinfo=timezone.utc),
            "data_inicio": datetime(2026, 11, 5, 10, 0, tzinfo=timezone.utc),
            "data_conclusao": datetime(2026, 11, 5, 11, 30, tzinfo=timezone.utc),
            "prazo": datetime(2026, 11, 5, 11, 0, tzinfo=timezone.utc),
            "prioridade": "baixa",
            "status": "concluida",
        },
        {
            "id_tarefa": 3,
            "data_criacao": datetime(2026, 11, 5, 11, 0, tzinfo=timezone.utc),
            "data_inicio": datetime(2026, 11, 5, 12, 0, tzinfo=timezone.utc),
            "data_conclusao": datetime(2026, 11, 5, 12, 30, tzinfo=timezone.utc),
            "prazo": datetime(2026, 11, 5, 13, 0, tzinfo=timezone.utc),
            "prioridade": "alta",
            "status": "concluida",
        },
    ]

def test_cenario_1_calculo_geral() -> None:
    """Valida média, quantidade de atrasos e taxa dos cenários de aceite."""
    resultado = analyze_tasks(_tarefas_cenario_1())

    assert resultado["tmp_medio_conclusao_min"] == 60.00
    assert resultado["tax_percent_atraso"] == 33.33
    assert resultado["qntdd_tarefas"] == 1


def test_cenario_2_conclusao_anterior_a_criacao() -> None:
    """Exige TaskValidationError quando a conclusão antecede a criação."""
    tarefa: TaskInput = {
        "id_tarefa": 4,
        "data_criacao": datetime(2026, 11, 5, 9, 0, tzinfo=timezone.utc),
        "data_inicio": datetime(2026, 11, 5, 10, 0, tzinfo=timezone.utc),
        "data_conclusao": datetime(2026, 11, 5, 8, 59, tzinfo=timezone.utc),
        "prazo": datetime(2026, 11, 5, 12, 0, tzinfo=timezone.utc),
        "prioridade": "alta",
        "status": "concluida",
    }

    with TestCase().assertRaises(TaskValidationError):
        analyze_tasks([tarefa])


def test_cenario_3_sem_tarefas_concluidas() -> None:
    """Verifica média zero com tarefas pendentes e canceladas."""
    tarefas: list[TaskInput] = [
        {
            "id_tarefa": 5,
            "data_criacao": datetime(2026, 11, 5, 8, 0, tzinfo=timezone.utc),
            "prazo": datetime(2026, 11, 6, 8, 0, tzinfo=timezone.utc),
            "prioridade": "media",
            "status": "pendente",
        },
        {
            "id_tarefa": 6,
            "data_criacao": datetime(2026, 11, 5, 8, 0, tzinfo=timezone.utc),
            "prazo": datetime(2026, 11, 6, 8, 0, tzinfo=timezone.utc),
            "prioridade": "baixa",
            "status": "cancelada",
        },
    ]

    resultado = analyze_tasks(tarefas)

    assert resultado["tmp_medio_conclusao_min"] == 0.0
    assert resultado["qntdd_tarefas"] == 0


def test_cenario_4_indicadores_por_prioridade() -> None:
    """Confere as métricas individuais de alta, média e baixa prioridade."""
    indicadores = analyze_tasks(_tarefas_cenario_1())["index_prioridade"]

    assert indicadores["alta"] == {
        "quantidade_concluidas": 1,
        "tmp_medio_conclusao_min": 30.00,
        "tax_percent_atraso": 0.00,
    }
    assert indicadores["media"] == {
        "quantidade_concluidas": 1,
        "tmp_medio_conclusao_min": 60.00,
        "tax_percent_atraso": 0.00,
    }
    assert indicadores["baixa"] == {
        "quantidade_concluidas": 1,
        "tmp_medio_conclusao_min": 90.00,
        "tax_percent_atraso": 100.00,
    }


def test_caso_de_borda_lista_vazia() -> None:
    """Garante que uma lista vazia não provoca divisão por zero."""
    resultado = analyze_tasks([])

    assert resultado["tmp_medio_conclusao_min"] == 0.0
    assert resultado["qntdd_tarefas"] == 0


def test_validacao_rejeita_data_sem_utc() -> None:
    """Confere a obrigatoriedade de datas com fuso UTC (RN-08)."""
    tarefa = _tarefas_cenario_1()[0]
    tarefa["data_criacao"] = datetime(2026, 11, 5, 8, 0)

    with TestCase().assertRaises(TaskValidationError):
        analyze_tasks([tarefa])
