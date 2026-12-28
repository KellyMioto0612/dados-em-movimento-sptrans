"""Testa raw -> trusted com um MinIO em memória e dados simulados."""
import json
import runpy
import sys
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "transformacao"))

VEICULO = {"c": "8000-10", "cl": 1273, "sl": 1, "lt0": "TERM. LAPA", "lt1": "PÇA. RAMOS", "qv": 1,
           "p": 11433, "a": True, "ta": "2024-11-03T01:40:33Z", "py": -23.54, "px": -46.64}
PASSAGEIROS = {"data": ["2024-01-01", "2024-01-02", "Total"], "Grupo": ["Local"] * 3, "Lote": ["D1"] * 3,
               "Empresa": ["NORTE BUSS"] * 3, "Linha": ["8000-10 - TERM. LAPA"] * 3}
for coluna in ["Pagtes_Em_Dinheiro", "Comum_e_VT", "Pgts_Bu_Comum_M", "Pagtes_Estudante", "Pgts_Bu_Est_Mensal",
               "Pgts_Bu_VT_Mensal", "Pagantes", "Int_Onibus_Para_Onibus", "Com_Gratuidade", "Com_Gratuidade_Est"]:
    PASSAGEIROS[f"Passageiros_{coluna}"] = [10, 20, 30]
PASSAGEIROS["Tot_Passageiros_Transportados"] = [100, 200, 300]


class MinioFalso:
    def __init__(self, *args, **kwargs): pass
    objetos = {}

    def bucket_exists(self, bucket): return True

    def list_objects(self, bucket, prefix="", recursive=False):
        return [SimpleNamespace(object_name=n) for b, n in sorted(self.objetos) if b == bucket and n.startswith(prefix)]

    def get_object(self, bucket, nome): return BytesIO(self.objetos[bucket, nome])

    def put_object(self, bucket, nome, dados, tamanho): self.objetos[bucket, nome] = dados.read(tamanho)


@pytest.fixture
def minio(monkeypatch):
    MinioFalso.objetos = {("raw", f"{pasta}/1.json"): json.dumps(dados).encode() for pasta, dados in {
        "corredores": [{"cc": 8, "nc": "Campo Limpo"}],
        "empresa": [{"a": 1, "c": 34, "n": "NORTE BUSS"}],
        "linha_buscar": [{"cl": 1273, "lc": False, "lt": "8000", "tl": 10, "sl": 1, "tp": "PCA RAMOS", "ts": "LAPA"}] * 2,
        "parada_buscar": [{"cp": 340015329, "np": "AFONSO BRAZ B/C1", "ed": "R ARMINDA", "py": -23.59, "px": -46.67}],
        "posicao": [VEICULO], "posicao_garagem": [VEICULO]}.items()}
    MinioFalso.objetos["raw", "posicao/2.json"] = json.dumps([{**VEICULO, "ta": "2024-11-03T01:46:33Z"}]).encode()
    planilha = BytesIO()
    pd.DataFrame(PASSAGEIROS).to_excel(planilha, index=False)
    MinioFalso.objetos["raw", "raw/relatorio_passageiros/r.xlsx"] = planilha.getvalue()
    monkeypatch.setenv("MINIO_ACCESS_KEY", "teste")
    monkeypatch.setenv("MINIO_SECRET_KEY", "teste")
    monkeypatch.setattr("minio.Minio", MinioFalso)
    monkeypatch.setattr("comum.Minio", MinioFalso)
    for script in sorted((RAIZ / "transformacao").glob("transformation_*.py")):
        runpy.run_path(str(script), run_name="__main__")
    return MinioFalso


def ler(minio, nome):
    return pd.read_parquet(BytesIO(minio.objetos["trusted", nome]))


def test_gera_parquet_em_todas_as_pastas(minio):
    pastas = {n.split("/")[0] for b, n in minio.objetos if b == "trusted"}
    assert pastas == {"corredores", "empresa", "linha_buscar", "parada_buscar", "posicao", "posicao_garagem",
                      "relatorio_passageiros"}


def test_posicao_renomeia_e_limpa(minio):
    linha = ler(minio, "posicao/1.parquet").iloc[0]
    assert linha["codigo_linha"] == "8000-10"
    assert linha["dt_competencia"] == "2024-11-03T014033Z"


def test_relatorio_descarta_linha_de_total(minio):
    df = ler(minio, "relatorio_passageiros/r.parquet")
    assert df["Tot_Passageiros_Transportados"].sum() == 300
