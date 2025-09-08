from flask import render_template, request, jsonify
from main import app
import json

@app.route('/', methods= ["GET"])
def main():
    return render_template('login.html')


@app.route('/login', methods=["POST"])
def login():
    data = request.get_json()
    
    matricula = data.get("matricula")
    senha = data.get("senha")

    with open('usuario.json', 'r') as f:
        usuarios = json.load(f)
        for user in usuarios:
            if user['matricula'] == matricula and user['senha'] == senha:
                if(user['acesso'] == 'admin'):
                    return jsonify({"message":"Login realizado com sucesso!", "redirect": "/admin"})
                return jsonify({"message":"Login realizado com sucesso!", "redirect": "/comum"})
            
        return jsonify({"message":"Usuario ou senha inválidos!"}), 401
    

@app.route("/comum", methods=['GET'])
def comum():
    with open('usuario.json') as f:
        usuarios = json.load(f)
        return render_template('comum.html', usuarios =  usuarios)

@app.route("/admin", methods=["GET"])
def admin():
    return render_template("admin.html")

@app.route("/admin/cadastrar", methods = ['GET'])
def admin_cadastrar():
    return render_template("admin-cadastrar.html")

@app.route("/admin/usuarios", methods = ['GET'])
def admin_usuarios():
    with open('usuario.json') as f:
        usuarios = json.load(f)

    return render_template("admin-listar.html", usuarios = usuarios)


@app.route("/admin/criar-usuario", methods = ['POST'])
def cadastrar_usuarios():
    data = request.get_json()
    nome = data.get('nome')
    matricula = data.get('matricula')
    senha = data.get('senha') 
    acesso = data.get('acesso')

    with open('usuario.json', 'r+') as f:
        usarios = json.load(f)
        
        for user in usarios:
            if user['matricula'] == matricula:
                return jsonify({"message":"Matricula já cadastrada!"}), 409
        
        novo_usuario = {"nome": nome, "matricula": matricula, "senha": senha, "acesso":acesso}
        usarios.append(novo_usuario)

        f.seek(0)
        json.dump(usarios, f, indent=4)
    return jsonify({"message":"Usuario cadastrado com sucesso!"}), 201
