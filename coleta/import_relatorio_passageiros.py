import requests
import pandas as pd
import os
import csv
import tempfile

# Lista de links (pode adicionar mais links aqui)
links = [
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 01-Janeiro-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 02-Fevereiro-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 03-Março-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 04-Abril-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 05-Maio-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 06-Junho-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 07-Julho-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 08-Agosto-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 09-Setembro-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 10-Outubro-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 11-Novembro-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 12-Dezembro-2023.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 01-Janeiro-2024.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 02-Fevereiro-2024.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 03-Março-2024.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 04-Abril-2024.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 05-Maio-2024.xls",
    "https://www.prefeitura.sp.gov.br/cidade/secretarias/upload/Consolidado 06-Junho-2024.xls"
]

# Cabeçalho fornecido com underscores
custom_header = [
    "data",
    "Grupo",
    "Lote",
    "Empresa",
    "Linha",
    "Passageiros_Pagtes_Em_Dinheiro",
    "Passageiros_Comum_e_VT",
    "Passageiros_Pgts_Bu_Comum_M",
    "Passageiros_Pagtes_Estudante",
    "Passageiros_Pgts_Bu_Est_Mensal",
    "Passageiros_Pgts_Bu_VT_Mensal",
    "Passageiros_Pagantes",
    "Passageiros_Int_Onibus_Para_Onibus",
    "Passageiros_Com_Gratuidade",
    "Passageiros_Com_Gratuidade_Est",
    "Tot_Passageiros_Transportados"
]

# Lista para armazenar DataFrames
dataframes = []

# Baixando os dados
for link in links:
    print(f"Baixando {link}...")
    temp_file_path = None
    try:
        response = requests.get(link)
        response.raise_for_status()  # Levanta um erro para status não 200

        # Usando um arquivo temporário para salvar o conteúdo
        with tempfile.NamedTemporaryFile(suffix='.xls', delete=False) as temp_file:
            temp_file.write(response.content)
            temp_file_path = temp_file.name

        # Lê o arquivo .xls ignorando as três primeiras linhas
        df = pd.read_excel(temp_file_path, header=None, skiprows=3)
        df.columns = custom_header  # Define os novos cabeçalhos
        dataframes.append(df)
        print(f"Dados de {link} carregados.")

    except requests.exceptions.RequestException as e:
        print(f"Falha ao baixar o arquivo {link}: {e}")
    except Exception as e:
        print(f"Erro ao processar o arquivo {link}: {e}")
    finally:
        # Remove o arquivo temporário após uso
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)

# Concatena todos os DataFrames em um único DataFrame
if dataframes:
    combined_df = pd.concat(dataframes, ignore_index=True)
    pd.set_option('display.max_columns', None)

    # Definindo os caminhos dos arquivos de saída
    output_file = r"/opt/nifi/input/relatorio_passageiros_x/relatorio_passageiros.xlsx"
    csv_file = r"/opt/nifi/input/relatorio_passageiros_x/relatorio_passageiros.csv"
    parquet_file = r"/opt/nifi/input/relatorio_passageiros/relatorio_passageiros.parquet"

    for caminho in (output_file, parquet_file):
        os.makedirs(os.path.dirname(caminho), exist_ok=True)

    # Salva o DataFrame combinado em um arquivo Excel .xlsx
    combined_df.to_excel(output_file, index=False)
    print(f"Todos os dados salvos em {output_file}")

    # Lê o arquivo Excel salvo e cria um CSV
    combined_df.to_csv(csv_file, sep=';', index=False, quoting=csv.QUOTE_ALL)
    print(f"Dados salvos em CSV: {csv_file}")

    # Verifica se o CSV foi criado com sucesso antes de gerar o Parquet
    if os.path.exists(csv_file):
        try:
            # Gera um arquivo Parquet a partir do CSV
            combined_df.to_parquet(parquet_file, index=False)
            print(f"Dados salvos em Parquet: {parquet_file}")
        except Exception as e:
            print(f"Erro ao gerar o arquivo Parquet: {e}")
    else:
        print("O arquivo CSV não foi criado, portanto o Parquet não será gerado.")

    # Aplicar permissões de acesso apenas para Linux
    os.chmod(output_file, 0o777)
    os.chmod(csv_file, 0o777)
    os.chmod(parquet_file, 0o777)

else:
    print("Nenhum dado foi carregado.")
