# 1. Objetivo

Este documento define as regras de governança de contexto que os assistentes de Inteligência Artificial devem seguir durante o desenvolvimento do TaskAnalyzer. O objetivo é garantir que o código gerado seja consistente, legível, testável e fiel ao contrato de negócio.

Antes de gerar ou alterar código, o assistente deve considerar este arquivo e a especificação specs/task_analyzer_spec.md, incluindo as regras de negócio e os cenários de aceite.

----------------------------------------------------------------
----------------------------------------------------------------

# 2. Diretrizes arquiteturais obrigatórias

## 1 - Versão do Python: 
Utilizar Python 3.11 ou superior.

## 2 - Anotações de tipo:
Utilizar type hints em todas as funções e métodos, incluindo parâmetros e retornos.

## 3 - Responsabilidade única e estilo:
Seguir o princípio Single Responsibility Principle (SRP), escrever código limpo e respeitar a PEP 8.

## 4 - Documentação:
Utilizar docstrings no padrão Google Style para documentar módulos, classes, funções e seus parâmetros, quando aplicáveis.

## 5 - Organização das funções:
Criar funções pequenas, coesas e com um único propósito.

## 6 - Tratamento de erros:
Usar exceções específicas e mensagens de erro claras, conforme os comportamentos definidos no contrato de negócio.

## 7 - Logs:
Utilizar logs estruturados por meio do módulo padrão logging do Python.

## 8 - Legibilidade:
produzir código legível e de fácil manutenção, com nomes descritivos para variáveis e funções.

----------------------------------------------------------------
----------------------------------------------------------------

# 3. Proibições explícitas

## 1. Não utilizar bibliotecas externas não autorizadas.

## 2. Não alterar, remover ou adaptar os cenários de teste fornecidos.

## 3. Não modificar a estrutura de pastas definida na especificação.

## 4. Não persistir dados em arquivos ou bancos de dados.

## 5. Não alterar a assinatura (nome e parâmetros) das funções públicas sem autorização.

## 6. Não gerar código para novas funcionalidades sem os testes correspondentes.

## 7. Não inserir código duplicado ou desnecessário.

## 8. Não assumir comportamentos não especificados no contrato de negócio.

----------------------------------------------------------------
----------------------------------------------------------------

# 4. Regras de uso do contexto pela IA

- Consultar o arquivo specs/task_analyzer_spec.md para identificar entradas, saídas, regras de negócio e resultados esperados.

- Respeitar os cenários de aceite como referência para validar a implementação, sem modificá-los para fazer o código passar nos testes.

- Manter a implementação dentro da arquitetura planejada: src/ para o código e tests/  para os testes.

- Caso encontre requisitos ausentes, ambíguos ou contraditórios, indicar a dúvida e solicitar uma definição humana, em vez de inventar uma regra.

- Apresentar o código de modo que ele possa ser revisado e comparado com a especificação.

----------------------------------------------------------------
----------------------------------------------------------------

## 5. Revisão e homologação humana

Todo código gerado com auxílio de IA deve passar por revisão crítica antes de ser aceito e versionado. A homologação deve seguir estas etapas:

## 1. Executar integralmente os testes automatizados para validar o funcionamento.

## 2. Verificar se a implementação respeita o contrato de negócio e este CONTEXT_RULES.md.

## 3. Analisar legibilidade, qualidade do código, tratamento de erros e aderência aos padrões definidos.

## 4. Realizar testes manuais complementares, especialmente em casos de borda.

## 5. Somente após a aprovação humana, registrar a implementação no repositório Git.

### Responsabilidade final:
a IA auxilia na implementação, mas a decisão de aprovar o código e a responsabilidade técnica permanecem com a pessoa desenvolvedora.