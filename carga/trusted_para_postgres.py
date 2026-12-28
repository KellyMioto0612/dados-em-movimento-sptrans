"""Carrega os Parquet do bucket trusted em tabelas stg_<pasta> no PostgreSQL."""
import os
from io import BytesIO

import pandas as pd
from minio import Minio
from sqlalchemy import create_engine

BUCKET = "trusted"


def main():
    cliente = Minio(
        os.environ.get("MINIO_ENDPOINT", "localhost:9050"),
        access_key=os.environ["MINIO_ACCESS_KEY"],
        secret_key=os.environ["MINIO_SECRET_KEY"],
        secure=False,
    )
    engine = create_engine(os.environ["POSTGRES_URL"])

    carregadas = set()
    for obj in cliente.list_objects(BUCKET, recursive=True):
        if not obj.object_name.endswith(".parquet"):
            continue
        tabela = f"stg_{obj.object_name.split('/')[-2]}"
        df = pd.read_parquet(BytesIO(cliente.get_object(BUCKET, obj.object_name).read()))
        # O primeiro arquivo de cada pasta recria a tabela; os demais são acrescentados
        modo = "append" if tabela in carregadas else "replace"
        df.to_sql(tabela, con=engine, if_exists=modo, index=False, chunksize=10_000)
        carregadas.add(tabela)
        print(f"{obj.object_name} -> {tabela} ({len(df)} linhas)")


if __name__ == "__main__":
    main()
