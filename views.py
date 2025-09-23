from flask import render_template, request, jsonify, redirect, url_for
from main import app


from flask_sqlalchemy import SQLAlchemy
import enum



app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///meuProjeto.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class NivelAcesso(enum.Enum):
    ADMIN = "admin"
    COMUM = "comum"



class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    matricula = db.Column(db.Integer, nullable=False, unique=True)
    senha = db.Column(db.String(30), nullable=False)  
    acesso = db.Column(db.Enum(NivelAcesso), nullable=False)



with app.app_context():
    db.create_all()

    if not Usuario.query.filter_by(matricula=21502).first():
        admin = Usuario(
            nome="Willian",
            matricula=21502,
            senha="1234",
            acesso=NivelAcesso.ADMIN
        )
        db.session.add(admin)
        db.session.commit()
        print("Usuário admin criado com sucesso!")


@app.route('/', methods=["GET"])
def main():
    return render_template('login.html')


@app.route('/login', methods=["POST"])
def login():
    data = request.get_json()
    
    matricula = data.get("matricula")
    senha = data.get("senha")

    user = Usuario.query.filter_by(matricula=matricula, senha=senha).first()

    if user:
        if user.acesso == NivelAcesso.ADMIN:
            return jsonify({"message": "Login realizado com sucesso!", "redirect": "/admin"})
        return jsonify({"message": "Login realizado com sucesso!", "redirect": "/comum"})

    return jsonify({"message": "Usuario ou senha inválidos!"}), 401
    

@app.route("/comum", methods=['GET'])
def comum():

    usuarios = Usuario.query.all()
    return render_template('comum.html', usuarios=usuarios)


@app.route("/admin", methods=["GET"])
def admin():
    return render_template("admin.html")


@app.route("/admin/cadastrar", methods=['GET'])
def admin_cadastrar():
    return render_template("admin-cadastrar.html")


@app.route("/admin/usuarios", methods=['GET'])
def admin_usuarios():
 
    usuarios = Usuario.query.all()

    return render_template("admin-listar.html", usuarios=usuarios)


@app.route("/admin/criar-usuario", methods=['POST'])
def cadastrar_usuarios():
    data = request.get_json()
    nome = data.get('nome')
    matricula = data.get('matricula')
    senha = data.get('senha')
    acesso = data.get('acesso')

  
    if Usuario.query.filter_by(matricula=matricula).first():
        return jsonify({"message": "Matricula já cadastrada!"}), 409

 
    novo_usuario = Usuario(
        nome=nome,
        matricula=matricula,
        senha=senha,
        acesso=NivelAcesso[acesso.upper()]  # converte string para Enum
    )
 
    db.session.add(novo_usuario)
    db.session.commit()

    return jsonify({"message": "Usuario cadastrado com sucesso!"}), 201


@app.route("/admin/usuarios/<int:matricula>", methods=['PUT'])
def editar_usuarios(matricula):
    
    usuario = Usuario.query.filter_by(matricula=matricula).first_or_404()

    data = request.get_json()

    usuario.nome = data.get('nome', usuario.nome)
    usuario.matricula = data.get('matricula', usuario.matricula)
    usuario.senha = data.get('senha', usuario.senha)

    if "acesso" in data:
        usuario.acesso = NivelAcesso[data["acesso"].upper()]

    db.session.commit()

    return jsonify({"message": "Usuário atualizado com sucesso!"}), 200

@app.route("/admin/usuarios/<int:matricula>", methods=['GET'])
def editar(matricula):
    
    usuario = Usuario.query.filter_by(matricula=matricula).first_or_404()

    return render_template('admin-editar.html', usuario = usuario)


@app.route("/admin/usuarios/<int:matricula>/delete", methods=['POST'])
def deletar_usuario(matricula):
    
    usuario = Usuario.query.filter_by(matricula = matricula).first_or_404()
    
    db.session.delete(usuario)
    db.session.commit()
    
    return redirect(url_for("admin_usuarios"))


