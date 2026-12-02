CREATE DATABASE IF NOT EXISTS loja_informatica
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE loja_informatica;

CREATE TABLE categorias (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE produtos (
    id_produto INT AUTO_INCREMENT PRIMARY KEY,
    codigo_sku VARCHAR(12) NOT NULL UNIQUE,
    nome VARCHAR(120) NOT NULL,
    preco DECIMAL(10, 2) NOT NULL CHECK (preco >= 0),
    estoque INT NOT NULL DEFAULT 0 CHECK (estoque >= 0),
    id_categoria INT NOT NULL,
    CONSTRAINT fk_produtos_categoria
        FOREIGN KEY (id_categoria) REFERENCES categorias(id_categoria)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE vendas (
    id_venda INT AUTO_INCREMENT PRIMARY KEY,
    id_produto INT NOT NULL,
    quantidade INT NOT NULL CHECK (quantidade > 0),
    data_venda DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    valor_total DECIMAL(10, 2) NOT NULL CHECK (valor_total >= 0),
    CONSTRAINT fk_vendas_produto
        FOREIGN KEY (id_produto) REFERENCES produtos(id_produto)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Dados iniciais para facilitar a demonstracao
INSERT INTO categorias (nome) VALUES
('Perifericos'),
('Memorias e Armazenamento'),
('Monitores');

INSERT INTO produtos (codigo_sku, nome, preco, estoque, id_categoria) VALUES
('INF-1001', 'Teclado Mecanico Switch Azul ABNT2', 249.90, 15, 1),
('INF-1002', 'Mouse Gamer Sem Fio 16000 DPI', 179.00, 22, 1),
('INF-1003', 'Memoria RAM DDR4 16GB 3200MHz', 289.90, 18, 2),
('INF-1004', 'Monitor IPS 24 Full HD 144Hz', 899.00, 8, 3);

INSERT INTO vendas (id_produto, quantidade, valor_total) VALUES
(1, 2, 499.80),
(3, 1, 289.90),
(4, 1, 899.00);