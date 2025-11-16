from flask import Blueprint, jsonify, request, g
from routes.login import login_requerido
from utils.db import mysql


contactos = Blueprint('contactos', __name__)


@contactos.route("/", methods = ['GET'])
@login_requerido
def index():
    username = g.user['username']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM contactos WHERE username  = %s", (username, ))
    data = cur.fetchall()
    cur.close()

    contactos = []
    for contacto in data:
        contactos.append({
            "namecontact":contacto[1],
            "numbercontact":contacto[2],
        })
    return jsonify({
        'success':True,
        'contactos': contactos
    })




# Crear un nuevo contacto
@contactos.route("/", methods=['POST'])
@login_requerido
def crear_contacto():
    username = g.user['username']

    data = request.get_json()
    name = data.get("namecontact", "").strip()
    number = data.get("numbercontact", "").strip()
    
    if not name or not number:
        return jsonify({"error": "Faltan datos"}), 400

    try:
        cur = mysql.connection.cursor()
        
        # Verificar si ya existe un contacto con ese nombre para este usuario
        cur.execute(
            "SELECT id FROM contactos WHERE username = %s AND namecontact = %s",
            (username, name)
        )
        if cur.fetchone():
            cur.close()
            return jsonify({"error": "Ya existe un contacto con ese nombre"}), 409
        
        cur.execute(
            "INSERT INTO contactos (username, namecontact, numbercontact) VALUES (%s, %s, %s)",
            (username, name, number)
        )
        mysql.connection.commit()
        contact_id = cur.lastrowid
        cur.close()
        return jsonify({
            "success":True,
            "results": "Contacto creado",
            "id":id
        }),201
    except Exception as e:
        mysql.connection.rollback()
        return jsonify({"error": "Error al crear contacto"}), 500




# Actualizar un contacto existente
@contactos.route("/<int:id_contact>", methods=['PUT'])
@login_requerido
def actualizar_contacto(id_contact):
    username = g.user['username']

    data = request.get_json()
    name = data.get("namecontact", "").strip() if data.get("namecontact") else None
    number = data.get("numbercontact", "").strip() if data.get("numbercontact") else None
    
    if not name and not number:
        return jsonify({"error": "Debe proporcionar al menos un campo para actualizar"}), 400

    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM contactos WHERE id = %s AND username = %s", (id_contact, username))
        contacto = cur.fetchone()
        
        if not contacto:
            cur.close()
            return jsonify({"error": "Contacto no encontrado"}), 404

        # Construir query dinámica para actualizar solo los campos proporcionados
        campos_actualizar = []
        valores = []
        
        if name:
            campos_actualizar.append("namecontact = %s")
            valores.append(name)
        if number:
            campos_actualizar.append("numbercontact = %s")
            valores.append(number)
        
        valores.append(id_contact)
        
        query = f"UPDATE contactos SET {', '.join(campos_actualizar)} WHERE id = %s"
        cur.execute(query, tuple(valores))
        mysql.connection.commit()
        cur.close()

        return jsonify({
            "success":True,
            "results":"Contacto actualizado"
        })
    except Exception as e:
        mysql.connection.rollback()
        return jsonify({"error": "Error al actualizar contacto"}), 500





# Borrar un contacto
@contactos.route("/<int:id_contact>", methods=['DELETE'])
@login_requerido
def borrar_contacto(id_contact):
    username = g.user['username']

    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM contactos WHERE id = %s AND username = %s", (id_contact, username))
        contacto = cur.fetchone()
        
        if not contacto:
            cur.close()
            return jsonify({"error": "Contacto no encontrado"}), 404

        cur.execute("DELETE FROM contactos WHERE id = %s AND username = %s", (id_contact, username))
        mysql.connection.commit()
        cur.close()

        return jsonify({
            "success":True,
            "results": "Contacto eliminado"
        })
        
    except Exception as e:
        mysql.connection.rollback()
        return jsonify({
            "success":False,
            "result":"Error al eliminar contacto"
        }), 500