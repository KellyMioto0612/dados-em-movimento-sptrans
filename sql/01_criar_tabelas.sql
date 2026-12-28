-- Camada refined: dimensões e fatos usados pelo Power BI
CREATE TABLE IF NOT EXISTS dim_corredores (
    codigo_corredor  VARCHAR(20) PRIMARY KEY,
    nome_corredor    VARCHAR(100),
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_empresa (
    codigo_empresa   VARCHAR(20) PRIMARY KEY,
    codigo_operacao  VARCHAR(20),
    nome_empresa     VARCHAR(150),
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_linha_buscar (
    codigo_identificador INT PRIMARY KEY,
    codigo_linha         VARCHAR(20),
    sentido_linha        INT,
    codigo_sentido       VARCHAR(25),
    modo_circular        BOOLEAN,
    parte1_letreiro      VARCHAR(20),
    parte2_letreiro      VARCHAR(20),
    letreiro_tp          VARCHAR(150),
    letreiro_st          VARCHAR(150),
    data_atualizacao     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_paradas (
    codigo_parada    BIGINT PRIMARY KEY,
    nome_parada      VARCHAR(150),
    endereco_parada  VARCHAR(250),
    latitude_parada  DECIMAL(9, 6),
    longitude_parada DECIMAL(9, 6),
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dim_posicao_garagem (
    codigo_linha         VARCHAR(20),
    codigo_identificador INT,
    sentido              INT,
    destino              VARCHAR(150),
    origem               VARCHAR(150),
    qtd_veiculos         INT,
    prefixo_veiculo      VARCHAR(20),
    acessibilidade       BOOLEAN,
    dt_competencia       TIMESTAMPTZ,
    latitude             DECIMAL(9, 6),
    longitude            DECIMAL(9, 6),
    data_atualizacao     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ft_posicao_veiculo (
    prefixo_veiculo      VARCHAR(20),
    acessivel            BOOLEAN,
    dt_captura           TIMESTAMPTZ,
    latitude             DECIMAL(9, 6),
    longitude            DECIMAL(9, 6),
    codigo_linha         VARCHAR(20),
    codigo_identificador INT,
    sentido_linha        INT,
    codigo_sentido       VARCHAR(25),
    origem               VARCHAR(150),
    destino              VARCHAR(150),
    quantidade_veiculos  INT,
    data_atualizacao     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ft_relatorio_passageiros (
    dt_extracao                         DATE,
    codigo_linha                        VARCHAR(20),
    linha                               VARCHAR(150),
    grupo                               VARCHAR(100),
    lote                                VARCHAR(100),
    codigo_empresa                      VARCHAR(20),
    empresa                             VARCHAR(150),
    passageiros_pagantes                BIGINT,
    passageiros_comum_e_vt              BIGINT,
    passageiros_com_gratuidade          BIGINT,
    passageiros_com_gratuidade_est      BIGINT,
    passageiros_int_onibus_para_onibus  BIGINT,
    tot_passageiros_transportados       BIGINT,
    data_atualizacao                    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
