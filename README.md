# Dados em Movimento: os ônibus de São Paulo em um pipeline

Pipeline que coleta dados da API Olho Vivo (SPTrans) e dos relatórios de passageiros da prefeitura, trata, modela e entrega em um painel no Power BI.

![Painel Análise de Tráfego no Power BI](docs/dashboard.png)

## Arquitetura

```mermaid
flowchart LR
    A[API Olho Vivo] --> N[Apache NiFi]
    B[Relatórios de passageiros] --> N
    N --> R[(MinIO raw<br/>JSON e XLSX)]
    R -->|Python| T[(MinIO trusted<br/>Parquet)]
    T -->|Python e SQL| P[(PostgreSQL)]
    P --> D[Power BI]
```

| Pasta | O que tem |
|---|---|
| `coleta/` | Scripts que consultam a API e baixam os relatórios (executados pelo NiFi) |
| `transformacao/` | raw para trusted: seleção de campos, limpeza de texto e gravação em Parquet |
| `carga/` | trusted para tabelas `stg_` no PostgreSQL |
| `sql/` | Criação e carga das dimensões e fatos |
| `nifi/` | Template do fluxo exportado do NiFi |
| `tests/` | Testes das transformações com dados simulados |

## Meu papel

Desenvolvi o pipeline, da coleta na API à carga no PostgreSQL. O projeto foi feito em grupo, na pós-graduação em Análise de Big Data, Data Engineering (Labdata FIA, 2024).

Esta é uma versão revisada do código entregue: juntei as funções repetidas em `transformacao/comum.py`, padronizei a camada trusted em Parquet, tirei credenciais do código e incluí testes.

## Modelo de dados

![Modelo no Power BI](docs/modelo_dados.png)

O modelo da imagem é o da entrega original. Os scripts em `sql/` criam as tabelas principais; calendário e tabelas auxiliares foram feitos no Power BI.

## Como executar

Pré-requisitos: Python 3, NiFi, MinIO e PostgreSQL em execução e um token da [API Olho Vivo](https://www.sptrans.com.br/desenvolvedores/). O ambiente usado na pós foi baseado no [datalab](https://github.com/fabiogjardim/datalab).

1. Instale as dependências: `pip install -r requirements.txt`
2. Defina no ambiente as variáveis de `.env.example`. `SPTRANS_TOKEN` e as do MinIO também precisam existir no container do NiFi.
3. Copie os arquivos de `coleta/` e `transformacao/` para `/opt/nifi/scripts` no container e importe `nifi/fluxo_sptrans.xml`. O template não traz as credenciais do MinIO, que devem ser preenchidas nos processadores `PutS3Object`.
4. Depois que o fluxo rodar, execute `python transformacao/transformation_relatorio_passageiros.py`, que não faz parte do template.
5. Crie o banco `dw` e execute, nesta ordem:

```bash
psql -d dw -f sql/01_criar_tabelas.sql
python carga/trusted_para_postgres.py
psql -d dw -f sql/02_carregar_tabelas.sql
```

Testes: `pip install pytest && pytest`

## Limitações

- A limpeza de texto remove acentos.
- A carga lê todos os Parquet a cada execução. Para um histórico longo, o próximo passo seria carga incremental.
- Os testes usam dados simulados e não cobrem a API nem o fluxo do NiFi.
