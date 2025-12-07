from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required

app = Flask(__name__)

# Configuración
app.config["JWT_SECRET_KEY"] = "super-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
jwt = JWTManager(app)

# Modelo Usuario
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    correo = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# Modelo Producto
class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    precio = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    imagen_url = db.Column(db.String(255), nullable=True)

# Crear base de datos (si no existe)
with app.app_context():
    db.create_all()

# ----------- REGISTRO -----------
@app.post("/register")
def register():
    data = request.json
    nuevo_usuario = Usuario(
        correo=data["correo"],
        password=data["password"]
    )
    db.session.add(nuevo_usuario)
    db.session.commit()
    return jsonify({"msg": "Usuario registrado exitosamente"}), 201

# ----------- LOGIN -----------
@app.post("/login")
def login():
    data = request.json
    user = Usuario.query.filter_by(correo=data["correo"]).first()

    if not user or user.password != data["password"]:
        return jsonify({"msg": "Credenciales incorrectas"}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({ "token": token })

# ----------- RUTA PROTEGIDA -----------
@app.get("/protegido")
@jwt_required()
def protegido():
    return jsonify({ "msg": "Acceso permitido con token JWT" })

# ----------- CRUD PRODUCTOS -----------
# Crear producto
@app.post("/productos")
def crear_producto():
    data = request.json
    nuevo = Producto(
        nombre=data["nombre"],
        descripcion=data["descripcion"],
        precio=data["precio"],
        stock=data["stock"],
        imagen_url=data.get("imagen_url")
    )
    db.session.add(nuevo)
    db.session.commit()
    return jsonify({"msg": "Producto creado"}), 201


# Listar todos los productos
@app.get("/productos")
def listar_productos():
    productos = Producto.query.all()
    resultado = []
    for p in productos:
        resultado.append({
            "id": p.id,
            "nombre": p.nombre,
            "descripcion": p.descripcion,
            "precio": p.precio,
            "stock": p.stock,
            "imagen_url": p.imagen_url
        })
    return jsonify(resultado)


# Obtener un producto por ID
@app.get("/productos/<int:id>")
def obtener_producto(id):
    p = Producto.query.get_or_404(id)
    return jsonify({
        "id": p.id,
        "nombre": p.nombre,
        "descripcion": p.descripcion,
        "precio": p.precio,
        "stock": p.stock,
        "imagen_url": p.imagen_url
    })


# Actualizar producto
@app.put("/productos/<int:id>")
def actualizar_producto(id):
    p = Producto.query.get_or_404(id)
    data = request.json

    p.nombre = data.get("nombre", p.nombre)
    p.descripcion = data.get("descripcion", p.descripcion)
    p.precio = data.get("precio", p.precio)
    p.stock = data.get("stock", p.stock)
    p.imagen_url = data.get("imagen_url", p.imagen_url)

    db.session.commit()
    return jsonify({"msg": "Producto actualizado"})


# Eliminar producto
@app.delete("/productos/<int:id>")
def eliminar_producto(id):
    p = Producto.query.get_or_404(id)
    db.session.delete(p)
    db.session.commit()
    return jsonify({"msg": "Producto eliminado"})

if __name__ == "__main__":
    app.run(debug=True)