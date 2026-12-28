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
        return None
    return response.json()

@dataclass
class Linha:
    cp: int  # Código da linha
    np: bool  # Linha circular
    ed: str  # Letreiro da linha
    py: int  # Sentido da linha
    px: int  # Terminal

def buscar_linhas(codigo_linha: str):
    path = f"Parada/Buscar?termosBusca={codigo_linha}"
    return _get(path)

def processar_linhas(linhas_data: List[dict]) -> List[Linha]:
    linhas = []
    for item in linhas_data:
        linha = Linha(
            cp=item.get('cp', 0),
            np=item.get('np', False),
            ed=item.get('ed', ''),
            py=item.get('py', 0),
            px=item.get('px', 0)
        )
        linhas.append(linha)
    return linhas

# Função para salvar os dados em um único arquivo JSON e retornar os dados salvos
def save_to_json(data: List[Linha], directory: str) -> List[Linha]:
    # Obter a data e hora atual no formato yyyymmddhhmmss
    current_date_time = datetime.now().strftime('%Y%m%d%H%M%S') + f"{datetime.now().microsecond // 1000:03d}"


    # Nome do arquivo
    filename = f"{current_date_time}_parada_buscar.json"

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
                continue

            linhas = processar_linhas(linhas_data)
            todas_as_linhas.extend(linhas)

    caminho_desejado = "/opt/nifi/input/parada_buscar"  # Caminho monitorado pelo NiFi
    dados_salvos = save_to_json(todas_as_linhas, caminho_desejado)  # Salvar em um único arquivo

    # Exibir a representação JSON para uso no MinIO
    return json.dumps(dados_salvos, ensure_ascii=False, indent=4)

status_final = buscar_varias_linhas()
print(status_final)
