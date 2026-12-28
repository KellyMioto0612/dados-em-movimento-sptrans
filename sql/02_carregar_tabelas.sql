-- Recarrega dimensões e fatos a partir das tabelas stg_. Pode ser executado de novo sem duplicar dados.
BEGIN;

TRUNCATE dim_corredores, dim_empresa, dim_linha_buscar, dim_paradas,
         dim_posicao_garagem, ft_posicao_veiculo, ft_relatorio_passageiros;

INSERT INTO dim_corredores (codigo_corredor, nome_corredor)
SELECT DISTINCT ON (codigo_corredor) codigo_corredor::VARCHAR, nome_corredor
FROM stg_corredores ORDER BY codigo_corredor;

INSERT INTO dim_empresa (codigo_empresa, codigo_operacao, nome_empresa)
SELECT DISTINCT ON (codigo_empresa) codigo_empresa::VARCHAR, codigo_operacao::VARCHAR, nome_empresa
FROM stg_empresa ORDER BY codigo_empresa;

-- A busca por termo (0 a 9) devolve a mesma linha várias vezes
INSERT INTO dim_linha_buscar (codigo_identificador, codigo_linha, sentido_linha, codigo_sentido, modo_circular,
                              parte1_letreiro, parte2_letreiro, letreiro_tp, letreiro_st)
SELECT DISTINCT ON (codigo_identificador)
       codigo_identificador,
       CONCAT(parte1_letreiro, '-', parte2_letreiro),
       sentido,
       CONCAT(parte1_letreiro, '-', parte2_letreiro, '-', sentido),
       modo_circular, parte1_letreiro, parte2_letreiro::VARCHAR, letreiro_tp, letreiro_st
FROM stg_linha_buscar ORDER BY codigo_identificador;

INSERT INTO dim_paradas (codigo_parada, nome_parada, endereco_parada, latitude_parada, longitude_parada)
SELECT DISTINCT ON (codigo_parada) codigo_parada, nome_parada, endereco_parada, latitude_parada, longitude_parada
FROM stg_parada_buscar ORDER BY codigo_parada;

-- A limpeza de texto remove os ':' do horário, que chega como 2024-11-03T014033Z (UTC)
INSERT INTO dim_posicao_garagem (codigo_linha, codigo_identificador, sentido, destino, origem, qtd_veiculos,
                                 prefixo_veiculo, acessibilidade, dt_competencia, latitude, longitude)
SELECT DISTINCT codigo_linha, codigo_identificador, sentido, destino, origem, qtd_veiculos,
       prefixo_veiculo::VARCHAR, acessibilidade,
       TO_TIMESTAMP(dt_competencia, 'YYYY-MM-DD"T"HH24MISS')::TIMESTAMP AT TIME ZONE 'UTC',
       latitude, longitude
FROM stg_posicao_garagem;

INSERT INTO ft_posicao_veiculo (prefixo_veiculo, acessivel, dt_captura, latitude, longitude, codigo_linha,
                                codigo_identificador, sentido_linha, codigo_sentido, origem, destino, quantidade_veiculos)
SELECT DISTINCT prefixo_veiculo::VARCHAR, acessibilidade,
       TO_TIMESTAMP(dt_competencia, 'YYYY-MM-DD"T"HH24MISS')::TIMESTAMP AT TIME ZONE 'UTC',
       latitude, longitude, codigo_linha, codigo_identificador, sentido,
       CONCAT(codigo_linha, '-', sentido), origem, destino, qtd_veiculos
FROM stg_posicao;

-- "8000-10 - TERM. LAPA" ou "800010 - ..." viram o código 8000-10
INSERT INTO ft_relatorio_passageiros (dt_extracao, codigo_linha, linha, grupo, lote, codigo_empresa, empresa,
                                      passageiros_pagantes, passageiros_comum_e_vt, passageiros_com_gratuidade,
                                      passageiros_com_gratuidade_est, passageiros_int_onibus_para_onibus,
                                      tot_passageiros_transportados)
SELECT r."data"::DATE,
       REGEXP_REPLACE(r."Linha", '^\s*([0-9A-Z]{4})-?([0-9]{2}).*$', '\1-\2'),
       r."Linha", r."Grupo", r."Lote", e.codigo_empresa, r."Empresa",
       r."Passageiros_Pagantes", r."Passageiros_Comum_e_VT", r."Passageiros_Com_Gratuidade",
       r."Passageiros_Com_Gratuidade_Est", r."Passageiros_Int_Onibus_Para_Onibus", r."Tot_Passageiros_Transportados"
FROM stg_relatorio_passageiros r
LEFT JOIN (SELECT nome_empresa, MIN(codigo_empresa) AS codigo_empresa FROM dim_empresa GROUP BY nome_empresa) e
       ON e.nome_empresa = r."Empresa";

COMMIT;
