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

# FUNÇÃO PARA OBTER DADOS DAS EMPRESAS
def get_companies():
    response = session.get(url_base + "Empresa", headers=headers)
    if response.status_code == 200:
        return response.json()  # Retorna a resposta JSON
    return []

# FUNÇÃO PARA OBTER DADOS DA GARAGEM
def get_garagem(codigo_empresa):
    url = f"{url_base}Posicao/Garagem?codigoEmpresa={codigo_empresa}"
    try:
        response = session.get(url, headers=headers)
        response.raise_for_status()
        return response.json().get('l', [])
    except requests.exceptions.RequestException as e:
        print(f"Erro ao buscar Garagem para a empresa {codigo_empresa}: {e}")
        return []

# FUNÇÃO PARA SALVAR DADOS EM JSON
def save_to_json(data, directory, filename):
    if not os.path.exists(directory):
        os.makedirs(directory)

    full_path = os.path.join(directory, filename)

    with open(full_path, mode='w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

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

# Processar e coletar dados da garagem
garagem_data = []

for company in formatted_companies:
    codigo_empresa = company['c']
    dados_garagem = get_garagem(codigo_empresa)
    
    for dado in dados_garagem:
        for veiculo in dado.get('vs', []):  # Loop pelos veículos na garagem
            garagem_data.append({
                "c": dado.get('c', ''),  # Código do veículo
                "cl": dado.get('cl', ''),
                "sl": dado.get('sl', ''),
                "lt0": dado.get('lt0', ''),
                "lt1": dado.get('lt1', ''),
                "qv": dado.get('qv', 0),
                "p": veiculo.get('p', 0),
                "a": veiculo.get('a', False),
                "ta": veiculo.get('ta', ''),
                "py": veiculo.get('py', 0),
                "px": veiculo.get('px', 0)
            })

# Defina o caminho desejado para salvar o arquivo
caminho_desejado = "/opt/nifi/input/posicao_garagem"  # Ajuste o caminho se necessário

# Salvar os dados da garagem no arquivo JSON
filename_garagem = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_posicao_garagem.json"
save_to_json(garagem_data, caminho_desejado, filename_garagem)

print(f"Dados da garagem salvos com sucesso em {caminho_desejado}.")
