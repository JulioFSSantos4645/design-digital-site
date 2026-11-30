import os
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
import pymysql

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "chave-atividade4-segura")


def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


@app.route("/")
@app.route("/index.html")
def index():
    return render_template("index.html")


@app.route("/quemsomos")
@app.route("/quemsomos.html")
def quemsomos():
    return render_template("quemsomos.html")


@app.route("/contatos")
@app.route("/contatos.html")
def contatos():
    return render_template("contatos.html")


@app.route("/cadastro", methods=["GET", "POST"])
@app.route("/cadastro.html", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome_jogador = request.form.get("nome_jogador", "").strip()
        sistema_rpg = request.form.get("sistema_rpg", "").strip()
        disponibilidade = request.form.get("disponibilidade", "").strip()

        if not nome_jogador or not sistema_rpg or not disponibilidade:
            flash("Preencha todos os campos do cadastro.", "error")
            return render_template("cadastro.html")

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO cadastros_rpg (nome_jogador, sistema_rpg, disponibilidade)
                    VALUES (%s, %s, %s)
                """
                cursor.execute(sql, (nome_jogador, sistema_rpg, disponibilidade))
            conn.commit()
            flash("Cadastro salvo com sucesso!", "success")
            return redirect(url_for("listar"))
        finally:
            if conn:
                conn.close()

    return render_template("cadastro.html")


@app.route("/listar")
@app.route("/listar.html")
def listar():
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, nome_jogador, sistema_rpg, disponibilidade, criado_em FROM cadastros_rpg ORDER BY id DESC"
            )
            registros = cursor.fetchall()
        return render_template("listar.html", registros=registros)
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
