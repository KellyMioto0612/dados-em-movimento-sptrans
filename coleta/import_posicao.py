import requests
import json
import os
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

# Função para pegar a posição
def get_position():
    response = session.get(url_base + "Posicao")
    if response.status_code != 200:
        print(f"Erro ao fazer GET em Posicao: {response.status_code} - {response.text}")
        return None
    return response.json()

# Função para tratar campos vazios
def treat_empty_fields(data):
    for key, value in data.items():
        if value is None:
            data[key] = ""  # Substitui None por string vazia

# Função para salvar os dados em um arquivo JSON
def save_json(data: list, directory: str):
    current_date_time = datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f"{current_date_time}_posicao.json"

    if not os.path.exists(directory):
        os.makedirs(directory)

    full_path = os.path.join(directory, filename)

    # Salva o JSON no diretório especificado
    with open(full_path, mode='w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False)  # Salva o JSON sem formatação

    print(f"Dados salvos em {full_path}.")

    # Definindo permissões de arquivo para Linux (777)
    if os.name == 'posix':  # Verifica se o sistema operacional é Linux (ou Unix-like)
        os.chmod(full_path, 0o777)  # Aplica permissões 777 no arquivo gerado
        print(f"Permissões 777 aplicadas em {full_path}.")
    else:
        print("Permissões não aplicadas, pois o sistema não é Linux.")

# Diretório onde os dados serão salvos
caminho_desejado = r"/opt/nifi/input/posicao"

# Processar e salvar os dados
try:
    position_data = get_position()
    if position_data is None:
        print("Nenhum dado retornado.")
    else:
        # Extrair os dados dentro de "l"
        vehicles_data = position_data.get("l", [])
        result_data = []

        # Iterar sobre os dados de veículos
        for vehicle in vehicles_data:
            common_data = {
                "c": vehicle.get("c", ""),
                "cl": vehicle.get("cl", ""),
                "sl": vehicle.get("sl", ""),
                "lt0": vehicle.get("lt0", ""),
                "lt1": vehicle.get("lt1", ""),
                "qv": vehicle.get("qv", "")
            }
            for v in vehicle.get("vs", []):
                # Formata as coordenadas
                v['py'] = round(v.get('py', 0), 7)  # Formata a latitude com 7 casas decimais
                v['px'] = round(v.get('px', 0), 7)  # Formata a longitude com 7 casas decimais
                
                # Combina dados comuns com dados do veículo
                entry = {**common_data, **v}
                treat_empty_fields(entry)  # Trata campos vazios
                result_data.append(entry)

        # Salva os dados em formato JSON e aplica permissões
        save_json(result_data, caminho_desejado)

except Exception as e:
    print(f"Erro ao processar os dados: {e}")
