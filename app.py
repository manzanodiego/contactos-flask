from flask import Flask
from routes.contactos import contactos
from routes.login import login
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "contactos1516"
mysql = MySQL(app)

# Configura los datos de conexión
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '1234'
app.config['MYSQL_DB'] = 'Contactos'

app.register_blueprint(login)
app.register_blueprint(contactos)




if __name__ == '__main__':
    app.run(debug=True, port=5000)
