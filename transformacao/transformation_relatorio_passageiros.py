from io import BytesIO

import pandas as pd

from comum import BUCKET_DESTINO, BUCKET_ORIGEM, criar_cliente, gravar_parquet

# O fluxo do NiFi grava a planilha com o prefixo raw/ dentro do bucket raw
PREFIXO = "raw/relatorio_passageiros/"
TEXTO = ["Grupo", "Lote", "Empresa", "Linha"]


def tratar(df):
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.dropna(subset=["data"]).copy()
    for coluna in df.columns.drop("data"):
        if coluna in TEXTO:
            df[coluna] = df[coluna].astype(str)
        else:
            df[coluna] = pd.to_numeric(df[coluna], errors="coerce").fillna(0).astype("int64")
    return df


if __name__ == "__main__":
    cliente = criar_cliente()
    if not cliente.bucket_exists(BUCKET_DESTINO):
        cliente.make_bucket(BUCKET_DESTINO)
    for obj in cliente.list_objects(BUCKET_ORIGEM, prefix=PREFIXO, recursive=True):
        if obj.object_name.endswith(".xlsx"):
            planilha = BytesIO(cliente.get_object(BUCKET_ORIGEM, obj.object_name).read())
            gravar_parquet(cliente, tratar(pd.read_excel(planilha)), "relatorio_passageiros", obj.object_name)
