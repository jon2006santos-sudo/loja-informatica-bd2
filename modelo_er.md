erDiagram
    CATEGORIAS ||--o{ PRODUTOS : classifica
    PRODUTOS ||--o{ VENDAS : gera

    CATEGORIAS {
        int id_categoria PK
        varchar nome UK
    }

    PRODUTOS {
        int id_produto PK
        varchar codigo_sku UK
        varchar nome
        decimal preco
        int estoque
        int id_categoria FK
    }

    VENDAS {
        int id_venda PK
        int id_produto FK
        int quantidade
        datetime data_venda
        decimal valor_total
    }