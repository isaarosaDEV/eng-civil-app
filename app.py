"""App de obras e orçamentos. Deixe na mesma pasta do orcamento.py."""
import io
import sqlite3

import pandas as pd
import streamlit as st

from estilo import aplicar, exigir_senha
from orcamento import gerar_excel

db = sqlite3.connect("insumos.db")
db.execute("""CREATE TABLE IF NOT EXISTS obras (id INTEGER PRIMARY KEY, nome TEXT UNIQUE,
    comprimento REAL, largura REAL, espessura REAL)""")
db.execute("""CREATE TABLE IF NOT EXISTS itens (id INTEGER PRIMARY KEY, obra_id INTEGER,
    nome TEXT, unidade TEXT, preco REAL, tipo TEXT, quantidade REAL,
    executado REAL DEFAULT 0)""")


def ler(sql, params=()):
    return pd.read_sql_query(sql, db, params=params)


def reais(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def escolher_obra(chave):
    obras = ler("SELECT * FROM obras ORDER BY nome")
    if obras.empty:
        st.info("Cadastre uma obra na aba Obras.")
        return None
    nome = st.selectbox("Obra", obras["nome"], key=chave)
    return obras[obras["nome"] == nome].iloc[0]


st.set_page_config(page_title="Obras e orçamentos", layout="wide")
aplicar()
exigir_senha()
st.title("Obras e orçamentos")
aba_ins, aba_obr, aba_orc, aba_and = st.tabs(["Insumos", "Obras", "Orçamentos", "Andamento"])

with aba_ins:
    with st.form("insumo", clear_on_submit=True):
        nome = st.text_input("Nome do insumo")
        unidade = st.selectbox("Unidade", ["m", "m²", "m³", "kg", "t", "h", "un"])
        preco = st.number_input("Preço unitário (R$)", min_value=0.0)
        tipo = st.radio("Tipo", ["material", "mao_de_obra"], horizontal=True,
                        format_func={"material": "Material", "mao_de_obra": "Mão de obra"}.get)
        if st.form_submit_button("Salvar insumo"):
            if nome.strip() and preco > 0:
                with db:
                    db.execute("""INSERT INTO insumos (nome, unidade, preco, tipo)
                        VALUES (?,?,?,?) ON CONFLICT(nome) DO UPDATE SET
                        unidade=excluded.unidade, preco=excluded.preco, tipo=excluded.tipo""",
                               (nome.strip(), unidade, preco, tipo))
            else:
                st.error("Informe o nome e um preço maior que zero.")
    st.dataframe(ler("SELECT nome, unidade, preco, tipo FROM insumos ORDER BY nome"),
                 hide_index=True)

with aba_obr:
    with st.form("obra", clear_on_submit=True):
        nome = st.text_input("Nome da obra")
        comp = st.number_input("Comprimento (m)", min_value=0.0)
        larg = st.number_input("Largura (m)", min_value=0.0)
        esp = st.number_input("Espessura ou profundidade (m)", min_value=0.0)
        if st.form_submit_button("Salvar obra"):
            if nome.strip():
                with db:
                    db.execute("""INSERT INTO obras (nome, comprimento, largura, espessura)
                        VALUES (?,?,?,?) ON CONFLICT(nome) DO UPDATE SET
                        comprimento=excluded.comprimento, largura=excluded.largura,
                        espessura=excluded.espessura""", (nome.strip(), comp, larg, esp))
            else:
                st.error("Informe o nome da obra.")
    st.dataframe(ler("""SELECT nome, comprimento, largura, espessura,
        comprimento*largura AS area_m2, comprimento*largura*espessura AS volume_m3
        FROM obras ORDER BY nome"""), hide_index=True)

with aba_orc:
    obra = escolher_obra("orc")
    insumos = ler("SELECT * FROM insumos ORDER BY nome")
    if obra is not None and not insumos.empty:
        c, l, e = obra["comprimento"], obra["largura"], obra["espessura"]
        bases = {"Comprimento (m)": c, "Área (m²)": c * l,
                 "Volume (m³)": c * l * e, "Valor fixo": 1}
        nome = st.selectbox("Insumo", insumos["nome"])
        base = st.selectbox("Calcular a partir de", list(bases))
        coef = st.number_input("Consumo por unidade da base (ou quantidade, se fixo)",
                               min_value=0.0, value=1.0, format="%.4f")
        qtd = bases[base] * coef
        ins = insumos[insumos["nome"] == nome].iloc[0]
        st.write(f"Quantidade: {qtd:.2f} {ins['unidade']} ({reais(qtd * ins['preco'])})")
        if st.button("Adicionar ao orçamento", disabled=qtd <= 0):
            with db:
                db.execute("""INSERT INTO itens (obra_id, nome, unidade, preco, tipo, quantidade)
                    VALUES (?,?,?,?,?,?)""", (int(obra["id"]), ins["nome"], ins["unidade"],
                                              float(ins["preco"]), ins["tipo"], float(qtd)))
    if obra is not None:
        itens = ler("SELECT * FROM itens WHERE obra_id=?", (int(obra["id"]),))
        if not itens.empty:
            itens["subtotal"] = itens["preco"] * itens["quantidade"]
            st.dataframe(itens[["id", "nome", "unidade", "quantidade", "preco", "subtotal"]],
                         hide_index=True)
            st.metric("Total do orçamento", reais(itens["subtotal"].sum()))
            arquivo = io.BytesIO()
            colunas = ["nome", "unidade", "preco", "tipo", "quantidade"]
            gerar_excel(obra["nome"], itens[colunas].values.tolist(), arquivo)
            st.download_button("Baixar Excel", arquivo.getvalue(), f"{obra['nome']}.xlsx")
            alvo = st.selectbox("Item para remover (id)", itens["id"])
            if st.button("Remover item"):
                with db:
                    db.execute("DELETE FROM itens WHERE id=?", (int(alvo),))
                st.rerun()

with aba_and:
    obra = escolher_obra("and")
    if obra is not None:
        itens = ler("""SELECT id, nome, unidade, preco, quantidade, executado
            FROM itens WHERE obra_id=?""", (int(obra["id"]),))
        if itens.empty:
            st.info("Essa obra ainda não tem orçamento.")
        else:
            editado = st.data_editor(
                itens, hide_index=True, key=f"exec_{obra['id']}",
                disabled=["id", "nome", "unidade", "preco", "quantidade"],
                column_config={"executado": st.column_config.NumberColumn(min_value=0.0)})
            if st.button("Salvar andamento"):
                with db:
                    for r in editado.fillna(0).itertuples():
                        db.execute("UPDATE itens SET executado=? WHERE id=?",
                                   (float(r.executado), int(r.id)))
                st.success("Andamento salvo.")
            feito = editado[["executado", "quantidade"]].fillna(0).min(axis=1)
            pct = (feito * editado["preco"]).sum() / (editado["quantidade"] * editado["preco"]).sum()
            st.metric("Conclusão da obra", f"{pct:.1%}")
            st.progress(min(float(pct), 1.0))
