from comum import transformar

# Campo da API Olho Vivo -> coluna final
COLUNAS = {
    "cp": "codigo_parada",
    "np": "nome_parada",
    "ed": "endereco_parada",
    "py": "latitude_parada",
    "px": "longitude_parada",
}

if __name__ == "__main__":
    transformar("parada_buscar", COLUNAS)
