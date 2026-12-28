from comum import transformar

# Campo da API Olho Vivo -> coluna final
COLUNAS = {
    "c": "codigo_linha",
    "cl": "codigo_identificador",
    "sl": "sentido",
    "lt0": "destino",
    "lt1": "origem",
    "qv": "qtd_veiculos",
    "p": "prefixo_veiculo",
    "a": "acessibilidade",
    "ta": "dt_competencia",
    "py": "latitude",
    "px": "longitude",
}

if __name__ == "__main__":
    transformar("posicao_garagem", COLUNAS)
