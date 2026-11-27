#!/usr/bin/env python3
"""
Protege um HTML para publicação no GitHub Pages: criptografa a página inteira
(AES-256-GCM, chave derivada do token com PBKDF2-SHA256, 600.000 iterações)
e gera um index.html com tela de acesso. Só quem tem o token consegue abrir.

Uso:
  python3 proteger.py portal.html docs/index.html            -> gera um token novo
  python3 proteger.py portal.html docs/index.html --token XYZ -> usa o token informado
Requer: pip install cryptography
"""
import argparse, base64, json, os, secrets, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 600_000
ALFABETO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # sem 0/O/1/I/L para evitar confusão

def gerar_token():
    blocos = ["".join(secrets.choice(ALFABETO) for _ in range(5)) for _ in range(4)]
    return "GOV-" + "-".join(blocos)  # ~98 bits de entropia

def criptografar(html: bytes, token: str):
    salt, iv = os.urandom(16), os.urandom(12)
    chave = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(token.encode())
    ct = AESGCM(chave).encrypt(iv, html, None)
    b64 = lambda b: base64.b64encode(b).decode()
    return {"v": 1, "iter": ITER, "salt": b64(salt), "iv": b64(iv), "ct": b64(ct)}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="robots" content="noindex, nofollow" />
<title>Governança de Demandas — Acesso restrito</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600&display=swap" rel="stylesheet" />
<style>
  /* Identidade Viveo: turquesa #6EE1DC e turquesa escuro #0F4B55 */
  *{box-sizing:border-box;min-width:0}
  body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;font:16px/1.5 'BW Quinta Pro','Outfit',system-ui,sans-serif;color:#0F4B55;
       background:linear-gradient(160deg,#0F4B55 0%,#0A363D 55%,#062328 100%)}
  .card{width:100%;max-width:420px;background:#fff;border-radius:20px;padding:32px 28px;box-shadow:0 30px 60px -20px rgba(0,0,0,.45)}
  .mark{width:48px;height:48px;border-radius:14px;background:#6EE1DC;display:grid;place-items:center;margin-bottom:20px}
  h1{font-weight:300;font-size:26px;line-height:1.15;margin:0 0 6px}
  p{margin:0 0 22px;color:#4a6b70;font-size:15px}
  label{display:block;font-size:13px;font-weight:500;margin-bottom:6px}
  input[type=password],input[type=text]{width:100%;padding:13px 14px;font:16px 'Outfit',system-ui,sans-serif;letter-spacing:.04em;border:1.5px solid #A6EAE6;border-radius:12px;color:#0F4B55;outline:none}
  input:focus{border-color:#0F4B55;box-shadow:0 0 0 3px #D2F4F2}
  .row{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:12px 0 20px;font-size:13px;color:#4a6b70}
  .row label{display:inline-flex;align-items:center;gap:8px;margin:0;font-weight:400;cursor:pointer}
  .row input{width:18px;height:18px;accent-color:#0F4B55}
  button{width:100%;min-height:48px;border:0;border-radius:12px;background:#0F4B55;color:#fff;font:500 16px 'Outfit',system-ui,sans-serif;cursor:pointer}
  button:hover{background:#0A363D} button:disabled{opacity:.6;cursor:wait}
  button:focus-visible,input:focus-visible{outline:3px solid #6EE1DC;outline-offset:2px}
  .msg{min-height:22px;margin-top:14px;font-size:14px;color:#B8475F}
  .foot{margin-top:18px;padding-top:16px;border-top:1px solid #E8F9F8;font-size:12px;color:#6b8a8e}
  .toggle{background:none;border:0;color:#14858C;width:auto;min-height:auto;font-size:13px;padding:0;cursor:pointer}
  @media (prefers-reduced-motion:no-preference){.card{animation:in .35s ease-out}@keyframes in{from{opacity:0;transform:translateY(8px)}}}
</style>
</head>
<body>
<main class="card">
  <div class="mark" aria-hidden="true"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#0F4B55" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg></div>
  <h1>Governança de Demandas &amp; Torres</h1>
  <p>Conteúdo interno. Informe o token de acesso que você recebeu do PMO.</p>
  <form id="f" autocomplete="off">
    <label for="tk">Token de acesso</label>
    <input id="tk" type="password" spellcheck="false" autocapitalize="characters" placeholder="GOV-XXXXX-XXXXX-XXXXX-XXXXX" required />
    <div class="row">
      <label><input id="lembrar" type="checkbox" /> Manter acesso até fechar o navegador</label>
      <button type="button" class="toggle" id="ver">Mostrar</button>
    </div>
    <button id="go" type="submit">Entrar</button>
    <div class="msg" id="msg" role="alert" aria-live="polite"></div>
  </form>
  <div class="foot">O conteúdo desta página está criptografado e só é aberto no seu navegador com o token correto.</div>
</main>
<script>
{
  const P = __PAYLOAD__;
  const KEY = 'gov-token-sessao';
  const b64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  const f = document.getElementById('f'), tk = document.getElementById('tk'), msg = document.getElementById('msg'), go = document.getElementById('go');
  let tentativas = 0;

  async function abrir(token) {
    const enc = new TextEncoder();
    const base = await crypto.subtle.importKey('raw', enc.encode(token.trim().toUpperCase()), 'PBKDF2', false, ['deriveKey']);
    const chave = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: b64(P.salt), iterations: P.iter, hash: 'SHA-256' }, base, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    const html = new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64(P.iv) }, chave, b64(P.ct)));
    document.open(); document.write(html); document.close();
  }

  document.getElementById('ver').addEventListener('click', (e) => { const v = tk.type === 'password'; tk.type = v ? 'text' : 'password'; e.target.textContent = v ? 'Ocultar' : 'Mostrar'; });

  f.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!window.crypto || !crypto.subtle) { msg.textContent = 'Abra este endereço por HTTPS em um navegador atualizado.'; return; }
    go.disabled = true; go.textContent = 'Verificando…'; msg.textContent = '';
    try {
      const token = tk.value;
      if (document.getElementById('lembrar').checked) { try { sessionStorage.setItem(KEY, token); } catch (_) {} }
      await abrir(token);
    } catch (_) {
      try { sessionStorage.removeItem(KEY); } catch (__) {}
      tentativas++;
      const espera = Math.min(30, 2 ** Math.max(0, tentativas - 2));
      msg.textContent = tentativas > 2 ? `Token inválido. Aguarde ${espera}s para tentar de novo.` : 'Token inválido. Confira e tente de novo.';
      go.textContent = 'Entrar';
      setTimeout(() => { go.disabled = false; }, tentativas > 2 ? espera * 1000 : 0);
      tk.select();
    }
  });

  let salvo = null; try { salvo = sessionStorage.getItem(KEY); } catch (_) {}
  if (salvo) abrir(salvo).catch(() => { try { sessionStorage.removeItem(KEY); } catch (_) {} });
  else tk.focus();
}
</script>
</body>
</html>
"""

def main():
    ap = argparse.ArgumentParser(description="Criptografa um HTML com token para publicar no GitHub Pages.")
    ap.add_argument("entrada"); ap.add_argument("saida"); ap.add_argument("--token")
    a = ap.parse_args()
    token = (a.token or gerar_token()).strip().upper()
    if len(token) < 16:
        sys.exit("Use um token com pelo menos 16 caracteres.")
    payload = criptografar(open(a.entrada, "rb").read(), token)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    open(a.saida, "w", encoding="utf-8").write(TEMPLATE.replace("__PAYLOAD__", json.dumps(payload)))
    print(f"Página protegida gerada em: {a.saida}")
    print(f"Token de acesso: {token}")
    print("Guarde o token em local seguro e compartilhe só com quem deve acessar.")

if __name__ == "__main__":
    main()
