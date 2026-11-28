"""
Prática: Autenticação Multifator (MFA) com Microsoft Authenticator
Senha (algo que o usuário SABE) + código TOTP (algo que o usuário TEM: o celular).

Inclui os desafios extras:
  - tempo restante do código (validação de tempo)
  - "banco de usuários" em JSON (o segredo persiste entre execuções)
"""
import getpass
import json
import os
import time

import pyotp
import qrcode

ARQUIVO_BANCO = "usuarios.json"
USUARIO = "aluno@teste.com"
EMISSOR = "PraticaMFA-Microsoft"
SENHA_CORRETA = "senha123"  # apenas para demo; em produção use hash (Argon2/bcrypt)


# ---------- "Banco" de usuários em JSON ----------
def carregar_banco():
    if os.path.exists(ARQUIVO_BANCO):
        with open(ARQUIVO_BANCO, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def salvar_banco(banco):
    with open(ARQUIVO_BANCO, "w", encoding="utf-8") as f:
        json.dump(banco, f, indent=2, ensure_ascii=False)


def obter_ou_criar_segredo(usuario):
    """Retorna (segredo, novo). Reaproveita o segredo já cadastrado no JSON."""
    banco = carregar_banco()
    if usuario in banco:
        return banco[usuario]["secret"], False
    segredo = pyotp.random_base32()
    banco[usuario] = {"secret": segredo, "emissor": EMISSOR}
    salvar_banco(banco)
    return segredo, True


# ---------- QR Code ----------
def gerar_qrcode(segredo, usuario=USUARIO, arquivo="qrcode_microsoft.png"):
    uri = pyotp.totp.TOTP(segredo).provisioning_uri(name=usuario, issuer_name=EMISSOR)
    qrcode.make(uri).save(arquivo)
    return uri


# ---------- Verificação ----------
def segundos_restantes(totp):
    return int(totp.interval - time.time() % totp.interval)


def verificar_login(senha, codigo, segredo, valid_window=0):
    """Retorna (ok, mensagem)."""
    if senha != SENHA_CORRETA:
        return False, "❌ Senha incorreta. Acesso negado."
    if not pyotp.TOTP(segredo).verify(codigo, valid_window=valid_window):
        return False, "❌ Código incorreto ou expirado. Acesso negado."
    return True, "✅ Acesso permitido! MFA com Microsoft Authenticator bem-sucedido."


def main():
    segredo, novo = obter_ou_criar_segredo(USUARIO)
    print("🔑 Chave secreta do usuário (backup):", segredo)
    uri = gerar_qrcode(segredo)
    print("🔗 URI otpauth:", uri)
    print("📱 QR Code gerado! Escaneie 'qrcode_microsoft.png' no Microsoft Authenticator.")
    if novo:
        print("   (usuário novo cadastrado em", ARQUIVO_BANCO + ")")

    totp = pyotp.TOTP(segredo)
    print(f"⏱️  O código atual expira em {segundos_restantes(totp)}s")

    senha = getpass.getpass("🔒 Digite sua senha: ")
    if senha != SENHA_CORRETA:
        print("❌ Senha incorreta. Acesso negado.")
        return
    codigo = input("📲 Digite o código do Microsoft Authenticator: ").strip()
    ok, msg = verificar_login(senha, codigo, segredo)
    print(msg)


if __name__ == "__main__":
    main()
