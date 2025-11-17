# Extrator de Invoices do Uber

Script Python para extrair dados de recibos/invoices do Uber em PDF e gerar relatórios CSV para reembolsos.

## Funcionalidades

- ✅ Leitura automática de múltiplos PDFs de uma pasta
- ✅ Extração de dados de corridas (data, hora, endereços, valores)
- ✅ Geração de arquivo CSV formatado com fingerprint único
- ✅ Resumo estatístico com totais e médias
- ✅ Ordenação cronológica das corridas
- ✅ Tratamento de erros com progresso detalhado

## Instalação

O projeto usa `uv` para gerenciamento de dependências. Certifique-se de ter o uv instalado.

```bash
# As dependências já estão configuradas no pyproject.toml
# Não é necessário instalar manualmente
```

## Uso

### Modo Interativo

```bash
uv run extract_uber_invoices.py
```

O script irá solicitar o caminho da pasta com os PDFs.

### Modo Linha de Comando

```bash
# Apenas pasta de entrada (saída automática com timestamp + fingerprint)
uv run extract_uber_invoices.py --input /caminho/para/pdfs

# Com nome personalizado (adiciona timestamp + fingerprint automaticamente)
uv run extract_uber_invoices.py --input /caminho/para/pdfs --output relatorio.csv
```

**Importante**: Todos os arquivos CSV gerados incluem automaticamente:
- **Timestamp**: Data e hora da geração (`YYYYMMDD_HHMMSS`)
- **Fingerprint único**: 8 caracteres de UUID para evitar sobrescritas

**Exemplos de nomes gerados**:
- Sem `--output`: `uber_rides_20251006_080853_427635d6.csv`
- Com `--output relatorio.csv`: `relatorio_20251006_080901_afa05e4e.csv`

### Exemplo Real

```bash
uv run extract_uber_invoices.py \
  --input "/Users/usuario/Library/Mobile Documents/com~apple~CloudDocs/NowPro/financeiro - NowPro/reembolsos/Uber : ride apps/Set 2025"
```

## Dados Extraídos

O script extrai as seguintes informações de cada PDF:

| Campo | Descrição | Formato |
|-------|-----------|---------|
| Data | Data da corrida | YYYY-MM-DD |
| Hora | Horário de partida | HH:MM AM/PM |
| Endereço de Partida | Local de origem completo | Texto |
| Endereço de Chegada | Local de destino completo | Texto |
| Valor Final | Valor total pago | XX,XX |

## Exemplo de Saída

### CSV Gerado

```csv
Data,Hora,Endereço de Partida,Endereço de Chegada,Valor Final
2025-09-02,9:17 AM,"Rua João Miguel Jarra, 298 - Pinheiros - Sao Paulo - SP","Av. Ibirapuera, 1753 - Indianópolis - São Paulo - SP","33,06"
2025-09-02,9:45 PM,"Avenida Ibirapuera, 1753 - Moema - Sao Paulo - SP","Rua João Miguel Jarra, 298 - Pinheiros - Sao Paulo - SP","30,93"
```

### Resumo no Console

```
============================================================
RESUMO DO PROCESSAMENTO
============================================================
Total de PDFs processados: 26
Total de corridas extraídas: 26
Período: 02/09/2025 a 29/09/2025
Total gasto: R$ 1042.33
Valor médio por corrida: R$ 40.09
============================================================
```

## Estrutura do Projeto

```
reembolso-uber/
├── extract_uber_invoices.py  # Script principal
├── pyproject.toml            # Configuração e dependências
├── main.py                   # Ponto de entrada alternativo
└── README.md                 # Esta documentação
```

## Requisitos

- Python 3.11+
- pdfplumber (extração de texto de PDFs)
- pandas (manipulação de dados e CSV)

## Tratamento de Erros

O script:
- Continua processando mesmo se alguns PDFs falharem
- Mostra progresso detalhado (✓ sucesso, ✗ falha)
- Valida se todos os dados foram extraídos
- Informa sobre dados incompletos

## Limitações

- Funciona apenas com PDFs de recibos do Uber no formato padrão
- Requer que os PDFs contenham texto extraível (não imagens)
- Espera datas em inglês (ex: "September 2, 2025")

## Desenvolvimento

Para adicionar novas dependências:

```bash
uv add nome-do-pacote
```

Para executar testes:

```bash
uv run extract_uber_invoices.py --input ./test_pdfs
```

## Licença

Projeto interno NowPro Tech.
