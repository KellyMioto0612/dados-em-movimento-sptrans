import requests
import json
import os
from datetime import datetime
import stat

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

# FUNÇÃO PARA OBTER DADOS DAS EMPRESAS
def get_companies():
    response = session.get(url_base + "Empresa", headers=headers)
    if response.status_code == 200:
        return response.json()  # Retorna a resposta JSON
    return []

# FUNÇÃO PARA SALVAR DADOS EM JSON
def save_to_json(data, directory, filename):
    if not os.path.exists(directory):
        os.makedirs(directory)

    full_path = os.path.join(directory, filename)

    with open(full_path, mode='w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    # Define permissões para -rwxrwxrwx (777)
    if os.name == 'posix':  # Verifica se o sistema operacional é Linux (ou Unix-like)
        os.chmod(full_path, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
        print(f"Permissões 777 aplicadas em {full_path}.")
    else:
        print("Permissões não aplicadas, pois o sistema não é Linux.")

# OBTER E SALVAR OS DADOS
companies = get_companies()

# Verificando se a resposta contém as empresas
if isinstance(companies, dict) and 'e' in companies:
    formatted_companies = []
    for item in companies['e']:
        for company in item['e']:
            formatted_companies.append({
                'a': company.get('a'),
                'c': company.get('c'),
                'n': company.get('n')
            })
else:
    print("Formato inesperado recebido:", companies)
    exit()

# Defina o caminho desejado para salvar o arquivo
caminho_desejado = "/opt/nifi/input/empresa"  # Caminho para salvar o arquivo

# Salvar os dados das empresas no arquivo JSON
filename_empresas = f"{datetime.now().strftime('%Y%m%d')}_empresas.json"
save_to_json(formatted_companies, caminho_desejado, filename_empresas)

print(f"Dados das empresas salvos com sucesso em {caminho_desejado}.")
