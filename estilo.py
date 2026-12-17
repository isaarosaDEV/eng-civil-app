"""Aparência (CSS) e animações leves (JavaScript)."""
import streamlit as st

CSS = """<style>
:root { --marinho: #0B1F3A; --amarelo: #FFC72C; }
h1 { border-bottom: 6px solid var(--amarelo); padding-bottom: .4rem; }
[data-testid="stForm"] { border-top: 4px solid var(--amarelo); }
[data-testid="stMetric"] { background: var(--marinho); border-radius: 8px; padding: 1rem;
  border-left: 8px solid var(--amarelo); }
[data-testid="stMetric"] * { color: #fff; }
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
  transition: transform .15s ease; }
button:hover { transform: translateY(-2px); }
.entra { animation: entra .5s ease both; }
@keyframes entra { from { opacity: 0; transform: translateY(12px); } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>"""

# Faz o título e os formulários surgirem suavemente ao abrir a página
JS = """<script>
setTimeout(() => {
  document.querySelectorAll('h1, [data-testid="stForm"]').forEach((el, i) => {
    el.style.animationDelay = (i * 0.1) + 's';
    el.classList.add('entra');
  });
}, 200);
</script>"""


def aplicar():
    st.html(CSS)
    st.html(JS, unsafe_allow_javascript=True)


def exigir_senha():
    senha = st.secrets.get("senha")
    if not senha:
        st.error('Defina a senha em .streamlit/secrets.toml: senha = "sua-senha"')
        st.stop()
    if st.session_state.get("ok"):
        return
    digitada = st.text_input("Senha", type="password")
    if digitada == senha:
        st.session_state["ok"] = True
        st.rerun()
    if digitada:
        st.error("Senha incorreta.")
    st.stop()
