from comum import transformar

# Campo da API Olho Vivo -> coluna final
COLUNAS = {
    "cc": "codigo_corredor",
    "nc": "nome_corredor",
}

if __name__ == "__main__":
    transformar("corredores", COLUNAS)
