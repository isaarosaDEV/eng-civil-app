# Obras e Orçamentos

Aplicativo web para organizar insumos, obras e orçamentos na construção civil. É um projeto de estudo.

## Funcionalidades

- Cadastro de materiais e mão de obra com preço unitário
- Cadastro de obras com comprimento, largura e espessura, com cálculo de área e volume
- Orçamentos calculados por comprimento, área, volume ou quantidade fixa
- Exportação do orçamento para Excel, com totais de material e mão de obra
- Acompanhamento da porcentagem de conclusão de cada obra, ponderada pelo valor
- Acesso protegido por senha

## Tecnologias

Python, Streamlit, pandas, openpyxl, SQLite, CSS e JavaScript.

## Como executar

1. Clone o repositório e entre na pasta:

   ```bash
   git clone https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
   cd SEU-REPOSITORIO
   ```

2. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

3. Crie o arquivo `.streamlit/secrets.toml` com a senha de acesso:

   ```toml
   senha = "sua-senha"
   ```

4. Inicie o app:

   ```bash
   streamlit run app.py
   ```

## Estrutura

| Arquivo | Função |
|---|---|
| `app.py` | Interface e regras do app |
| `orcamento.py` | Geração da planilha e versão de terminal |
| `estilo.py` | CSS, animações e tela de senha |
| `.streamlit/config.toml` | Cores do tema |
| `requirements.txt` | Dependências |

## Limitações

- O SQLite não garante a persistência dos dados em hospedagens como o Streamlit Community Cloud.
- A senha é única, sem usuários individuais.
- O orçamento não calcula BDI nem encargos.

## Próximos passos

- [ ] Banco de dados online (PostgreSQL)
- [ ] Composições de serviços
- [ ] BDI e encargos
- [ ] Login por usuário
