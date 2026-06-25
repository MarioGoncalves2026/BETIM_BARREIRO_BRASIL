import pymongo
# biblioteca utilizada para interagir com o mongoDB

# foi criada uma função para conectar ao MongoDB de produção:
def connect_to_mongodb():
    """
    Function that connects to production mongoDB.
    Returns pymongo database object
    """
    mongo_url = 'mongodb://Martim_Gallo:FgpVQK1vC3Y22TOGB4VcEBT1@localhost:27018'

    # configurações de acessos
    client = pymongo.MongoClient(mongo_url,
                                 serverSelectionTimeoutMS=60000,
                                 connectTimeoutMS=60000,
                                 tls=True,  # Ativar o uso do TLS
                                 tlsAllowInvalidCertificates=True,  # Permitir certificados inválidos
                                 tlsAllowInvalidHostnames=True,  # Permitir hostnames inválidos
                                 retryWrites=False,
                                 directConnection=True)


    db = client["EmsDb"]
    # Conexão à base de dados MongoDB EmsDb

    return db


