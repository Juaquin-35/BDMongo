import os
from bson.objectid import ObjectId
from pymongo.errors import WriteError, PyMongoError
from database import conectar_db

# Inicializar la conexión a la base de datos
db = conectar_db()
coleccion_productos = db["productos"]

def agregar_producto(producto_data):
    """[CREATE] Inserta un videojuego validando el esquema."""
    try:
        resultado = coleccion_productos.insert_one(producto_data)
        print(f"\n✅ [CREATE] Producto insertado con ID: {resultado.inserted_id}")
        return resultado.inserted_id
    except WriteError as we:
        print(f"\n❌ [Error de Validación]: El documento viola las reglas del $jsonSchema de la BD.")
        print(f"Detalles: {we.details.get('errmsg', 'Datos no permitidos (ej: precio negativo o formato incorrecto).')}")
    except PyMongoError as e:
        print(f"\n❌ [Error de Inserción]: {e}")
    return None

def buscar_por_plataforma(plataforma):
    """[READ] Consulta productos filtrando por su plataforma."""
    try:
        juegos = list(coleccion_productos.find({"plataforma": plataforma}))
        print(f"\n🔍 [READ] Encontrados {len(juegos)} juegos para '{plataforma}':")
        if not juegos:
            print("   No hay videojuegos registrados para esta plataforma.")
        for j in juegos:
            print(f" - ID: {j['_id']} | {j['nombre']} | Precio: ${j['precio']} | Stock Actual: {j['stock']}")
        return juegos
    except PyMongoError as e:
        print(f"\n❌ [Error de Lectura]: {e}")

def registrar_venta(id_producto, cantidad_vendida):
    """
    [UPDATE] Registra una venta restando la cantidad de stock especificada.
    Utiliza el operador atómico $inc con un valor negativo.
    """
    try:
        # Verificar primero si el producto existe y si tiene stock suficiente
        producto = coleccion_productos.find_one({"_id": ObjectId(id_producto)})
        
        if not producto:
            print("\n⚠️ Error: No se encontró ningún videojuego con el ID proporcionado.")
            return

        stock_disponible = producto.get("stock", 0)
        if stock_disponible < cantidad_vendida:
            print(f"\n❌ Venta Rechazada: Stock insuficiente. Stock actual: {stock_disponible}, solicitado: {cantidad_vendida}")
            return

        # Aplicar la resta atómica de stock
        resultado = coleccion_productos.update_one(
            {"_id": ObjectId(id_producto)},
            {"$inc": {"stock": -cantidad_vendida}}
        )
        
        print(f"\n🔄 [UPDATE] Venta registrada con éxito. Stock descontado: -{cantidad_vendida}")
        # Mostrar el nuevo estado del producto
        prod_actualizado = coleccion_productos.find_one({"_id": ObjectId(id_producto)})
        print(f"   Producto: {prod_actualizado['nombre']} | Nuevo Stock: {prod_actualizado['stock']}")

    except Exception as e:
        print(f"\n❌ [Error de Transacción/Actualización]: {e}")

def eliminar_producto(id_producto):
    """[DELETE] Elimina un registro permanentemente de la base de datos."""
    try:
        resultado = coleccion_productos.delete_one({"_id": ObjectId(id_producto)})
        if resultado.deleted_count > 0:
            print(f"\n🗑️ [DELETE] Producto eliminado correctamente de la base de datos.")
        else:
            print("\n⚠️ No se encontró ningún producto con ese ID para eliminar.")
    except Exception as e:
        print(f"\n❌ [Error al Eliminar]: {e}")

# ==========================================
# MENÚ INTERACTIVO COMPLETO POR CONSOLA
# ==========================================
def mostrar_menu():
    while True:
        print("\n==========================================")
        print("      SISTEMA DE INVENTARIO GAMEHUB       ")
        print("==========================================")
        print("1. Insertar un Nuevo Videojuego (Por teclado)")
        print("2. Buscar Videojuegos por Plataforma")
        print("3. Registrar Venta (Descontar Stock dinámicamente)")
        print("4. Eliminar un Videojuego por ID")
        print("5. Salir")
        
        opcion = input("\nSeleccione una opción (1-5): ")
        
        if opcion == "1":
            print("\n--- INGRESO DE NUEVO VIDEOJUEGO ---")
            try:
                nombre = input("Nombre del videojuego: ")
                precio = float(input("Precio (ej: 49.99): "))
                stock = int(input("Stock inicial disponible: "))
                plataforma = input("Plataforma (ej: Xbox Series X, Nintendo Switch, PC): ")
                genero = input("Género del juego: ")
                desarrollador = input("Desarrollador / Empresa: ")
                
                # Estructurar el JSON dinámico respetando el subdocumento obligatorio 'detalles'
                juego_dinamico = {
                    "nombre": nombre,
                    "precio": precio,
                    "stock": stock,
                    "plataforma": plataforma,
                    "detalles": {
                        "genero": genero,
                        "desarrollador": desarrollador
                    }
                }
                agregar_producto(juego_dinamico)
            except ValueError:
                print("\n❌ Error de tipeo: El precio debe ser un número decimal y el stock un número entero.")
            
        elif opcion == "2":
            print("\n--- BUSQUEDA POR PLATAFORMA ---")
            plat = input("Ingrese la plataforma que desea consultar: ")
            buscar_por_plataforma(plat)
            
        elif opcion == "3":
            print("\n--- REGISTRAR VENTA DE PRODUCTO ---")
            id_prod = input("Ingrese el ID (ObjectId) del videojuego vendido: ")
            if len(id_prod) != 24:
                print("❌ El ID de MongoDB debe tener exactamente 24 caracteres hexadecimales.")
                continue
            try:
                cant = int(input("¿Cuántas unidades se compraron?: "))
                if cant <= 0:
                    print("❌ La cantidad vendida debe ser mayor a cero.")
                    continue
                registrar_venta(id_prod, cant)
            except ValueError:
                print("❌ Ingrese un valor numérico entero para la cantidad.")
                
        elif opcion == "4":
            print("\n--- ELIMINAR VIDEOJUEGO ---")
            id_prod = input("Ingrese el ID (ObjectId) del producto a eliminar permanentemente: ")
            if len(id_prod) != 24:
                print("❌ ID inválido.")
                continue
            eliminar_producto(id_prod)
            
        elif opcion == "5":
            print("\nCerrando aplicación GameHub. ¡Estructura CRUD finalizada con éxito!")
            break
        else:
            print("\n⚠️ Opción no válida. Intente nuevamente (1-5).")

if __name__ == "__main__":
    mostrar_menu()