# 🔐 Prática: Autenticação Multifator (MFA) com Microsoft Authenticator

Implementação de autenticação em dois fatores com **senha + código temporário (TOTP)**, usando o **Microsoft Authenticator** no celular.

## 🎯 Objetivo

Implementar e testar um processo de MFA combinando:

- **algo que o usuário sabe**: a senha;
- **algo que o usuário tem**: o celular com o app gerando códigos de 6 dígitos que mudam a cada 30 segundos (TOTP, RFC 6238).

## 🧰 Ferramentas

- Python 3
- [`pyotp`](https://pypi.org/project/pyotp/): geração e verificação de TOTP
- [`qrcode`](https://pypi.org/project/qrcode/): geração do QR Code
- Microsoft Authenticator (Android/iOS)

## 📁 Arquivos

| Arquivo | Descrição |
| --- | --- |
| `mfa_microsoft.py` | Script principal: gera o segredo, o QR Code e simula o login (senha + TOTP) |
| `testar_mfa.py` | Testes automáticos dos cenários de sucesso e falha (simula o app com `pyotp`) |
| `prints/` | Capturas de tela dos testes |

## ▶️ Como rodar (Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pyotp "qrcode[pil]"

python mfa_microsoft.py
```

1. O script mostra a chave secreta e cria o arquivo `qrcode_microsoft.png`.
2. No celular: **Microsoft Authenticator → + → Outra conta → escanear o QR Code** (`xdg-open qrcode_microsoft.png` para abrir a imagem).
3. Digite a senha de demonstração: `senha123`.
4. Digite o código de 6 dígitos mostrado no app.

Para rodar os testes automáticos (não precisa de celular):

```bash
python testar_mfa.py
```

## ✅ Resultados esperados

| Situação | Resultado |
| --- | --- |
| Senha e código corretos | ✅ Acesso permitido |
| Senha errada | ❌ Acesso negado |
| Código expirado ou incorreto | ❌ Acesso negado |

## 📸 Capturas de tela

> Coloque as imagens na pasta `prints/` e ajuste os nomes abaixo.

| QR Code | App com o código | Acesso permitido |
| --- | --- | --- |
| ![QR](prints/qrcode.png) | ![App](prints/app.png) | ![OK](prints/acesso_permitido.png) |

| Senha errada | Código errado |
| --- | --- |
| ![Senha](prints/senha_errada.png) | ![Código](prints/codigo_errado.png) |

## 💡 Desafios extras implementados

- ⏱️ **Validação de tempo:** exibe quantos segundos faltam para o código expirar.
- 🧑‍💻 **Banco de usuários em JSON:** o segredo fica salvo em `usuarios.json`, então o mesmo QR Code continua válido entre execuções.
- 🔒 **`getpass`:** a senha não aparece na tela ao ser digitada.

## 🛡️ Segurança

- `usuarios.json` e `qrcode_microsoft.png` contêm o segredo do autenticador e **não** são versionados (ver `.gitignore`).
- A senha fixa `senha123` é apenas para demonstração. Em produção, use hash forte (Argon2/bcrypt), HTTPS, limite de tentativas, códigos de recuperação e armazenamento criptografado do segredo.
- O TOTP depende do relógio: se o horário do computador ou do celular estiver errado, a verificação falha.

## 🧾 Conclusão

O MFA reduz o risco de acesso indevido mesmo quando a senha vaza, porque o atacante também precisaria do segundo fator (o dispositivo do usuário). É amplamente usado em serviços corporativos, bancos e provedores de e-mail e nuvem.
