from comum import transformar

# Campo da API Olho Vivo -> coluna final
COLUNAS = {
    "cl": "codigo_identificador",
    "lc": "modo_circular",
    "lt": "parte1_letreiro",
    "tl": "parte2_letreiro",
    "sl": "sentido",
    "tp": "letreiro_tp",
    "ts": "letreiro_st",
}

if __name__ == "__main__":
    transformar("linha_buscar", COLUNAS)
