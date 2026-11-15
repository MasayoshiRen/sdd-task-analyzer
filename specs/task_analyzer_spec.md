# TaskAnalyzer:

É um sistema dedicado à análise de tarefas e de indicadores de produtividade.

Tem como objetivo processar as informações sobre as atividades realizadas diante de parâmetros como data de início, data de conclusão, prazo, prioridade e situação.

Com essas informações, o sistema vai calcular uma métrica auxiliadora na identificação de atrasos, com a avaliação do tempo utilizado para se concluir a tarefa e o acompanhamento da produtividade.

----------------------------------------------------------------
----------------------------------------------------------------

# Principais funcionalidades:

## Análise de tarefas: 

Processar dados de tarefas cadastradas e identificar quais podem ser consideradas no cálculo.

## Cálculo de tempo médio de conclusão: 

Determinar a média de tempo de conclusão em tarefas, em minutos.

## Identificação de atraso:

Verificar tarefas que foram concluídas após o prazo.
 
## Análise por prioridade: 

Organizar indicadores de acordo com as prioridades das tarefas, sendo elas baixa, média ou alta.

## Geração de indicadores:

Disponibilizar resultados quantitativos para colaborar na avaliação de produtividade e dela tomar melhores decisões.

----------------------------------------------------------------
----------------------------------------------------------------

# Contrato Executável de Interface

## Inputs (Entradas):

|    Campo      |   Tipo   | Obrigatório |          Descrição             |
|     ---       |   ---    |    ---      |              ---               |
| id_tarefa     | int      |    Sim      | Identificador único            |
| data_criacao  | datetime |    Sim      | Data de criação                |
| data_inicio   | datetime |    Não      | Início da execução             |
| data_conclusao| datetime |    Não      | Conclusão efetiva              |
| prazo         | datetime |    Sim      | Limite para completar atividade|
| prioridade    | str enum |    Sim      | baixa, media, alta             |
| status        | str enum |    Sim      | concluida, pendente, cancelada |

## Outputs (Saídas):

|         Campo           |    Tipo     |             Descrição                   |
|          ---            |     ---     |                ---                      |
| tmp_medio_conclusao_min | float       | Tempo médio de conclusão                |
| tax_percent_atraso      | float       | Percentual de tarefas atrasadas         |
| qntdd_tarefas           | int         | Quantidade de tarefas atrasadas         |
| index_prioridade        | dict        | Métrica de produtividade por prioridade |

----------------------------------------------------------------
----------------------------------------------------------------

# Regras de Negócios e Restrições:

## RN-01 - Seleção de tarefas -
Somente as tarefas que tiverem o status “concluída” podem ser consideradas nos cálculos de tempo de conclusão e taxas de atraso.

## RN-02 - Cálculo do tempo de conclusão -
O tempo de execução será calculado pela diferença da data de conclusão contra a data do início, em minutos.
	
## RN-03 - Cálculo do tempo médio -
O tempo médio será calculado pela divisão da soma dos tempos de conclusão contra o número de tarefas válidas à consideração do cálculo.

## RN-04 - Identificação de atrasos -
Uma tarefa será classificada como atrasada caso sua data de conclusão for depois da data de prazo estabelecido.

## RN-05 - Taxa de atraso -
O percentual de atraso é dado pela divisão da quantidade de tarefas concluídas fora do prazo sobre as tarefas concluídas válidas e então multiplicar o resultado por 100.
	
## RN-06 - Validação de datas -
Tarefas com informações de datas inconsistentes não serão consideradas nos cálculos afetados, seja por exemplo uma data de conclusão que antecede a data de início da atividade. Datas inválidas devem provocar uma exceção de validação

## RN-07 - Ausência de tarefas concluídas -
O sistema tratará adequadamente as situações em que não houver tarefas concluídas válidas, para evitar divisão por 0.

## RN-08 - Padronização temporal -
Todas as datas e horários deverão seguir o padrão UTC.

## RN-09 - Arredondamento -
Os resultados quanto aos tempos médios e percentuais deverão ser apresentados com duas casas decimais.

## RN-10 - Indicadores por prioridade -
As métricas têm que permitir a comparação das tarefas divididas nas três classificações de prioridade (baixa, média e alta).

----------------------------------------------------------------
----------------------------------------------------------------

# Cenários de Aceite e Test Harness

## Objetivo dos Cenários de Aceite

Os cenários de aceite têm como objetivo verificar se o TaskAnalyzer funciona conforme as regras de negócio e os requisitos definidos no Contrato Executável de Interface.

Os testes serão organizados utilizando a estrutura **Dado – Quando – Então**, permitindo definir as condições iniciais, a execução do sistema e os resultados esperados.

Esses cenários servirão como referência para o desenvolvimento dos testes automatizados utilizando Python e Pytest.

## Cenário 1 — Processamento Correto de Tarefas (Sucesso):

**Objetivo** 
Verificar se o TaskAnalyzer calcula corretamente o tempo médio de conclusão, a quantidade de tarefas atrasadas e a taxa percentual de atraso.

**Regras relacionadas** 
RN-01, RN-02, RN-03, RN-04, RN-05, RN-08 e RN-09.

**Dado** 
que o sistema recebe três tarefas válidas, todas com status `concluida`, com os dados abaixo.

Todas as datas correspondem a 05/11/2026, no padrão UTC.

|       Campo       | Atividade 1 | Atividade 2 | Atividade 3 |
|        ---        |     ---     |     ---     |     ---     |
| id_tarefa         |      1      |      2      |      3      |
| data_criacao      |    08:00    |    08:00    |    11:00    |
| data_inicio       |    09:00    |    10:00    |    12:00    |
| data_fim          |    10:00    |    11:30    |    12:30    |
| conclusao (prazo) |    10:30    |    11:00    |    13:00    |
| prioridade        |    media    |    baixa    |    alta     |
| status            |  concluida  |  concluida  |  concluida  |

**Quando** 
o TaskAnalyzer processar as informações e calcular os indicadores de produtividade.

**Então** 
o sistema deverá apresentar os seguintes resultados:

|         Indicador         |           Resultado esperado           |
|            ---            |                 ---                    |
| `tmp_medio_conclusao_min` |                 60.00                  |
| `tax_percent_atraso`      |                 33.33                  |
| `qntdd_tarefas`           |                 1                      |
| `index_prioridade`        | Indicadores organizados por prioridade |

**Cálculos esperados**

Tempo médio de conclusão:

(60 + 90 + 30) / 3 = 60 minutos.

Taxa de atraso:

(1 / 3) × 100 = 33,33%.

Quantidade de tarefas atrasadas: 1.

**Critério de aceite** 
O teste será aprovado quando o sistema retornar os valores esperados, respeitando o arredondamento de duas casas decimais e a organização por prioridade.

## Cenário 2 — Processamento de Datas Inválidas (Exceção/Erro):

**Objetivo** 
Verificar se o sistema identifica datas inconsistentes e impede que informações inválidas sejam utilizadas nos cálculos.

**Regra relacionada** 
RN-06.

**Dado** 
que o sistema recebe uma tarefa com as seguintes informações:

|     Campo     |        Valor         |
|     ---       |         ---          |
| `id_tarefa`   |          4           |
| `data_criacao`| 05/11/2026 09:00 UTC |
| `data_inicio` | 05/11/2026 10:00 UTC |
| `data_fim`    | 05/11/2026 08:59 UTC |
| `conclusao`   | 05/11/2026 12:00 UTC |
| `prioridade`  |         alta         |
| `status`      |         concluida    |

Nesse exemplo, a data de conclusão efetiva da tarefa é anterior às datas de criação e início, caracterizando uma inconsistência.

**Quando** 
o TaskAnalyzer tentar processar essa tarefa.

**Então** 
o sistema deverá identificar a inconsistência e lançar uma exceção personalizada denominada `TaskValidationError`, indicando que as datas informadas são inválidas.

**Critério de aceite** 
O teste será aprovado quando a exceção esperada for identificada, impedindo que a tarefa inválida produza indicadores incorretos.

## Cenário 3 — Ausência de Tarefas Concluídas (Caso de Borda):

**Objetivo**
Verificar se o sistema consegue lidar com a ausência de tarefas concluídas sem provocar uma divisão por zero.

**Regras relacionadas** 
RN-01, RN-03 e RN-07.

**Dado** 
que o TaskAnalyzer recebe duas tarefas válidas com os seguintes status:

|   Tarefa    | Prioridade |  Status   |
|     ---     |    ---     |    ---    |
| Atividade 1 |    media   | pendente  |
| Atividade 2 |    baixa   | cancelada |

Nenhuma dessas tarefas possui uma data de conclusão efetiva.

**Quando** 
o sistema calcular os indicadores de produtividade.

**Então** 
deverá identificar que não existem tarefas concluídas para realizar os cálculos de tempo médio.

O comportamento esperado será:

- `tmp_medio_conclusao_min`: 0.0
- `qntdd_tarefas`: 0
- Nenhuma divisão por zero poderá ocorrer.
- Nenhuma exceção não tratada deverá interromper o processamento.

**Critério de aceite** 
O teste será aprovado quando o sistema retornar `0.0` para o tempo médio de conclusão, sem provocar erros de divisão por zero.

O comportamento de `tax_percent_atraso` e dos indicadores por prioridade quando não houver tarefas concluídas deverá ser definido no contrato antes da implementação.

## Cenário 4 — Cálculo de Indicadores por Prioridade (Sucesso):

**Objetivo** 
Verificar se o TaskAnalyzer organiza corretamente os indicadores de produtividade conforme a prioridade das tarefas.

**Regra relacionada** 
RN-10.

**Dado** 
que o sistema recebe as mesmas três tarefas válidas utilizadas no Cenário 1:

|   Tarefa    | Prioridade | Tempo de conclusão |    Situação     |
|    ---      |    ---     |        ---         |       ---       |
| Atividade 1 |   media    |        60 min      | Dentro do prazo |
| Atividade 2 |   baixa    |        90 min      | Atrasada        |
| Atividade 3 |   alta     |        30 min      | Dentro do prazo |

**Quando** 
o TaskAnalyzer calcular os indicadores separados por prioridade.

**Então** 
deverá organizar os resultados da seguinte maneira:

| Prioridade | Quantidade concluída | Tempo médio | Taxa de atraso |
|    ---     |         ---          |     ---     |      ---       |
|    alta    |          1           |  30.00 min  |       0.00%    |
|    media   |          1           |  60.00 min  |       0.00%    |
|    baixa   |          1           |  90.00 min  |     100.00%    |

Esses indicadores deverão compor a saída `index_prioridade`, permitindo comparar os resultados das três categorias.

**Critério de aceite** 
O teste será aprovado quando as informações de cada prioridade corresponderem aos resultados esperados e não houver mistura de dados entre as categorias.

----------------------------------------------------------------
----------------------------------------------------------------

# Planejamento do Test Harness

## Objetivo

O Test Harness será o conjunto de testes automatizados responsável por verificar se o código do TaskAnalyzer atende aos requisitos e às regras de negócio estabelecidos nesta especificação.

Os testes serão implementados em Python, utilizando o framework Pytest, e deverão verificar tanto o funcionamento correto do sistema quanto seu comportamento diante de situações inválidas ou excepcionais.

## Testes Planejados

| Teste|  Cenário  |         Verificação              |                  Resultado esperado                              |
| ---  |    ---    |             ---                  |                         ---                                      |
| T-01 | Cenário 1 | Processamento de tarefas válidas | Média de 60.00 min, taxa de atraso de 33.33% e 1 tarefa atrasada |
| T-02 | Cenário 2 | Validação de datas inconsistentes| Exceção `TaskValidationError`                                    |
| T-03 | Cenário 3 | Ausência de tarefas concluídas   | Média de 0.0 e ausência de divisão por zero                      |
| T-04 | Cenário 4 | Indicadores por prioridade       | Resultados corretos para alta, media e baixa                     |

----------------------------------------------------------------
----------------------------------------------------------------

# Estratégia de Validação

A validação do sistema será realizada seguindo as etapas:

1. Preparar os dados de entrada correspondentes aos cenários de aceite.
2. Implementar os testes automatizados utilizando Pytest.
3. Executar a função `analyze_tasks` com os dados definidos.
4. Comparar os resultados obtidos com os resultados esperados.
5. Verificar o tratamento de exceções e entradas inválidas.
6. Corrigir possíveis divergências identificadas nos testes.
7. Executar novamente a suíte de testes e verificar sua aprovação.
8. Realizar revisão humana do código antes da homologação.

----------------------------------------------------------------
----------------------------------------------------------------

# Critérios Gerais de Aceitação

O TaskAnalyzer será considerado aprovado nos testes previstos quando:

- Calcular corretamente o tempo médio de conclusão.
- Identificar tarefas concluídas fora do prazo.
- Calcular corretamente a taxa percentual de atraso.
- Organizar indicadores de produtividade por prioridade.
- Identificar e tratar datas inválidas por meio de uma exceção específica.
- Evitar divisões por zero quando não houver tarefas concluídas.
- Respeitar as regras de negócio e as restrições definidas no contrato.
- Apresentar 100% de aprovação nos testes automatizados.

A aprovação dos testes será acompanhada de revisão humana para verificar se o código está de acordo com as especificações técnicas e as regras de governança estabelecidas no projeto.