

from flask import Blueprint, jsonify, request, session, g
from werkzeug.security import check_password_hash, generate_password_hash
from utils.db import mysql
from functools import wraps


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
    return jsonify(message = "success", detalle = "Usuario agregado correctamente")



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
        return jsonify(message="error", detalle="Usuario incorrecto")
    elif not check_password_hash(user[1], password):
        return jsonify(message = "error", detalle = "Contraseña incorrecta")
    
    session.clear()
    session['username'] = user_name
        
    return jsonify(message = "success", detalle = "Usuario logeado")
 

@login.before_app_request
def usuario_registrado():
    user_name = session.get('username')
    if not user_name:
        g.user = None
        return
    
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE username = %s", (user_name, ))
    g.user = cur.fetchone()
    cur.close()
    



@login.route("/cerrar_sesion")
def cerrar_sesion():
    session.clear()
    return jsonify(message = "success", detalle = "Sesion cerrada")
    

def login_requerido(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return jsonify({"error": "No autenticado"}), 401
        return view(**kwargs)
    return wrapped_view