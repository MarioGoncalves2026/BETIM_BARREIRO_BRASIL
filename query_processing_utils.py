import pandas as pd


def flatten_electrical_raw_value_data(queried_data, version): # achatamento de dados eletricos nas 2 versões, itera sobre um conjunto de caracteristicas eletricas e coloca em um df
    """Receives queried data from a version of the Electrical collection and flattens the
        nested dictionaries inside the raw_values field

    Args:
        queried_data (list): List of queried documents from the Electrical collections 
        version (string): V1 or V2

    Raises:
        ValueError: _description_

    Returns:
        _type_: Data in a format ready to be added to a DataFrame
    """
  
    if version == 'V1': datetime_name = 'datetime_request'
    elif version == 'V2': datetime_name = 'datetime'
    else: raise ValueError('Version for Electrical needs to be set as V1 or V2') # nenhuma coleção 

    flattened_data = []

    # Iteração nos documentos queried_data
    for document in queried_data: # Para acda documento itera sobre as chaves e o valor do campo raw_values
        for line_conection_name, line_conection_value in document['raw_values'].items(): # para cada conexão de linha ele itera
            for variable_name, variable_value in line_conection_value.items():
                for phase_name, phase_value in variable_value.items():
                    flattened_data.append({ # construção de um dicionario com os valores achatados
                        '_id': document['_id'], 
                        'datetime': document[datetime_name],
                        'line_conection_name':line_conection_name,
                        'variable_name':variable_name,
                        'phase_name':phase_name,
                        'value':phase_value
                        })
    return flattened_data

"A função flatten_electrical_raw_value_data processa documentos de uma coleção elétrica (com duas versões possíveis de dados: V1 ou V2) "
"e achata os dados do campo raw_values, que está aninhado em múltiplos níveis. Para cada documento, ela extrai as informações sobre a conexão da linha, "
"variável, fase e valor, e organiza essas informações em um formato plano (dicionários simples), pronto para ser adicionado a um DataFrame. "
"Ela retorna uma lista de dicionários com todos os dados achatados."


# def flatten_ProcessingRealTime(document):
#     """Flattens a queried ProcessingRealTime document

#     Args:
#         document (dict): Dictionary queried from the collection

#     Returns:
#         dict: Data in a format ready to be added to a DataFrame
#     """
    
#     # Your processing logic here
#     df = pd.DataFrame(document['data'])
#     temp_flat_data_entry={
#         "_id":document['_id'],
#         "datetime":document["datetime"]}
#     min_values = df.min()
#     max_values = df.max()
#     mean_values = df.mean()

#     for cable_number in df.columns:
#         temp_flat_data_entry['ampacity_min_'+str(cable_number)] = min_values[cable_number]
#         temp_flat_data_entry['ampacity_max_'+str(cable_number)] = max_values[cable_number]
#         temp_flat_data_entry['ampacity_mean_'+str(cable_number)] = mean_values[cable_number]

#     return temp_flat_data_entry





def flatten_ProcessingRealTimeV2(document): # cria um df do campo data e calcula mínimo, máximo e a média e add ao dicionario
    """Flattens a queried ProcessingRealTimeV2 document

    Args:
        document (dict): Dictionary queried from the collection

    Returns:
        dict: Data in a format ready to be added to a DataFrame
    """
    # Your processing logic here
    df = pd.DataFrame(document['data']).transpose() # transpoe os dados
    temp_flat_data_entry={ # dicionario com id e valor datetime
        "_id":document['_id'],
        "datetime":document["datetime"]}
    min_values = df.min() # calculo das estatisticas para cada coluna do dataframe
    max_values = df.max()
    mean_values = df.mean()

    for cable_number in df.columns: # Para cada cabo, ele adiciona o valor estatistico da ampacidade
        temp_flat_data_entry['ampacity_min_'+str(cable_number)] = min_values[cable_number]
        temp_flat_data_entry['ampacity_max_'+str(cable_number)] = max_values[cable_number]
        temp_flat_data_entry['ampacity_mean_'+str(cable_number)] = mean_values[cable_number]

    return temp_flat_data_entry

"A função flatten_ProcessingRealTimeV2(document) pega um documento que contém dados sobre vários cabos (no campo data), calcula os valores mínimos, "
"máximos e médios para cada cabo e retorna um dicionário plano com esses valores, pronto para ser adicionado a um DataFrame ou usado em outra análise."



# def query_batch_ProcessingRealTime(batch_size, db):
#     """Queries the ProcessingRealTime collection in batches the size specified by batch_size

#     Args:
#         batch_size (int): Size of the batches to query
#         db (pymongo database): Pymongo database conection

#     Returns:
#         dict: Data in a format ready to be added to a DataFrame
#     """
#     # Define batch size and total documents count
#     collection = db['ProcessingRealTime']
#     # Get the total number of documents in the collection
#     total_documents = db['ProcessingRealTime'].count_documents({"project_id":"BETIM6-BARREIRO","parameter":"ampacity"})  
#     flatten_data = []

#     # Iterate over the collection in batches
#     for i in range(0, total_documents, batch_size):
#         # Skip documents already processed
#         cursor = collection.find({"project_id":"BBETIM6-BARREIRO", "parameter":"ampacity"}).skip(i).limit(batch_size)
        
#         # Process the batch
#         for document in cursor:
#             flatten_data.append(flatten_ProcessingRealTime(document))
    
#     return flatten_data




def query_batch_ProcessingRealTimeV2(batch_size, db): # consulta a coleção por lotes, achata os dados, calcula estatisticas e retorna no final
    """Queries the ProcessingRealTimeV2 collection in batches the size specified by batch_size

    Args:
        batch_size (int): Size of the batches to query
        db (pymongo database): Pymongo database conection

    Returns:
        dict: Data in a format ready to be added to a DataFrame
    """
    # Define batch size and total documents count
    collection = db['ProcessingRealTimeV2']
    # Get the total number of documents in the collection
    total_documents = db['ProcessingRealTimeV2'].count_documents({"project_id":"BETIM6-BARREIRO","parameter":"ampacity"})
    flatten_data = []

    # Iterate over the collection in batches
    for i in range(0, total_documents, batch_size):
        # Skip documents already processed
        cursor = collection.find({"project_id":"BETIM6-BARREIRO", "parameter":"ampacity"}).skip(i).limit(batch_size) # salta docs processados até ao indice i/restringe até valor máximo
        
        # Process the batch
        for document in cursor:
            flatten_data.append(flatten_ProcessingRealTimeV2(document))
    
    return flatten_data

"A função query_batch_ProcessingRealTimeV2(batch_size, db) consulta a coleção ProcessingRealTimeV2 do banco de dados MongoDB em lotes de tamanho especificado pelo parâmetro batch_size. "
"Para cada documento retornado, ela chama a função flatten_ProcessingRealTimeV2 para achatar os dados e calcular as métricas. Por fim, ela retorna uma lista com todos os dados processados, "
"prontos para serem utilizados em uma análise mais detalhada."