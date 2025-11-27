"""/////////////////////////////////////          Salva BASEROW            ////////////////////////////////////////////////"""

import pandas as pd, warnings
warnings.filterwarnings("ignore")

from ZZ_SQLVITRINENotion import  Get_Notion, BATCH_Update_Notion, Get_Postgres

def Notion_Saldo():

    ### Parametros Comuns:
    INDEX = 'CPF ou CNPJ' # Column ID comum para comparação entre os arquivos
    # TABLEID = 608 # Arquivo BaseRow N° da Tabela
    ARQUIVOSITE = f"empresas_contagem.csv" # Arquivo baixado do site

    # Lê o BASEROW:
    df = Get_Notion(database_id="21d36fd59cd88047a835f8d688c71910", includes=[ "id", "CPF ou CNPJ", "Associado", "Saldo Atual", "Rank Monetário", "Rank Recência Compra", "Rank Recência Venda"])
    # df.to_excel("NotionQV.xlsx", index=False)
    # df = pd.read_excel("NotionQV.xlsx")
    print("Foi-se")


    df.fillna('', inplace=True)
    df=df.astype(str)

    # df["Na Vitrine"] = (
    #     df["Na Vitrine"]
    #     .fillna(0)            # NaN → 0
    #     .replace(r"^\s*$", 0, regex=True)  # espaços → 0
    #     .astype(int)
    # )

    df_SITE = Get_Postgres(TableName="z3saldo_associados", includes=['cnpj_ou_cpf','nome_fantasia','saldo_atual','rank_monetario','rank_recencia_compra','rank_recencia_venda'])

    df_SITE = df_SITE.rename(columns={
        'cnpj_ou_cpf': 'CPF ou CNPJ',
        'nome_fantasia': 'Associado',
        'saldo_atual': 'Saldo Atual',
        'rank_monetario': 'Rank Monetário',
        'rank_recencia_compra': 'Rank Recência Compra',
        'rank_recencia_venda': 'Rank Recência Venda'
    })

    # df["Saldo Atual"] = df["Saldo Atual"].astype(float).map("{:.2f}".format)
    # df_SITE["Saldo Atual"] = df_SITE["Saldo Atual"].astype(float).map("{:.2f}".format)

    # df_SITE['Saldo Atual'] = df_SITE['Saldo Atual'].str.replace('.', '', regex=False).str.replace(',', '', regex=False).astype(float) /100
    df['Saldo Atual'] = df['Saldo Atual'].apply(lambda x: f"{float(x if x!= '' else 0):.2f}")
    df_SITE['Saldo Atual'] = df_SITE['Saldo Atual'].apply(lambda x: f"{float(x if x!= '' else 0):.2f}")

    df['Rank Monetário'] = df['Rank Monetário'].apply(lambda x: f"{int(float(x)) if x != '' else 0}")
    df['Rank Recência Compra'] = df['Rank Recência Compra'].apply(lambda x: f"{int(float(x)) if x != '' else 0}")
    df['Rank Recência Venda'] = df['Rank Recência Venda'].apply(lambda x: f"{int(float(x)) if x != '' else 0}")


    # print(df[df["Associado"] == "AMANDA RODRIGUES DE SOUZA ALMEIDA"].iloc[0])
    # print(df_SITE[df_SITE["Associado"] == "AMANDA RODRIGUES DE SOUZA ALMEIDA"].iloc[0])
    # print("\n\n\n\n\n\n")

    # # df_filtrado = df[df['Associado'].isin(df_SITE['Associado'])]
    # df_filtrado = df.merge(df_SITE[['Associado']], on='Associado', how='inner')

    # if "Na Vitrine" in df_filtrado.columns:
    #     df_filtrado = df_filtrado.drop(columns=["Na Vitrine"])

    # # ADD o id no df final:
    # df_final = df_filtrado.merge(
    #     df_SITE[["Associado", "Na Vitrine"]],
    #     on="Associado",
    #     how="left"
    # )
    # # df_final.to_csv("ficjs.csv", index=False)
    
    df_SITE.fillna('', inplace=True)
    df_SITE = df_SITE.astype(str)
    df_SITE[INDEX] = df_SITE[INDEX].astype(str)

    ListaNotion = df.drop(df.columns[:1], axis=1).to_dict(orient='records') #AQui
    # ListaNotion = df[["Associado", "Na Vitrine"]].to_dict(orient='records') #AQui
    ListaAssociadosLaks = df_SITE.to_dict(orient='records')
    # ListaAssociadosLaks = df_final[["Associado", "Na Vitrine"]].to_dict(orient='records')
    
    

    print(ListaNotion[0] if ListaNotion.__len__() else 'Baserow Vazio')
    print(ListaAssociadosLaks[0] if ListaAssociadosLaks.__len__() else '')
    print('')

    print(f'Total de Valores no NOTION: {ListaNotion.__len__()}')
    print(f'Total de Valores no LAKS: {ListaAssociadosLaks.__len__()}')
    print('')
    # quit()

    # valores_presentes = [valor for valor in ListaNotion if valor in ListaAssociadosLaks] # Valores a serem ignorados já foram criados

    """ 
    #####
    if df.empty:
        valores_to_Create = [valor for valor in ListaAssociadosLaks]
    else: 
        valores_to_Create = [valor for valor in ListaAssociadosLaks if valor not in ListaNotion and valor[INDEX] not in df[INDEX].tolist()] # valores a serem criados
    print(f'Valores to Create: {valores_to_Create.__len__()}')
    """
    ######
    
    valores_to_Update = [valor for valor in ListaNotion if valor not in ListaAssociadosLaks and valor[INDEX] in df_SITE[INDEX].tolist()] # valores a serem Updated
    # valores_to_Delete =  [valor for valor in ListaNotion if valor not in ListaAssociadosLaks and valor[INDEX] not in df_SITE[INDEX].tolist()] # valores a serem deletados

    print(f'Valores to Update: {valores_to_Update.__len__()}')
    # print(f'Valores to Delete: {valores_to_Delete.__len__()}')

    # for i in valores_to_Update:
    #     print(i)

    # print(df[df["Associado"] == "JOÃO AGUIAR ARQUITETURA"].iloc[0])
    # print(df_SITE[df_SITE["Associado"] == "JOÃO AGUIAR ARQUITETURA"].iloc[0])
    # print("\n\n\n\n\n\n")

    """ 
    # Create:
    if valores_to_Create.__len__():
        BATCH_Create_Notion(data_list=valores_to_Create)
        # for val in valores_to_Create:
            # vectorizator(val)
    
    # Delete
    if valores_to_Delete.__len__():
        # Encontrar (IDs) Linha valores na tabela do BaseRow:
        valores_filtrar = [item[INDEX] for item in valores_to_Delete]

        # Filtrar o DataFrame para capturar as linhas correspondentes
        DeletedLinesBaserow = df[df[INDEX].isin(valores_filtrar)]
        DeletedIds = DeletedLinesBaserow['id'].tolist()
        # print(DeletedIds)

        BATCH_Delete_Notion(data_list=DeletedIds)

    """
    # Update:
    if valores_to_Update.__len__():
        # Encontrar (IDs) Linha valores na tabela do BaseRow:
        valores_filtrar = [item[INDEX] for item in valores_to_Update]

        UpdatedLinesBaserow = df[df[INDEX].isin(valores_filtrar)][['id', INDEX]]
        # print(UpdatedLinesBaserow)

        EXCLUIR = {"CPF ou CNPJ", "Associado", "id"}

        ListaUpdate = [
            {
                'id': next(  # Adiciona o campo 'ID' com o valor correspondente
                    item['id'] for item in UpdatedLinesBaserow.to_dict(orient='records')
                    if item[INDEX] == valor[INDEX]
                ),
                # espalha tudo MENOS as chaves excluídas
                **{k: v for k, v in valor.items() if k not in EXCLUIR}
            }
            for valor in ListaAssociadosLaks if valor[INDEX] in UpdatedLinesBaserow[INDEX].tolist()
        ]
        print(ListaUpdate[0])
        # quit()
        BATCH_Update_Notion(data_list=ListaUpdate, parent="21d36fd59cd88047a835f8d688c71910")
        # quit()
# Notion_Saldo()
