use("loja_informatica_nosql");

db.avaliacoes_produtos.drop();

db.createCollection("avaliacoes_produtos", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      title: "Validacao de Avaliacoes de Produtos de Informatica",
      required: ["codigo_sku", "cliente", "nota", "status_compra"],
      additionalProperties: true,
      properties: {
        codigo_sku: {
          bsonType: "string",
          pattern: "^INF-[0-9]{4}$",
          description: "Deve seguir o padrao INF-0000 (ex: INF-1001)"
        },
        cliente: {
          bsonType: "string",
          minLength: 2,
          description: "Nome do cliente com pelo menos 2 caracteres"
        },
        nota: {
          bsonType: ["int", "double"],
          minimum: 1,
          maximum: 5,
          description: "Nota de 1 a 5"
        },
        status_compra: {
          bsonType: "string",
          enum: ["Verificada", "Nao Verificada"],
          description: "Status permitido: Verificada ou Nao Verificada"
        },
        comentario: {
          bsonType: "string",
          maxLength: 300,
          description: "Comentario opcional de ate 300 caracteres"
        },
        especificacoes_observadas: {
          bsonType: "object",
          description: "Campos livres por tipo de item (ex: switch, frequencia, hz)"
        }
      }
    }
  },
  validationLevel: "strict",
  validationAction: "error"
});

// Indice para acelerar buscas e calculos por codigo_sku na integracao
db.avaliacoes_produtos.createIndex({ codigo_sku: 1 }, { name: "idx_codigo_sku" });

db.avaliacoes_produtos.insertMany([
  {
    codigo_sku: "INF-1001",
    cliente: "Carlos Souza",
    nota: 5,
    status_compra: "Verificada",
    comentario: "Excelente resposta tatil para digitar e jogar.",
    especificacoes_observadas: { switch: "Blue", formato: "ABNT2" }
  },
  {
    codigo_sku: "INF-1001",
    cliente: "Ana Paula",
    nota: 4,
    status_compra: "Verificada",
    comentario: "Bom acabamento, mas faz bastante barulho a noite.",
    especificacoes_observadas: { retroiluminacao: "RGB" }
  },
  {
    codigo_sku: "INF-1003",
    cliente: "Rafael Lima",
    nota: 5,
    status_compra: "Verificada",
    comentario: "Subiu em 3200MHz sem dor de cabeca.",
    especificacoes_observadas: { tecnologia: "DDR4", capacidade: "16GB" }
  },
  {
    codigo_sku: "INF-1004",
    cliente: "Marina Rocha",
    nota: 5,
    status_compra: "Nao Verificada",
    comentario: "Cores muito vivas no painel IPS e 144Hz fluido.",
    especificacoes_observadas: { painel: "IPS", taxa_atualizacao: "144Hz" }
  }
]);