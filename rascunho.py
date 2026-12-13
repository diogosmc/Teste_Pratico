import pandas as pd
import functions


#----------------------------------------------------------------- ARQUIVO ORIGEM
#Leitura e Padronização
df = pd.read_csv('pedidos_origem.csv')
df_original = df.copy()
df['status'] = df['status'].str.strip().str.upper()

# LEITURA DE DADOS DUPLICADOS
print("====================================================================================================================\n **ORIGEM**")
print(f"{df.duplicated().sum()} Linhas duplicadas no arquivo de origem")
print(f"{df.duplicated(subset=['id_pedido']).sum()} IDs duplicados")
print(f"{df.duplicated(subset=['id_pedido', 'atualizado_em']).sum()} IDs com horários duplicados")
print("====================================================================================================================")

#Organização
df = df.sort_values(by=["id_pedido", "atualizado_em"], ascending=[True,True])

#Filtragem
df = df.drop_duplicates(subset=["id_pedido"], keep="last")

#Ocultação das Excluidas
df = df[df['operacao'] != 'D']

#Verificação de soma por status
soma_por_status = df.groupby(df['status'])['valor_total'].sum()
# print(soma_por_status)

# print(df)




#----------------------------------------------------------------- ARQUIVO DESTINO
#Leitura e Padronização
df_d = pd.read_csv('pedidos_destino.csv')
df_d_original = df_d.copy()
df_d['status'] = df_d['status'].str.strip().str.upper()

# LEITURA DE DADOS DUPLICADOS
print("====================================================================================================================\n **DESTINO**")
print(f"{df_d.duplicated().sum()} Linhas duplicadas no arquivo de destino")
print(f"{df_d.duplicated(subset=['id_pedido']).sum()} IDs duplicados")
print(f"{df_d.duplicated(subset=['id_pedido', 'atualizado_em']).sum()} IDs com horários duplicados")
print("====================================================================================================================")

#Organização
df_d = df_d.sort_values(by=["id_pedido", "atualizado_em"], ascending=[True,True])

# #Filtragem
df_d = df_d.drop_duplicates(subset=["id_pedido"], keep="last")

#Verificação de soma por status
soma_por_status = df_d.groupby(df_d['status'])['valor_total'].sum()
# print(soma_por_status)

# print(df_d)


#Diferença
comparacao = pd.merge(
    df, 
    df_d, 
    on='id_pedido', 
    how='outer', 
    suffixes=('_origem', '_destino'), 
    indicator=True
)

# 3. Filtra apenas o que NÃO é idêntico nas duas planilhas
diferencas = comparacao[
    (comparacao['_merge'] != 'both') |  # Existe só na origem OU só no destino
    (comparacao['status_origem'] != comparacao['status_destino']) |  # Mudou o status
    (comparacao['valor_total_origem'] != comparacao['valor_total_destino']) |  # Mudou o valor
    (comparacao['id_cliente_origem'] != comparacao['id_cliente_destino'])  # Mudou o cliente
]

# print(f"Total de divergências encontradas: {len(diferencas)}")
# print(diferencas[['id_pedido', '_merge', 'status_origem', 'status_destino', 'valor_total_origem', 'valor_total_destino']])

comparacao, diferencas = functions.gerar_relatorio_divergencias(df, df_d)
