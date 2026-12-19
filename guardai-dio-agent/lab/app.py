"""
app.py - Login CORRIGIDO com consulta parametrizada (somente para laboratório).

A correção: a query usa placeholders (?) e os valores são enviados
separados do comando SQL. O banco trata a entrada sempre como DADO,
nunca como parte do comando, então ' OR '1'='1' -- vira só um texto
que não corresponde a nenhum usuário.

Observação: em um sistema real a senha nunca seria guardada em texto puro.
Use um hash lento com salt (bcrypt, scrypt ou Argon2). Aqui o foco é o SQL Injection.
"""

import sqlite3


def criar_banco() -> sqlite3.Connection:
    """Cria um banco em memória com um usuário de teste (dados fictícios)."""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE usuarios (id INTEGER PRIMARY KEY, usuario TEXT, senha TEXT)")
    conn.execute("INSERT INTO usuarios (usuario, senha) VALUES ('admin', 'S3nh@Forte!')")
    conn.commit()
    return conn


def login(conn: sqlite3.Connection, usuario: str, senha: str) -> bool:
    # ✅ SEGURO: consulta parametrizada, entrada nunca vira comando SQL
    query = "SELECT * FROM usuarios WHERE usuario = ? AND senha = ?"
    resultado = conn.execute(query, (usuario, senha)).fetchone()
    return resultado is not None


if __name__ == "__main__":
    conn = criar_banco()
    usuario = input("Usuário: ")
    senha = input("Senha: ")
    if login(conn, usuario, senha):
        print("✅ Login realizado!")
    else:
        print("❌ Usuário ou senha inválidos.")
