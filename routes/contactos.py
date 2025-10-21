from flask import Blueprint


contactos = Blueprint('contactos', __name__)

@contactos.route("/con")
def home():
    return "Contactos"
