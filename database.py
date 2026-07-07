import os
import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from dotenv import load_dotenv

# Cargar credenciales de forma segura desde el archivo .env
load_dotenv()
URI = os.getenv("MONGODB_URI")

def conectar_db():
    """
    Establece una conexión segura con MongoDB utilizando Connection Pooling.
    Retorna la instancia de la base de datos 'gamehub'.
    """
    try:
        # Configuración del cliente con Timeout para evitar cuelgues
        cliente = MongoClient(URI, serverSelectionTimeoutMS=5000, maxPoolSize=50)
        cliente.admin.command('ping') # Verificación activa de la conexión
        print("✅ Conexión segura establecida con MongoDB GameHub")
        return cliente["gamehub"]
    except ConnectionFailure as e:
        print(f"❌ Error Crítico: No se pudo conectar al DBMS. Detalles: {e}")
        sys.exit(1)