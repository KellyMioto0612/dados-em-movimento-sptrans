"""Funções usadas por todos os scripts de transformação (raw -> trusted)."""
import json
import os
import re
from datetime import datetime
from io import BytesIO

import pandas as pd
from minio import Minio

BUCKET_ORIGEM = "raw"
BUCKET_DESTINO = "trusted"


def criar_cliente():
    return Minio(
        os.environ.get("MINIO_ENDPOINT", "minio:9000"),
        access_key=os.environ["MINIO_ACCESS_KEY"],
        secret_key=os.environ["MINIO_SECRET_KEY"],
        secure=False,
    )


def sanitize_string(s):
    """Remove caracteres especiais (inclusive acentos e ':') de textos."""
    if isinstance(s, str):
        return re.sub(r"[^a-zA-Z0-9 ;._-]", "", s)
    return s


def json_para_df(registros, colunas):
    """Renomeia os campos da API. `colunas` é {campo_da_api: nome_final}."""
    return pd.DataFrame(
        [{final: sanitize_string(item.get(campo)) for campo, final in colunas.items()} for item in registros],
        columns=list(colunas.values()),
    )


def gravar_parquet(cliente, df, pasta, nome_original):
    base = os.path.splitext(nome_original.split("/")[-1])[0]
    destino = f"{pasta}/{base}.parquet"
    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    tamanho = buffer.tell()
    buffer.seek(0)
    cliente.put_object(BUCKET_DESTINO, destino, buffer, tamanho)
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} gravado {BUCKET_DESTINO}/{destino} ({len(df)} linhas)")


def transformar(pasta, colunas):
    """Lê os JSON de raw/<pasta> e grava um Parquet para cada um em trusted/<pasta>."""
    cliente = criar_cliente()
    if not cliente.bucket_exists(BUCKET_DESTINO):
        cliente.make_bucket(BUCKET_DESTINO)
    for obj in cliente.list_objects(BUCKET_ORIGEM, prefix=f"{pasta}/", recursive=True):
        if not obj.object_name.endswith(".json"):
            continue
        registros = json.loads(cliente.get_object(BUCKET_ORIGEM, obj.object_name).read())
        if registros:
            gravar_parquet(cliente, json_para_df(registros, colunas), pasta, obj.object_name)
