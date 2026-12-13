
import pandas as pd


def gerar_relatorio_divergencias(df, df_d):

    # Comparação entre origem e destino
    comparacao = pd.merge(
        df,
        df_d,
        on="id_pedido",
        how="outer",
        suffixes=("_origem", "_destino"),
        indicator=True
    )

    campos = ["id_cliente", "status", "valor_total"]
    divergencias = []

    # Análise de cada pedido
    for _, linha in comparacao.iterrows():

        alteracoes = []

        for campo in campos:

            origem = linha.get(f"{campo}_origem")
            destino = linha.get(f"{campo}_destino")

            # Os dois valores estão ausentes
            if pd.isna(origem) and pd.isna(destino):
                continue

            # Um valor está ausente ou os valores são diferentes
            if pd.isna(origem) or pd.isna(destino) or origem != destino:
                alteracoes.append(campo)

        # Classificação da divergência
        if linha["_merge"] == "left_only":
            tipo = "AUSENTE_NO_DESTINO"

        elif linha["_merge"] == "right_only":
            tipo = "AUSENTE_NA_ORIGEM"

        elif alteracoes:
            tipo = "DIVERGENCIA_DE_DADOS"

        else:
            tipo = "SEM_DIVERGENCIA"

        # Armazenamento apenas dos registros divergentes
        if tipo != "SEM_DIVERGENCIA":

            divergencias.append({
                "id_pedido": linha["id_pedido"],
                "tipo_divergencia": tipo,
                "campos_alterados": ", ".join(alteracoes),
                "status_origem": linha.get("status_origem"),
                "status_destino": linha.get("status_destino"),
                "valor_origem": linha.get("valor_total_origem"),
                "valor_destino": linha.get("valor_total_destino"),
                "cliente_origem": linha.get("id_cliente_origem"),
                "cliente_destino": linha.get("id_cliente_destino")
            })

    # Transformação em DataFrame
    relatorio = pd.DataFrame(divergencias)

    # Exportação do relatório
    relatorio.to_csv(
        "relatorio_divergencias.csv",
        index=False,
        encoding="utf-8-sig"
    )

    return comparacao, relatorio
