import requests
import json
import os
from dataclasses import dataclass
from typing import List
from datetime import datetime

session = requests.Session()
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json"
}

# AUTENTICAÇÃO
token = os.environ['SPTRANS_TOKEN']  # defina a variável de ambiente SPTRANS_TOKEN
url_base = "http://api.olhovivo.sptrans.com.br/v2.1/"

# Realiza a autenticação
r = session.post(url_base + "Login/Autenticar?token=" + token, headers=headers)
if r.status_code != 200:
    print(f"Erro ao autenticar: {r.status_code} - {r.text}")
    exit()

# GET GENÉRICO
def _get(path):
    response = session.get(url_base + path)
    if response.status_code != 200:
        print(f"Erro ao acessar {path}: {response.status_code} - {response.text}")
        return None
    return response.json()

@dataclass
class Linha:
    cl: int  # Código da linha
    lc: bool  # Linha circular
    lt: str  # Letreiro da linha
    sl: int  # Sentido da linha
    tl: int  # Terminal
    tp: str  # Tipo do ponto
    ts: str  # Descrição do tipo

def buscar_linhas(codigo_linha: str):
    path = f"Linha/Buscar?termosBusca={codigo_linha}"
    return _get(path)

def processar_linhas(linhas_data: List[dict]) -> List[Linha]:
    linhas = []
    for item in linhas_data:
        linha = Linha(
            cl=item.get('cl', 0),
            lc=item.get('lc', False),
            lt=item.get('lt', ''),
            sl=item.get('sl', 0),
            tl=item.get('tl', 0),
            tp=item.get('tp', ''),
            ts=item.get('ts', '')
        )
        linhas.append(linha)
    return linhas

# Função para salvar os dados em um único arquivo JSON e retornar os dados salvos
def save_to_json(data: List[Linha], directory: str) -> List[Linha]:
    # Obter a data e hora atual no formato yyyymmddhhmmss
    current_date_time = datetime.now().strftime('%Y%m%d%H%M%S') + f"{datetime.now().microsecond // 1000:03d}"

    # Nome do arquivo
    filename = f"{current_date_time}_linha_buscar.json"

    # Se o diretório não existir, cria-o
    if not os.path.exists(directory):
        os.makedirs(directory)

    # Caminho completo do arquivo
    full_path = os.path.join(directory, filename)

    # Convertendo os dados das linhas para dicionários antes de salvar
    data_as_dicts = [linha.__dict__ for linha in data]

    # Salvando os dados no arquivo JSON
    with open(full_path, mode='w', encoding='utf-8') as file:
        json.dump(data_as_dicts, file, ensure_ascii=False, indent=4)

    # Retornar os dados salvos para impressão
    return data_as_dicts

# Loop para buscar linhas
def buscar_varias_linhas():
    todas_as_linhas = []
    for codigo_linha in range(0, 10):  # Códigos de linha de 0 a 9
            linhas_data = buscar_linhas(str(codigo_linha))

            if linhas_data is None:
                print(f"Sem dados para a linha {codigo_linha}.")
                continue

            linhas = processar_linhas(linhas_data)
            todas_as_linhas.extend(linhas)

    caminho_desejado = "/opt/nifi/input/linha_buscar"  # Caminho monitorado pelo NiFi
    dados_salvos = save_to_json(todas_as_linhas, caminho_desejado)  # Salvar em um único arquivo

    # Exibir a representação JSON para uso no MinIO
    return json.dumps(dados_salvos, ensure_ascii=False, indent=4)

status_final = buscar_varias_linhas()
print(status_final)
