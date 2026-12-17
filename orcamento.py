"""Sistema simples de orçamentos. Requer: pip install openpyxl"""
import sqlite3
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

db = sqlite3.connect("insumos.db")
db.execute("""CREATE TABLE IF NOT EXISTS insumos (
    id INTEGER PRIMARY KEY, nome TEXT UNIQUE, unidade TEXT,
    preco REAL, tipo TEXT CHECK(tipo IN ('material', 'mao_de_obra')))""")


def ler_numero(msg):
    while True:
        try:
            valor = float(input(msg).replace(",", "."))
            if valor > 0:
                return valor
        except ValueError:
            pass
        print("Digite um número maior que zero (ex.: 12,50).")


def cadastrar():
    nome = input("Nome do insumo: ").strip()
    unidade = input("Unidade (m, m³, kg, h, un): ").strip()
    preco = ler_numero("Preço unitário: R$ ")
    tipo = "mao_de_obra" if input("É mão de obra? (s/n): ").lower() == "s" else "material"
    with db:  # se o nome já existir, atualiza
        db.execute("""INSERT INTO insumos (nome, unidade, preco, tipo) VALUES (?,?,?,?)
            ON CONFLICT(nome) DO UPDATE SET unidade=excluded.unidade,
            preco=excluded.preco, tipo=excluded.tipo""", (nome, unidade, preco, tipo))


def listar():
    for i, nome, un, preco, tipo in db.execute("SELECT * FROM insumos ORDER BY id"):
        print(f"{i:>3}  {nome} ({un})  R$ {preco:.2f}  [{tipo}]")


def gerar_excel(obra, itens, arquivo):
    """itens: lista de (nome, unidade, preco, tipo, quantidade)"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Orçamento"
    ws.append([f"Orçamento: {obra}"])
    ws.append(["Insumo", "Tipo", "Unidade", "Quantidade", "Preço unit.", "Subtotal"])

    for nome, un, preco, tipo, qtd in itens:
        n = ws.max_row + 1
        rotulo = "Mão de obra" if tipo == "mao_de_obra" else "Material"
        ws.append([nome, rotulo, un, qtd, preco, f"=D{n}*E{n}"])

    fim = ws.max_row
    ws.append([])
    for rotulo in ("Material", "Mão de obra"):
        ws.append([None] * 4 + [f"Total {rotulo.lower()}",
                  f'=SUMIF(B3:B{fim},"{rotulo}",F3:F{fim})'])
    ws.append([None] * 4 + ["TOTAL GERAL", f"=SUM(F3:F{fim})"])

    for linha in ws.iter_rows():
        for c in linha:
            c.font = Font(name="Arial", bold=c.row <= 2 or c.row > fim)
            if c.column >= 5 and c.row > 2:
                c.number_format = 'R$ #,##0.00'
    for c in ws[2]:
        c.fill = PatternFill("solid", fgColor="1F4E78")
        c.font = Font(name="Arial", bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center")
    for col, largura in zip("ABCDEF", (40, 15, 10, 13, 20, 18)):
        ws.column_dimensions[col].width = largura
    ws.freeze_panes = "A3"
    wb.save(arquivo)


def orcar():
    obra = input("Nome da obra: ").strip()
    listar()
    itens = []
    while (cod := input("Código do insumo (Enter para finalizar): ").strip()):
        item = db.execute("SELECT nome, unidade, preco, tipo FROM insumos WHERE id=?",
                          (cod,)).fetchone()
        if item:
            itens.append((*item, ler_numero(f"Quantidade ({item[1]}): ")))
        else:
            print("Código não encontrado.")
    if itens:
        gerar_excel(obra, itens, "orcamento.xlsx")
        print("Planilha salva em orcamento.xlsx")


if __name__ == "__main__":
    acoes = {"1": cadastrar, "2": listar, "3": orcar}
    while (op := input("\n1-Cadastrar  2-Listar  3-Orçar  0-Sair: ")) != "0":
        acoes.get(op, lambda: print("Opção inválida."))()
