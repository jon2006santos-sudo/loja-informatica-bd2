from bson.errors import InvalidId
from bson.objectid import ObjectId
from mysql.connector import Error
from pymongo.errors import PyMongoError
from db_config import get_mongo_collection, get_mysql_connection


# ================= MYSQL (RELACIONAL) =================

def listar_produtos_join():
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT
                p.id_produto,
                p.codigo_sku,
                p.nome AS produto,
                c.nome AS categoria,
                p.preco,
                p.estoque
            FROM produtos p
            INNER JOIN categorias c ON p.id_categoria = c.id_categoria
            ORDER BY p.id_produto
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
        print("\n--- PRODUTOS (JOIN produtos + categorias) ---")
        for r in rows:
            print(
                f"[{r['id_produto']}] {r['codigo_sku']} | {r['produto']} | "
                f"Cat: {r['categoria']} | R$ {r['preco']:.2f} | Estoque: {r['estoque']}"
            )
    except Error as e:
        print(f"Erro no MySQL: {e}")
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def listar_vendas_join():
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT
                v.id_venda,
                p.codigo_sku,
                p.nome AS produto,
                c.nome AS categoria,
                v.quantidade,
                v.valor_total,
                v.data_venda
            FROM vendas v
            INNER JOIN produtos p ON v.id_produto = p.id_produto
            INNER JOIN categorias c ON p.id_categoria = c.id_categoria
            ORDER BY v.id_venda DESC
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
        print("\n--- VENDAS (JOIN vendas + produtos + categorias) ---")
        for r in rows:
            print(
                f"Venda #{r['id_venda']} | {r['codigo_sku']} - {r['produto']} "
                f"({r['categoria']}) | Qtd: {r['quantidade']} | Total: R$ {r['valor_total']:.2f}"
            )
    except Error as e:
        print(f"Erro no MySQL: {e}")
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def cadastrar_produto():
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id_categoria, nome FROM categorias ORDER BY id_categoria")
        cats = cursor.fetchall()
        print("\nCategorias disponiveis:")
        for c in cats:
            print(f"  {c['id_categoria']} - {c['nome']}")

        sku = input("Codigo SKU (ex: INF-1005): ").strip().upper()
        nome = input("Nome do produto: ").strip()
        preco = float(input("Preco (ex: 350.00): ").strip())
        estoque = int(input("Estoque inicial: ").strip())
        id_cat = int(input("ID da categoria: ").strip())

        cursor.execute(
            """
            INSERT INTO produtos (codigo_sku, nome, preco, estoque, id_categoria)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (sku, nome, preco, estoque, id_cat),
        )
        conn.commit()
        print("Produto cadastrado com sucesso no MySQL!")
    except Error as e:
        print(f"Erro ao cadastrar produto: {e}")
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def atualizar_estoque_produto():
    try:
        id_prod = int(input("ID do produto para alterar estoque: ").strip())
        novo_estoque = int(input("Novo estoque: ").strip())

        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE produtos SET estoque = %s WHERE id_produto = %s",
            (novo_estoque, id_prod),
        )
        conn.commit()
        if cursor.rowcount > 0:
            print("Estoque atualizado!")
        else:
            print("Produto nao encontrado.")
    except ValueError:
        print("Erro: digite apenas numeros inteiros validos para o ID e o estoque.")
    except Error as e:
        print(f"Erro ao atualizar estoque: {e}")
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def excluir_produto():
    try:
        id_prod = int(input("ID do produto para excluir: ").strip())
        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM produtos WHERE id_produto = %s", (id_prod,))
        conn.commit()
        if cursor.rowcount > 0:
            print("Produto excluido do MySQL!")
        else:
            print("Produto nao encontrado.")
    except Error as e:
        print(f"Nao foi possivel excluir (verifique se ha vendas vinculadas): {e}")
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def registrar_venda():
    try:
        id_prod = int(input("ID do produto vendido: ").strip())
        qtd = int(input("Quantidade: ").strip())

        conn = get_mysql_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT preco, estoque FROM produtos WHERE id_produto = %s", (id_prod,)
        )
        prod = cursor.fetchone()
        if not prod:
            print("Produto nao encontrado.")
            return
        if prod["estoque"] < qtd:
            print(f"Estoque insuficiente! Disponivel: {prod['estoque']}")
            return

        total = float(prod["preco"]) * qtd
        cursor.execute(
            "INSERT INTO vendas (id_produto, quantidade, valor_total) VALUES (%s, %s, %s)",
            (id_prod, qtd, total),
        )
        cursor.execute(
            "UPDATE produtos SET estoque = estoque - %s WHERE id_produto = %s",
            (qtd, id_prod),
        )
        conn.commit()
        print(f"Venda registrada! Total: R$ {total:.2f} | Estoque atualizado.")
    except Error as e:
        print(f"Erro ao registrar venda: {e}")
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()


# ================= MONGODB (NAO RELACIONAL) =================

def inserir_avaliacao_mongo():
    try:
        col = get_mongo_collection()
        sku = input("Codigo SKU (ex: INF-1001): ").strip().upper()
        cliente = input("Nome do cliente: ").strip()
        nota = int(input("Nota (1 a 5): ").strip())
        status = input("Status (Verificada / Nao Verificada): ").strip()
        comentario = input("Comentario (opcional, max 300 chars): ").strip()

        doc = {
            "codigo_sku": sku,
            "cliente": cliente,
            "nota": nota,
            "status_compra": status,
        }
        if comentario:
            doc["comentario"] = comentario

        res = col.insert_one(doc)
        print(f"Avaliacao inserida no MongoDB! ID: {res.inserted_id}")
    except PyMongoError as e:
        print(f"\n[BLOQUEADO PELO $jsonSchema DO MONGODB]\nMotivo: {e}")


def testar_documento_invalido_mongo():
    """Demonstra na apresentacao a rejeicao por regex/schema."""
    try:
        col = get_mongo_collection()
        doc_invalido = {
            "codigo_sku": "SKU-INVALIDO",  # falha no pattern ^INF-[0-9]{4}$
            "cliente": "Teste",
            "nota": 9,  # falha no maximum: 5
            "status_compra": "Verificada",
        }
        col.insert_one(doc_invalido)
    except PyMongoError as e:
        print("\n--- DEMONSTRACAO DE VALIDACAO $jsonSchema ---")
        print("Tentativa de inserir documento com SKU 'SKU-INVALIDO' e nota 9:")
        print(f"MongoDB rejeitou corretamente:\n{e}")


def listar_avaliacoes_mongo():
    try:
        col = get_mongo_collection()
        docs = list(col.find())
        print("\n--- AVALIACOES NO MONGODB ---")
        for d in docs:
            print(
                f"ID: {d['_id']} | SKU: {d.get('codigo_sku')} | Cliente: {d.get('cliente')} | "
                f"Nota: {d.get('nota')}/5 | Status: {d.get('status_compra')} | "
                f"Obs: {d.get('comentario', '-')}"
            )
    except PyMongoError as e:
        print(f"Erro ao consultar MongoDB: {e}")


def atualizar_avaliacao_mongo():
    try:
        col = get_mongo_collection()
        doc_id = input("Informe o _id da avaliacao no MongoDB: ").strip()
        nova_nota = int(input("Nova nota (1 a 5): ").strip())
        novo_comentario = input("Novo comentario: ").strip()

        res = col.update_one(
            {"_id": ObjectId(doc_id)},
            {"$set": {"nota": nova_nota, "comentario": novo_comentario}},
        )
        if res.matched_count > 0:
            print("Avaliacao atualizada no MongoDB!")
        else:
            print("Documento nao encontrado.")
    except (InvalidId, PyMongoError) as e:
        print(f"Erro ao atualizar avaliacao: {e}")


def excluir_avaliacao_mongo():
    try:
        col = get_mongo_collection()
        doc_id = input("Informe o _id da avaliacao para excluir: ").strip()
        res = col.delete_one({"_id": ObjectId(doc_id)})
        if res.deleted_count > 0:
            print("Avaliacao removida do MongoDB!")
        else:
            print("Documento nao encontrado.")
    except (InvalidId, PyMongoError) as e:
        print(f"Erro ao excluir avaliacao: {e}")


# ================= INTEGRACAO (MYSQL + MONGODB) =================

def ficha_completa_produto():
    sku = input("Digite o codigo SKU do produto (ex: INF-1001): ").strip().upper()
    try:
        conn = get_mysql_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT p.codigo_sku, p.nome, c.nome AS categoria, p.preco, p.estoque
            FROM produtos p
            INNER JOIN categorias c ON p.id_categoria = c.id_categoria
            WHERE p.codigo_sku = %s
        """
        cursor.execute(sql, (sku,))
        prod = cursor.fetchone()
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()

    if not prod:
        print("Produto nao encontrado no MySQL.")
        return

    col = get_mongo_collection()
    avaliacoes = list(col.find({"codigo_sku": sku}))

    print("\n================ FICHA INTEGRADA DO PRODUTO ================")
    print(f"[MySQL] SKU: {prod['codigo_sku']} | Nome: {prod['nome']}")
    print(f"[MySQL] Categoria: {prod['categoria']} | Preco: R$ {prod['preco']:.2f} | Estoque: {prod['estoque']}")

    if avaliacoes:
        media = sum(float(a["nota"]) for a in avaliacoes) / len(avaliacoes)
        print(f"[MongoDB] Avaliacoes: {len(avaliacoes)} | Media de notas: {media:.1f} / 5.0")
        for a in avaliacoes:
            print(f"  - {a['cliente']} ({a['nota']}/5, {a['status_compra']}): {a.get('comentario', 'Sem comentario')}")
    else:
        print("[MongoDB] Nenhuma avaliacao cadastrada para este SKU ainda.")
    print("============================================================")


def menu():
    while True:
        print("\n=== LOJA DE INFORMATICA (MySQL + MongoDB) ===")
        print("1 - Listar produtos (MySQL JOIN)")
        print("2 - Cadastrar produto (MySQL)")
        print("3 - Atualizar estoque (MySQL)")
        print("4 - Excluir produto (MySQL)")
        print("5 - Registrar venda (MySQL)")
        print("6 - Listar vendas (MySQL JOIN)")
        print("7 - Inserir avaliacao (MongoDB)")
        print("8 - Listar avaliacoes (MongoDB)")
        print("9 - Atualizar avaliacao (MongoDB)")
        print("10 - Excluir avaliacao (MongoDB)")
        print("11 - Testar documento INVALIDO (MongoDB $jsonSchema)")
        print("12 - Ficha completa do produto (INTEGRACAO MySQL + MongoDB)")
        print("0 - Sair")

        opcao = input("Escolha uma opcao: ").strip()
        if opcao == "1":
            listar_produtos_join()
        elif opcao == "2":
            cadastrar_produto()
        elif opcao == "3":
            atualizar_estoque_produto()
        elif opcao == "4":
            excluir_produto()
        elif opcao == "5":
            registrar_venda()
        elif opcao == "6":
            listar_vendas_join()
        elif opcao == "7":
            inserir_avaliacao_mongo()
        elif opcao == "8":
            listar_avaliacoes_mongo()
        elif opcao == "9":
            atualizar_avaliacao_mongo()
        elif opcao == "10":
            excluir_avaliacao_mongo()
        elif opcao == "11":
            testar_documento_invalido_mongo()
        elif opcao == "12":
            ficha_completa_produto()
        elif opcao == "0":
            print("Encerrando...")
            break
        else:
            print("Opcao invalida!")


if __name__ == "__main__":
    menu()