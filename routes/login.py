

from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash
from utils.db import mysql



login = Blueprint('login', __name__)


@login.route('/registro', methods = ['POST'])
def nuevo_usuario():
    data = request.get_json()
    user_name = data.get('username')
    password = data.get('password')
    full_name = data.get('fullname')

    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO users (username, passwordu, fullname) VALUES (%s,%s,%s)", (user_name, generate_password_hash(password), full_name))
    mysql.connection.commit()
    cur.close()
    return jsonify({"message" : "Usuario agregado correctamente"})



@login.route("/loginSession", methods = ['GET', 'POST'])
def loginSession():
    
    data = request.get_json()
    user_name = data.get('username')
    password = data.get('password')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE username = %s", (user_name,))
    user = cur.fetchone()
    cur.close()

    if user is None:
        return jsonify({"message":"Usuario incorrecto"})
    elif not check_password_hash(user[1], password):
        return jsonify({"message":"Contraseña incorrecta"})
    
    session.clear()
    session['username'] = user_name
        
    return jsonify({"message":"Usuario logueado"})
 