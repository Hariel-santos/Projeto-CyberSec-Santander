"""
teste_sqli.py - Prova automática de que o SQL Injection existia e foi mitigado.

Roda o mesmo payload de ataque contra as duas versões do login, num banco
SQLite em memória (nada sai da sua máquina).

Uso (dentro da pasta lab/):
    python teste_sqli.py
"""

import app
import app_vulneravel

PAYLOAD = "' OR '1'='1' --"

CASOS = [
    ("login legítimo", "admin", "S3nh@Forte!", True),
    ("senha errada", "admin", "errada", False),
    ("SQL Injection no usuário", PAYLOAD, "qualquer", False),
]


def testar(modulo, nome: str) -> bool:
    print(f"\n=== {nome} ===")
    conn = modulo.criar_banco()
    tudo_ok = True
    for descricao, usuario, senha, esperado in CASOS:
        obtido = modulo.login(conn, usuario, senha)
        ok = obtido == esperado
        tudo_ok &= ok
        status = "OK " if ok else "FALHA"
        print(f"[{status}] {descricao:<26} -> login={obtido} (esperado={esperado})")
    return tudo_ok


if __name__ == "__main__":
    vulneravel_ok = testar(app_vulneravel, "app_vulneravel.py (antes)")
    corrigido_ok = testar(app, "app.py (depois)")

    print("\n=== Resultado ===")
    print("Versão vulnerável:", "passou (inesperado)" if vulneravel_ok else "VULNERÁVEL - o payload burlou o login")
    print("Versão corrigida: ", "MITIGADO - payload bloqueado" if corrigido_ok else "ainda vulnerável")
