"""
app_vulneravel.py - Login VULNERÁVEL a SQL Injection (somente para laboratório).

⚠️  NÃO use este código em produção. Ele existe para o GuardAI analisar.

A falha: a consulta SQL é montada concatenando o que a pessoa digitou.
Se o usuário digitar   ' OR '1'='1' --   no campo de usuário, a condição
do WHERE vira sempre verdadeira e o login passa sem senha.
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
    # ❌ VULNERÁVEL: entrada do usuário concatenada direto na query
    query = (
        "SELECT * FROM usuarios WHERE usuario = '" + usuario + "' "
        "AND senha = '" + senha + "'"
    )
    print(f"[debug] SQL executado: {query}")
    resultado = conn.execute(query).fetchone()
    return resultado is not None


if __name__ == "__main__":
    conn = criar_banco()
    usuario = input("Usuário: ")
    senha = input("Senha: ")
    if login(conn, usuario, senha):
        print("✅ Login realizado!")
    else:
        print("❌ Usuário ou senha inválidos.")
