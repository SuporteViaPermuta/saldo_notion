import  warnings, pandas as pd, requests
warnings.simplefilter(action='ignore', category=UserWarning)

# from notion_client import Client
# Configurações de conexão
# Inicialize o cliente do Notion com o token da sua integração
# notion = Client(auth="")


def Get_Notion(database_id="21d36fd59cd88047a835f8d688c71910", token="greatnotios", includes="*"):
    """
    Busca todos os dados de uma database do Notion e retorna um DataFrame.
    Compatível com qualquer versão da API.
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    has_more = True
    next_cursor = None
    results = []

    while has_more:
        url = f"https://api.notion.com/v1/databases/{database_id}/query"
        payload = {"page_size": 100}
        if next_cursor:
            payload["start_cursor"] = next_cursor

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

        results.extend(data["results"])
        has_more = data.get("has_more", False)
        next_cursor = data.get("next_cursor")

    # Converte propriedades em dicionário simples: {'id': '340cb748-d7d8-46ae-97bd-3d59c3598169', 'name': 'Ganho', 'color': 'green'}
    all_rows = []
    for item in results:
        props = item["properties"]
        row = {"id": item["id"]}
        for key, val in props.items():
            t = val["type"]
            v = val.get(t)
            if v is None:
                row[key] = ""
            elif t in ("title", "rich_text"):
                row[key] = v[0]["plain_text"] if v else ""
            elif t in ("select", "status"):
                row[key] = v["name"] if v else ""
            elif t == "multi_select":
                row[key] = ", ".join([x["name"] for x in v])
            elif t == "date":
                row[key] = v["start"] if v else ""
            elif t == "number":
                row[key] = v
            elif t == "checkbox":
                row[key] = v
            elif t == "people":
                # pega todos os nomes das pessoas associadas
                # row[key] = ", ".join([p.get("name", "") for p in v]) if v else ""

                # pega só o primeiro nome (ou e-mail) do campo de pessoas
                if v and len(v) > 0: row[key] = v[0].get("name", "")
                # if v and len(v) > 0: row[key] = v[0].get("person", {}).get("email", "")
            else:
                row[key] = str(v)
        all_rows.append(row)

    df = pd.DataFrame(all_rows)
    # for col in df.columns:
    #     print(col)

    if not df.empty and includes != "*" and isinstance(includes, list):
        df = df[includes]

    return df

# df = Get_Notion()
# df = Get_Notion(includes=[ "id", "CPF ou CNPJ", "Associado", "Status", "Data de Cadastro", "Responsável"])


# # print(df.iloc[0])
# df.to_excel("NotionF.xlsx", index=False)




def BATCH_Create_Notion(data_list=[], token="greatnotios", icone="https://www.notion.so/icons/groups_blue.svg"):

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    created_count = 0

    for data in data_list:

        properties = {}

        for key, value in data.items():

            # --- TITLE ---
            if key == "Título":
                properties[key] = {
                    "title": [{"text": {"content": str(value or "")}}]
                }

            # --- RICH TEXT ---
            elif key in ["Descrição", "Empresa", "Cidade"]:
                properties[key] = {
                    "rich_text": [{"text": {"content": str(value or "")}}]
                }

            # --- NUMBER ---
            elif key == "Valor":
                properties[key] = {
                    "rich_text": [{"text": {"content": str(value or "")}}]
                }

            elif key == "Associado":  # <- campo relation
                properties[key] = {
                    "relation": [{"id": str(value)}]
                }

            # --- FALLBACK (rich_text seguro) ---
            else:
                properties[key] = {
                    "rich_text": [{"text": {"content": str(value or "")}}]
                }


        payload = {
            "parent": {
                "database_id": "2b536fd59cd8807d8e8bf0a4b4771e14"
            },
            "icon": {
                "type": "external",
                "external": {
                    "url": f"{icone}"
                }
            },
            "properties": properties
        }
        # print(payload)
        # quit()

        url = "https://api.notion.com/v1/pages"
        response = requests.post(url, headers=headers, json=payload)

        if response.status_code == 200:
            created_count += 1
        else:
            print(f"Erro ao Criar nova linha: {response.status_code} - {response.text}")
            print("Payload enviado:")
            print(payload)
            return  # para evitar spam infinito e ver o erro com clareza

    print(f"{created_count} registros inseridos com sucesso no Notion!")






def BATCH_Update_Notion(
        data_list=[], 
        token="greatnotios", 
        parent ="2b536fd59cd8807d8e8bf0a4b4771e14", 
        icone="https://www.notion.so/icons/groups_blue.svg"):
    """
    Atualiza múltiplos registros (páginas) na database do Notion,
    com suporte aos tipos: title, select, date e rich_text.
    """

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    update_count = 0

    for data in data_list:
        # print(data)
        page_id = data.pop("id", None)
        # from time import sleep
        # print(page_id); sleep(1000000)
        # print(data)
        if not page_id:
            print(" X Registro sem 'id', pulando...")
            continue
        # Montar propriedades conforme tipo de cada campo
        properties = {}

        for key, value in data.items():
            if key == "Título":
                properties[key] = {
                    "title": [{"text": {"content": str(value or "")}}]
                }

            elif key in ("Na Vitrine", "Saldo Atual", "Rank Monetário", "Rank Recência Compra", "Rank Recência Venda"):  # campo tipo title
                properties[key] = {
                    # "number": int(float(value)) if value not in (None, "", "None") else 0
                    "number": float(value) if value not in (None, "", "None") else 0.00
                }
            
            elif key == "Associado":  # <- campo relation
                properties[key] = {
                    "relation": [{"id": str(value)}]
                }

            else:
                # Fallback genérico
                properties[key] = {
                    "rich_text": [{"text": {"content": str(value or '')}}]
                }

        payload = {
             "parent": {
                "database_id": f"{parent}"
            },
            "icon": {
                "type": "external",
                "external": {
                "url": f"{icone}"
                }
            },
            "properties": properties
        }

        # sleep(20)

        # Enviar PATCH para o Notion
        url = f"https://api.notion.com/v1/pages/{page_id}"
        response = requests.patch(url, headers=headers, json=payload)

        if response.status_code == 200:
            update_count += 1
            # print('ok')
        else:
            print(f"Erro ao atualizar {page_id}: {response.status_code} - {response.text}")

    print(f"{update_count} registros atualizados com sucesso no Notion!")





def SOFTBATCH_Delete_Notion(data_list=[], token="greatnotios", icone="https://www.notion.so/icons/tag_red.svg"):
    """
    Deleta múltiplas páginas do Notion.
    data_list: lista de IDs das páginas a serem deletadas.
    """

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    deleted_count = 0
    payload = {
        "icon": {
            "type": "external",
            "external": {
            "url": f"{icone}"
            }
        },
        "properties": {
            "Status": {
                "status": {
                    "name": "Ganho"
                }
            }
        }
    }

    for page_id in data_list:

        if not page_id or not isinstance(page_id, str):
            print(f"X ID inválido ({page_id}), pulando...")
            continue

        url = f"https://api.notion.com/v1/pages/{page_id}"


        # Para deletar no Notion você **não usa DELETE**,
        # response = requests.patch(url, headers=headers, json={"archived": True})
        response = requests.patch(url, headers=headers, json=payload)

        if response.status_code == 200:
            deleted_count += 1
            print(f"Página deletada (arquivada): {page_id}")
        else:
            print(f"Erro ao deletar {page_id}: {response.status_code} - {response.text}")

    print(f"{deleted_count} páginas deletadas com sucesso!")







def SearchRelation(
        query="Apple Baby",
        token="greatnotios",
        parent="21d36fd59cd88047a835f8d688c71910",
        column_query="Associado"):

    url = f"https://api.notion.com/v1/databases/{parent}/query"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    payload = {
        "filter": {
            "property": f"{column_query}",
            "title": {
                "equals": f"{query}"
            }
        }
    }
    # print("[DEBUG] Payload:", json.dumps(payload, indent=2))
    response = requests.post(url, json=payload, headers=headers)

    if response.status_code != 200:
        print("Erro:", response.text)
        return None

    data = response.json()
    results = data.get("results", [])

    if not results:
        return None  # nada encontrado

    # Se encontrou mais de uma, retorna apenas a primeira
    first = results[0]
    page_id = first.get("id")

    return page_id

# print(SearchRelation(query="V8 AROMAS"))









def BATCH_Delete_Notion(data_list=[], token="greatnotios"):
    """
    Deleta múltiplas páginas do Notion.
    data_list: lista de IDs das páginas a serem deletadas.
    """

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    deleted_count = 0

    for page_id in data_list:

        if not page_id or not isinstance(page_id, str):
            print(f"X ID inválido ({page_id}), pulando...")
            continue

        url = f"https://api.notion.com/v1/pages/{page_id}"

        # Para deletar no Notion você **não usa DELETE**,
        # você arquiva a página com PATCH: {"archived": true}
        response = requests.patch(url, headers=headers, json={"archived": True})

        if response.status_code == 200:
            deleted_count += 1
            print(f"Página deletada (arquivada): {page_id}")
        else:
            print(f"Erro ao deletar {page_id}: {response.status_code} - {response.text}")

    print(f"{deleted_count} páginas deletadas com sucesso!")


import psycopg2, pandas as pd, warnings
warnings.simplefilter(action='ignore', category=UserWarning)

db_config = {
    "dbname": "postgres",
    "user": "postgres.gumtdqwzdskbjxzijnto",
    "password": "Lipidios10$*",
    "host": "aws-0-sa-east-1.pooler.supabase.com",
    "port": "5432",  # Padrão+1 do PostgreSQL porta pública
}

def Get_Postgres(includes=["*"], TableName="z1lista_associados"):

    query = f'select {", ".join(includes)} from "{TableName}"'
    # query = 'select * from "z1lista_associados"'

    conn = psycopg2.connect(**db_config)

    # Criar um DataFrame com os dados da tabela
    df = pd.read_sql(query, conn)

    # Fechar a conexão
    conn.close()

    # Exibir os dados
    # print(df)
    return df

