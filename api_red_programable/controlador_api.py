from flask import Flask, request, jsonify
import sqlite3
import secrets
from datetime import datetime

app = Flask(__name__)

DB_NAME = "controlador.db"
TOKEN_ACTUAL = None


def crear_bd():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        fecha_creacion TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


def validar_token():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return False

    token = auth_header.replace("Bearer ", "")
    return token == TOKEN_ACTUAL


@app.route("/")
def inicio():
    return jsonify({
        "mensaje": "API simulada de controladora de red DRY7122",
        "estado": "activo"
    })


@app.route("/api/v1/token", methods=["GET"])
def obtener_token():
    global TOKEN_ACTUAL
    TOKEN_ACTUAL = secrets.token_hex(16)

    return jsonify({
        "mensaje": "Token generado correctamente",
        "token": TOKEN_ACTUAL
    })


@app.route("/api/v1/red-fisica", methods=["GET"])
def red_fisica():
    if not validar_token():
        return jsonify({
            "error": "Token inválido o no enviado"
        }), 401

    return jsonify({
        "controladora": "DRY7122-SDN",
        "sitio": "Laboratorio DEVASC",
        "red_fisica": {
            "routers": [
                {"hostname": "R1", "modelo": "Cisco ISR", "estado": "activo"},
                {"hostname": "R2", "modelo": "Cisco ISR", "estado": "activo"}
            ],
            "switches": [
                {"hostname": "SW1", "modelo": "Cisco Catalyst", "estado": "activo"},
                {"hostname": "SW2", "modelo": "Cisco Catalyst", "estado": "activo"}
            ],
            "segmentos": [
                {"nombre": "Administracion", "vlan": 10, "red": "192.168.10.0/24"},
                {"nombre": "Usuarios", "vlan": 20, "red": "192.168.20.0/24"},
                {"nombre": "Servidores", "vlan": 30, "red": "192.168.30.0/24"}
            ]
        }
    })


@app.route("/api/v1/usuarios", methods=["POST"])
def crear_usuario():
    if not validar_token():
        return jsonify({
            "error": "Token inválido o no enviado"
        }), 401

    data = request.get_json()

    if not data or "username" not in data or "password" not in data:
        return jsonify({
            "error": "Debe enviar username y password"
        }), 400

    username = data["username"]
    password = data["password"]
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO usuarios (username, password, fecha_creacion)
        VALUES (?, ?, ?)
        """, (username, password, fecha))

        conn.commit()
        conn.close()

        return jsonify({
            "mensaje": "Usuario creado correctamente",
            "username": username,
            "password": password,
            "dashboard": "Acceso habilitado al dashboard de la controladora"
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "El usuario ya existe"
        }), 409


@app.route("/api/v1/login", methods=["POST"])
def login():
    data = request.get_json()

    if not data or "username" not in data or "password" not in data:
        return jsonify({
            "error": "Debe enviar username y password"
        }), 400

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT username FROM usuarios
    WHERE username = ? AND password = ?
    """, (data["username"], data["password"]))

    usuario = cursor.fetchone()
    conn.close()

    if usuario:
        return jsonify({
            "mensaje": "Login exitoso",
            "dashboard": "Bienvenido al dashboard de la controladora SDN",
            "usuario": data["username"]
        })

    return jsonify({
        "error": "Credenciales inválidas"
    }), 401


@app.route("/api/v1/usuarios", methods=["GET"])
def listar_usuarios():
    if not validar_token():
        return jsonify({
            "error": "Token inválido o no enviado"
        }), 401

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, username, password, fecha_creacion FROM usuarios")
    usuarios = cursor.fetchall()
    conn.close()

    resultado = []

    for usuario in usuarios:
        resultado.append({
            "id": usuario[0],
            "username": usuario[1],
            "password": usuario[2],
            "fecha_creacion": usuario[3]
        })

    return jsonify(resultado)


if __name__ == "__main__":
    crear_bd()
    app.run(host="0.0.0.0", port=5000, debug=True)
