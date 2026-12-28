import requests
import json
import os
from datetime import datetime
import stat  # Para permissões no Linux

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

# FUNÇÃO GENERICA PARA GET
def _get(path):
    response = session.get(url_base + path)
    if response.status_code != 200:
        return None
    return response.json()

# Pegar dados do corredor
corredores = _get("Corredor")
if corredores is None:
    print("Nenhum dado retornado.")
    exit()

# FUNÇÃO PARA SALVAR OS DADOS EM JSON
def save_to_json(data: list, directory: str):
    current_date_time = datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f"{current_date_time}_corredores.json"

    if not os.path.exists(directory):
        os.makedirs(directory)

    full_path = os.path.join(directory, filename)

    with open(full_path, mode='w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    # Aplicando permissões 777 no arquivo (Linux/Unix)
    if os.name == 'posix':  # Verifica se o sistema é Linux ou Unix
        os.chmod(full_path, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
        print(f"Permissões 777 aplicadas em {full_path}.")
    else:
        print("Permissões não aplicadas, pois o sistema não é Linux.")

    total_cl = len(data)
    print(f"Dados salvos com sucesso em {full_path}. Total de corredores salvos: {total_cl}")

# Processando os dados recebidos
if isinstance(corredores, list):
    # Salvar os dados diretamente
    save_to_json(corredores, "/opt/nifi/input/corredores")  # Substitua pelo caminho desejado
else:
    print("Formato de dados inesperado.")
