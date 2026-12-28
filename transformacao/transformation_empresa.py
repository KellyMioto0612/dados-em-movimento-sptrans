from comum import transformar

# Campo da API Olho Vivo -> coluna final
COLUNAS = {
    "a": "codigo_operacao",
    "c": "codigo_empresa",
    "n": "nome_empresa",
}

if __name__ == "__main__":
    transformar("empresa", COLUNAS)
