
import pandas as pd
import functions


# ================================================================
# ARQUIVO ORIGEM
# ================================================================

# Leitura e preservação dos dados originais
df = pd.read_csv('pedidos_origem.csv')
df_original = df.copy()

# Padronização
df['status'] = df['status'].str.strip().str.upper()
df['atualizado_em'] = pd.to_datetime(
    df['atualizado_em'],
    errors='coerce'
)

# Diagnóstico de duplicações
print("=" * 100)
print("ORIGEM")
print(f"{df.duplicated().sum()} Linhas duplicadas")
print(f"{df.duplicated(subset=['id_pedido']).sum()} IDs duplicados")
print(f"{df.duplicated(subset=['id_pedido', 'atualizado_em']).sum()} IDs com horários duplicados")
print(f"{df['atualizado_em'].isna().sum()} Datas inválidas ou ausentes")
print("=" * 100)

# Organização cronológica por pedido
df = df.sort_values(
    by=["id_pedido", "atualizado_em"],
    ascending=[True, True]
)

# Reconstrução do último evento de cada pedido
df = df.drop_duplicates(
    subset=["id_pedido"],
    keep="last"
)

# Remoção dos pedidos cujo último evento foi uma exclusão
df = df[df['operacao'].str.strip().str.upper() != 'D']

# Verificação financeira por status na origem
soma_origem = (
    df.groupby('status')['valor_total']
    .sum()
)


# ================================================================
# ARQUIVO DESTINO
# ================================================================

# Leitura e preservação dos dados originais
df_d = pd.read_csv('pedidos_destino.csv')
df_d_original = df_d.copy()

# Padronização
df_d['status'] = df_d['status'].str.strip().str.upper()
df_d['atualizado_em'] = pd.to_datetime(
    df_d['atualizado_em'],
    errors='coerce'
)

# Diagnóstico de duplicações
print("=" * 100)
print("DESTINO")
print(f"{df_d.duplicated().sum()} Linhas duplicadas")
print(f"{df_d.duplicated(subset=['id_pedido']).sum()} IDs duplicados")
print(f"{df_d.duplicated(subset=['id_pedido', 'atualizado_em']).sum()} IDs com horários duplicados")
print(f"{df_d['atualizado_em'].isna().sum()} Datas inválidas ou ausentes")
print("=" * 100)

# Organização
df_d = df_d.sort_values(
    by=["id_pedido", "atualizado_em"],
    ascending=[True, True]
)

# Seleção do último registro por pedido
df_d = df_d.drop_duplicates(
    subset=["id_pedido"],
    keep="last"
)

# Verificação financeira por status no destino
soma_destino = (
    df_d.groupby('status')['valor_total']
    .sum()
)


# ================================================================
# CONFERÊNCIA FINANCEIRA
# ================================================================

conferencia = pd.concat(
    [
        soma_origem.rename('total_origem'),
        soma_destino.rename('total_destino')
    ],
    axis=1
).fillna(0)

conferencia['diferenca'] = (
    conferencia['total_origem'] -
    conferencia['total_destino']
)

conferencia.to_csv(
    'conferencia_valores_status.csv',
    encoding='utf-8-sig'
)


# ================================================================
# COMPARAÇÃO ENTRE ORIGEM E DESTINO
# ================================================================

comparacao, diferencas = functions.gerar_relatorio_divergencias(
    df,
    df_d
)

print(f"Total de divergências: {len(diferencas)}")

print(
    diferencas['tipo_divergencia'].value_counts()
)

print("\nConferência financeira:")
print(conferencia)

print(
    "\nDiferença financeira total:",
    conferencia['diferenca'].sum()
)


# ================================================================
# EXPORTAÇÃO DOS RESULTADOS
# ================================================================

diferencas.to_csv(
    'relatorio_divergencias.csv',
    index=False,
    encoding='utf-8-sig'
)

comparacao.to_csv(
    'comparacao_completa.csv',
    index=False,
    encoding='utf-8-sig'
)

print("\nProcessamento finalizado.")
