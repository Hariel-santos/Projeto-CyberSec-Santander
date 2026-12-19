"""Autenticação com consulta parametrizada e senhas armazenadas como hash.

Use hash_senha() ao criar ou atualizar usuários. A coluna password deve guardar
o valor retornado por essa função, nunca a senha em texto puro.
"""

import hashlib
import hmac
import logging
import os
import sqlite3
from contextlib import closing

CAMINHO_BANCO = os.environ.get("BANCO_DADOS", "banco_de_dados.db")

TAMANHO_SAL = 16
TAMANHO_CHAVE = 32
N_SCRYPT = 2**16
R_SCRYPT = 8
P_SCRYPT = 1
N_MIN_SCRYPT = 2**14
N_MAX_SCRYPT = 2**17
R_MAX_SCRYPT = 8
P_MAX_SCRYPT = 4
MAXMEM_SCRYPT = 256 * 1024 * 1024
LIMITE_USUARIO = 150
LIMITE_SENHA = 1024

_LOGGER = logging.getLogger(__name__)


def hash_senha(senha):
    """Cria um hash scrypt para substituir a senha em texto puro no banco."""
    if not isinstance(senha, str):
        raise TypeError("senha deve ser uma string")

    sal = os.urandom(TAMANHO_SAL)
    chave = hashlib.scrypt(
        senha.encode("utf-8"),
        salt=sal,
        n=N_SCRYPT,
        r=R_SCRYPT,
        p=P_SCRYPT,
        dklen=TAMANHO_CHAVE,
        maxmem=MAXMEM_SCRYPT,
    )
    return f"scrypt${N_SCRYPT}${R_SCRYPT}${P_SCRYPT}${sal.hex()}${chave.hex()}"


def _verificar_senha(senha, hash_armazenado):
    """Retorna (autenticado, precisa_rehash)."""
    try:
        algoritmo, n_texto, r_texto, p_texto, sal_hex, hash_hex = hash_armazenado.split("$")
        if algoritmo != "scrypt":
            return False, False

        n, r, p = int(n_texto), int(r_texto), int(p_texto)
        if (
            n < N_MIN_SCRYPT
            or n > N_MAX_SCRYPT
            or (n & (n - 1)) != 0
            or r < 1
            or r > R_MAX_SCRYPT
            or p < 1
            or p > P_MAX_SCRYPT
            or 128 * n * r > MAXMEM_SCRYPT
            or len(sal_hex) != TAMANHO_SAL * 2
        ):
            return False, False

        sal = bytes.fromhex(sal_hex)
        hash_esperado = bytes.fromhex(hash_hex)
    except (AttributeError, TypeError, ValueError):
        return False, False

    if len(hash_esperado) != TAMANHO_CHAVE:
        return False, False

    try:
        chave_calculada = hashlib.scrypt(
            senha.encode("utf-8"),
            salt=sal,
            n=n,
            r=r,
            p=p,
            dklen=TAMANHO_CHAVE,
            maxmem=MAXMEM_SCRYPT,
        )
    except (ValueError, MemoryError):
        return False, False

    autenticado = hmac.compare_digest(chave_calculada, hash_esperado)
    precisa_rehash = (n, r, p) != (N_SCRYPT, R_SCRYPT, P_SCRYPT)
    return autenticado, precisa_rehash


def _atualizar_hash(usuario, senha):
    """Re-hash após login quando o hash usa parâmetros mais antigos."""
    novo_hash = hash_senha(senha)
    try:
        with closing(sqlite3.connect(CAMINHO_BANCO, timeout=5)) as conexao:
            conexao.execute(
                "UPDATE usuarios SET password = :nova_senha WHERE username = :usuario",
                {"nova_senha": novo_hash, "usuario": usuario},
            )
            conexao.commit()
    except sqlite3.Error:
        _LOGGER.exception("Falha ao atualizar o hash de senha do usuário")


# Hash fictício: faz o tempo de resposta para usuário inexistente ser parecido
# com o de um usuário existente, reduzindo a enumeração de contas.
_HASH_USUARIO_INEXISTENTE = hash_senha(os.urandom(32).hex())


def fazer_login(usuario, senha):
    """Valida credenciais sem montar a query com entrada do usuário."""
    if not isinstance(usuario, str) or not isinstance(senha, str):
        return "Acesso Negado"
    if "\x00" in usuario or "\x00" in senha:
        return "Acesso Negado"
    if not usuario or len(usuario) > LIMITE_USUARIO or len(senha) > LIMITE_SENHA:
        return "Acesso Negado"

    try:
        with closing(sqlite3.connect(CAMINHO_BANCO, timeout=5)) as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT password FROM usuarios WHERE username = :usuario",
                {"usuario": usuario},
            )
            linha = cursor.fetchone()
    except sqlite3.Error:
        _LOGGER.exception("Falha ao consultar o banco de dados no login")
        return "Acesso Negado"

    if linha is None:
        _verificar_senha(senha, _HASH_USUARIO_INEXISTENTE)
        _LOGGER.warning("Login falhou: usuário inexistente")
        return "Acesso Negado"

    autenticado, precisa_rehash = _verificar_senha(senha, linha[0])
    if autenticado:
        if precisa_rehash:
            _atualizar_hash(usuario, senha)
        return "Acesso Permitido"

    _LOGGER.warning("Login falhou para o usuário %r", usuario)
    return "Acesso Negado"