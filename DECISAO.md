DECISÕES --- Reconciliação de pedidos
1. Abordagem adotada
A abordagem escolhida foi utilizar Python e Pandas para reconstruir a
situação mais recente dos pedidos na origem e, em seguida, comparar essa
situação com o destino.

O raciocínio foi separar o problema em duas partes:
1. Entender o histórico da origem para identificar qual deveria ser o
   estado atual de cada pedido.
2. Conferir se o destino representa esse mesmo estado, identificando
   ausências e diferenças.
A origem foi tratada como referência para a reconstrução porque contém o
histórico de operações dos pedidos. O destino foi tratado como a base a
ser auditada.
2. Padronização dos dados
Os valores da coluna status são tratados com remoção de espaços nas
extremidades e conversão para letras maiúsculas.

Motivo: valores como pago, PAGO e PAGO representam o mesmo
status do ponto de vista da comparação. Sem padronização, diferenças
apenas de formatação poderiam ser classificadas como divergências.

Também foi adotada a conversão de atualizado_em para data antes da
ordenação, com tratamento de valores inválidos. Datas convertidas para
NaT precisam ser investigadas; a conversão não corrige o dado
original.
3. Duplicações: interpretação e tratamento
Foram utilizadas três verificações:
- df.duplicated().sum(): conta linhas repetidas considerando todas
  as colunas.
- df.duplicated(subset=['id_pedido']).sum(): conta ocorrências
  repetidas de IDs depois da primeira ocorrência.
- df.duplicated(subset=['id_pedido', 'atualizado_em']).sum(): conta
  ocorrências repetidas da combinação de pedido e horário.
A interpretação dessas métricas é diferente.
Origem
O ID repetido na origem não foi considerado automaticamente um erro,
porque o arquivo é um log de eventos. Um mesmo pedido pode receber
várias operações ao longo do tempo. Por isso, a existência de vários
registros para um id_pedido é esperada nesse tipo de dado.

As 5 linhas exatamente duplicadas são candidatas a eventos entregues
mais de uma vez. A repetição exata deve ser distinguida de eventos
diferentes que compartilham o mesmo pedido e horário.

Foram encontrados 8 registros adicionais com combinação repetida de
id_pedido e atualizado_em. Esses casos precisam ser examinados para
saber se são duplicações idênticas ou eventos distintos.
Destino
Foram encontrados 4 registros adicionais com id_pedido repetido. Como
o destino é esperado como uma tabela de estado atual, essa repetição
merece investigação.

A implementação atual ordena o destino por pedido e horário e mantém o
último registro. Essa escolha foi mantida para seguir a lógica
desenvolvida durante o trabalho, mas não elimina a necessidade de
registrar e investigar os IDs repetidos. Se o destino deveria conter
exatamente uma linha por pedido, descartar as demais linhas sem entender
a causa pode esconder um problema de carga.
4. Reconstrução do estado atual na origem
A origem é ordenada por id_pedido e atualizado_em, em ordem
crescente. Em seguida, é mantido o último registro de cada pedido.

Motivo: o arquivo contém eventos históricos e a comparação precisa
considerar o estado mais recente, não todas as alterações anteriores.

Depois dessa seleção, os registros cujo último evento possui operação
D são retirados da visão atual.

Motivo: D representa uma operação de exclusão. Se a última
operação de um pedido for D, ele não deve permanecer na visão de
pedidos ativos reconstruída a partir do log.

A exclusão é aplicada depois da seleção do último evento. Assim, um
evento D antigo não elimina um pedido que tenha recebido uma operação
posterior.
5. Eventos com o mesmo horário
Um ponto de atenção identificado durante a análise foi a existência de
pedidos com mais de um evento no mesmo atualizado_em.

A ordenação por id_pedido e atualizado_em não garante, sozinha, qual
evento ocorreu por último quando dois eventos do mesmo pedido possuem
exatamente o mesmo horário.

Não foi identificada, no raciocínio e nos trechos de código
apresentados, uma coluna adicional que estabeleça uma sequência
confiável entre esses eventos.

Decisão/limitação: não afirmar que a ordenação resolve esses
empates. Os casos devem ser inspecionados e, se não houver outro
critério confiável no arquivo, registrados como ambíguos. A escolha de
um evento nesses casos precisa ser justificada, e não arbitrária.
6. Comparação entre origem e destino
A comparação utiliza pd.merge() pela coluna id_pedido, com
how='outer'.

Motivo: a junção externa preserva pedidos que aparecem apenas na
origem, apenas no destino ou em ambos. Isso permite detectar ausências
dos dois lados, enquanto uma junção interna descartaria os pedidos sem
correspondência.

Os sufixos _origem e _destino distinguem colunas com o mesmo nome
nos dois DataFrames.

O parâmetro indicator=True cria a coluna _merge, usada para
identificar:
- both: pedido encontrado nos dois lados.
- left_only: pedido encontrado somente na origem.
- right_only: pedido encontrado somente no destino.
Foram definidos como campos de comparação id_cliente, status e
valor_total. A escolha permite verificar se o pedido está associado ao
mesmo cliente, se possui o mesmo status e se apresenta o mesmo valor nos
dois sistemas.
7. Tratamento de valores ausentes
Na comparação campo a campo, dois valores ausentes não são registrados
como uma alteração. Se apenas um dos lados estiver ausente, o campo é
marcado como divergente.

Motivo: valores ausentes precisam ser tratados explicitamente, pois
comparações diretas envolvendo NaN podem produzir resultados
inesperados.

A classificação de ausência do pedido (left_only ou right_only) é
feita separadamente da comparação dos campos.
8. Classificação das divergências
A função gera três categorias de divergência:
- AUSENTE_NO_DESTINO: pedido presente na origem reconstruída e
  ausente no destino.
- AUSENTE_NA_ORIGEM: pedido presente no destino e ausente na origem
  reconstruída.
- DIVERGENCIA_DE_DADOS: pedido presente nos dois lados, mas com
  diferença em um ou mais campos comparados.
Pedidos sem divergência são mantidos na comparação completa, mas não são
incluídos no relatório específico de divergências.

O relatório também registra os campos alterados e os valores
correspondentes de origem e destino para facilitar a investigação.
9. Conferência financeira
Os valores são agregados por status separadamente na origem e no
destino. Em seguida, os totais são colocados lado a lado e a diferença é
calculada como:

diferença = total da origem - total do destino

Essa convenção significa:
- Resultado positivo: a origem apresenta valor maior.
- Resultado negativo: o destino apresenta valor maior.
A diferença total observada foi de R$ 6.006,81 a menos no destino.

Interpretação: esse resultado indica diferença entre os valores
registrados nas bases, mas não comprova, sozinho, prejuízo financeiro. A
confirmação exigiria identificar os pedidos responsáveis pela diferença,
verificar possíveis mudanças de status, pedidos ausentes, valores
divergentes e a definição de negócio da métrica financeira.
10. Limitações e pontos que exigem validação
1. Empates de horário: a ordenação por data não resolve eventos
   diferentes com o mesmo pedido e horário. É necessário verificar se
   existe outro campo que permita ordenar esses eventos.
2. Duplicações no destino: a seleção do último registro é a regra
   usada na implementação atual, mas pode esconder registros indevidos
   se o destino deveria ter uma linha por pedido. Os quatro IDs
   repetidos precisam ser investigados.
3. Duplicações exatas na origem: foram identificadas cinco linhas
   exatamente repetidas. A análise deve confirmar se são reentregas do
   mesmo evento antes de decidir removê-las.
4. Valores monetários: é necessário garantir que valor_total seja
   numérico e que a comparação utilize precisão monetária consistente,
   evitando diferenças residuais de ponto flutuante.
5. Chaves e tipos: id_pedido e id_cliente devem possuir tipos
   consistentes entre origem e destino.
6. Operações e status: a operação D não deve ser confundida com o
   status de negócio CANCELADO. Um pedido cancelado pode continuar
   existindo no sistema; uma operação de exclusão é uma informação
   diferente.
7. Causa da divergência: o relatório identifica o que está
   diferente, mas não determina automaticamente por que aconteceu nem
   qual correção deve ser aplicada.
11. Síntese das decisões
O raciocínio adotado foi preservar os dados originais, diagnosticar
duplicações antes da reconstrução, organizar os eventos por pedido e
data, considerar a última operação para formar a visão atual, tratar
exclusões de acordo com a operação D e comparar o resultado com o
destino por uma junção externa.

A intenção não foi alterar o destino automaticamente para fazê-lo
coincidir com a origem. O objetivo foi produzir evidências das
diferenças, quantificar os valores por status e deixar explícitos os
casos que ainda dependem de investigação.