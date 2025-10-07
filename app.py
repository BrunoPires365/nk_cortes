from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'nkcortes_secret_key'

def init_db():
    if not os.path.exists('nkcortes.db'):
        conn = sqlite3.connect('nkcortes.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE clientes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nome TEXT,
                        senha TEXT,
                        contato TEXT,
                        email TEXT
                    )''')
        c.execute('''CREATE TABLE agendamentos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        cliente_id INTEGER,
                        data TEXT,
                        horario TEXT,
                        profissional TEXT,
                        FOREIGN KEY (cliente_id) REFERENCES clientes (id)
                    )''')
        c.execute('''CREATE TABLE produtos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nome TEXT,
                        preco REAL,
                        descricao TEXT
                    )''')
        produtos = [
            ("Corte Masculino", 40.0, "Corte clássico e moderno com acabamento personalizado"),
            ("Barba Completa", 35.0, "Aparar, alinhar e hidratar a barba"),
            ("Hidratação Capilar", 50.0, "Tratamento profundo para fios saudáveis e brilhantes"),
            ("Design de Sobrancelha", 25.0, "Design natural e simétrico"),
            ("Camuflagem de Fios Brancos", 60.0, "Cobertura discreta e natural dos fios brancos")
        ]
        c.executemany("INSERT INTO produtos (nome, preco, descricao) VALUES (?, ?, ?)", produtos)
        conn.commit()
        conn.close()

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome']
        senha = request.form['senha']
        contato = request.form['contato']
        email = request.form['email']
        conn = sqlite3.connect('nkcortes.db')
        c = conn.cursor()
        c.execute("INSERT INTO clientes (nome, senha, contato, email) VALUES (?, ?, ?, ?)", (nome, senha, contato, email))
        conn.commit()
        conn.close()
        flash('Cadastro realizado com sucesso!', 'success')
        return redirect(url_for('home'))
    return render_template('cadastro.html')

@app.route('/login', methods=['POST'])
def login():
    nome = request.form['nome']
    senha = request.form['senha']
    conn = sqlite3.connect('nkcortes.db')
    c = conn.cursor()
    c.execute("SELECT * FROM clientes WHERE nome=? AND senha=?", (nome, senha))
    user = c.fetchone()
    conn.close()
    if user:
        session['user_id'] = user[0]
        session['user_name'] = user[1]
        flash(f'Bem-vindo, {user[1]}!', 'success')
        return redirect(url_for('servicos'))
    else:
        flash('Usuário ou senha incorretos.', 'error')
        return redirect(url_for('home'))

@app.route('/servicos')
def servicos():
    return render_template('servicos.html')

@app.route('/agendamento', methods=['GET', 'POST'])
def agendamento():
    if 'user_id' not in session:
        flash('Faça login para agendar um horário.', 'warning')
        return redirect(url_for('home'))
    if request.method == 'POST':
        data = request.form['data']
        horario = request.form['horario']
        profissional = request.form['profissional']
        conn = sqlite3.connect('nkcortes.db')
        c = conn.cursor()
        c.execute("INSERT INTO agendamentos (cliente_id, data, horario, profissional) VALUES (?, ?, ?, ?)", (session['user_id'], data, horario, profissional))
        conn.commit()
        conn.close()
        flash('Agendamento realizado com sucesso!', 'success')
        return redirect(url_for('servicos'))
    return render_template('agendamento.html')

@app.route('/produtos')
def produtos():
    conn = sqlite3.connect('nkcortes.db')
    c = conn.cursor()
    c.execute("SELECT * FROM produtos")
    produtos = c.fetchall()
    conn.close()
    return render_template('produtos.html', produtos=produtos)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logout realizado com sucesso.', 'info')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
