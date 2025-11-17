#!/usr/bin/env python3
"""
Script para extrair dados de invoices do Uber em PDF e gerar relatório CSV.
"""

import argparse
import glob
import os
import re
import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd
import pdfplumber


class UberInvoiceExtractor:
    """Extrator de dados de invoices do Uber em PDF."""

    def __init__(self, folder_path):
        """
        Inicializa o extrator.

        Args:
            folder_path: Caminho da pasta contendo os PDFs
        """
        self.folder_path = Path(folder_path)
        self.data = []

    def extract_date(self, text):
        """
        Extrai a data do PDF.

        Args:
            text: Texto extraído do PDF

        Returns:
            Data no formato YYYY-MM-DD ou None
        """
        # Padrão: "September 2, 2025"
        pattern = r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s+(\d{4})'
        match = re.search(pattern, text)

        if match:
            month_name, day, year = match.groups()
            months = {
                'January': 1, 'February': 2, 'March': 3, 'April': 4,
                'May': 5, 'June': 6, 'July': 7, 'August': 8,
                'September': 9, 'October': 10, 'November': 11, 'December': 12
            }
            month = months[month_name]
            date_obj = datetime(int(year), month, int(day))
            return date_obj.strftime('%Y-%m-%d')

        return None

    def extract_time_and_locations(self, text):
        """
        Extrai horários e endereços de partida e chegada.

        Args:
            text: Texto extraído do PDF

        Returns:
            Tupla (hora_partida, endereco_partida, hora_chegada, endereco_chegada)
        """
        # Padrão: "9:45 PM | Avenida Ibirapuera, 1753 - Moema - Sao Paulo - SP, 04029-100"
        pattern = r'(\d{1,2}:\d{2}\s+(?:AM|PM))\s+\|\s+([^\n]+?)(?=\n|\d{1,2}:\d{2}\s+(?:AM|PM))'
        matches = re.findall(pattern, text, re.DOTALL)

        if len(matches) >= 2:
            pickup_time, pickup_location = matches[0]
            dropoff_time, dropoff_location = matches[1]

            # Limpar endereços (remover quebras de linha extras)
            pickup_location = ' '.join(pickup_location.split())
            dropoff_location = ' '.join(dropoff_location.split())

            return pickup_time.strip(), pickup_location.strip(), dropoff_time.strip(), dropoff_location.strip()

        return None, None, None, None

    def extract_total(self, text):
        """
        Extrai o valor total da corrida.

        Args:
            text: Texto extraído do PDF

        Returns:
            Valor total como string (XX,XX) ou None
        """
        # Padrão: "Total R$30.93" (logo no início)
        pattern = r'Total\s+R\$(\d+\.\d{2})'
        match = re.search(pattern, text)

        if match:
            value = match.group(1)
            # Converter para formato brasileiro: trocar ponto por vírgula
            value_br = value.replace('.', ',')
            return value_br

        return None

    def process_pdf(self, pdf_path):
        """
        Processa um único PDF e extrai os dados.

        Args:
            pdf_path: Caminho do arquivo PDF

        Returns:
            Dicionário com os dados extraídos ou None em caso de erro
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Extrair texto de todas as páginas
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() + "\n"

                # Extrair dados
                date = self.extract_date(text)
                pickup_time, pickup_location, dropoff_time, dropoff_location = self.extract_time_and_locations(text)
                total = self.extract_total(text)

                # Validar se todos os dados foram extraídos
                if all([date, pickup_time, pickup_location, dropoff_location, total]):
                    return {
                        'Data': date,
                        'Hora': pickup_time,
                        'Endereço de Partida': pickup_location,
                        'Endereço de Chegada': dropoff_location,
                        'Valor Final': total
                    }
                else:
                    print(f"⚠️  Dados incompletos em {pdf_path.name}")
                    return None

        except Exception as e:
            print(f"❌ Erro ao processar {pdf_path.name}: {str(e)}")
            return None

    def process_all_pdfs(self):
        """
        Processa todos os PDFs da pasta.

        Returns:
            Lista de dicionários com os dados extraídos
        """
        # Buscar todos os PDFs
        pdf_files = list(self.folder_path.glob("*.pdf"))

        if not pdf_files:
            print(f"❌ Nenhum arquivo PDF encontrado em {self.folder_path}")
            return []

        print(f"📄 Encontrados {len(pdf_files)} arquivos PDF")
        print("🔄 Processando...\n")

        # Processar cada PDF
        for i, pdf_path in enumerate(pdf_files, 1):
            print(f"[{i}/{len(pdf_files)}] {pdf_path.name}... ", end="")

            ride_data = self.process_pdf(pdf_path)
            if ride_data:
                self.data.append(ride_data)
                print("✓")
            else:
                print("✗")

        return self.data

    def generate_csv(self, output_path=None):
        """
        Gera arquivo CSV com os dados extraídos.

        Args:
            output_path: Caminho do arquivo de saída (opcional)

        Returns:
            Caminho do arquivo gerado
        """
        if not self.data:
            print("❌ Nenhum dado para gerar CSV")
            return None

        # Criar DataFrame
        df = pd.DataFrame(self.data)

        # Ordenar por data e hora
        df['_datetime'] = pd.to_datetime(df['Data'] + ' ' + df['Hora'], format='%Y-%m-%d %I:%M %p')
        df = df.sort_values('_datetime')
        df = df.drop('_datetime', axis=1)

        # Gerar fingerprint único
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        fingerprint = str(uuid.uuid4())[:8]

        # Definir nome do arquivo com fingerprint
        if output_path is None:
            output_path = f"uber_rides_{timestamp}_{fingerprint}.csv"
        else:
            # Adicionar fingerprint ao nome fornecido
            path = Path(output_path)
            stem = path.stem
            suffix = path.suffix
            output_path = str(path.parent / f"{stem}_{timestamp}_{fingerprint}{suffix}")

        # Salvar CSV
        df.to_csv(output_path, index=False, encoding='utf-8-sig')

        return output_path

    def print_summary(self):
        """Imprime um resumo estatístico dos dados extraídos."""
        if not self.data:
            print("\n❌ Nenhum dado extraído")
            return

        df = pd.DataFrame(self.data)

        # Extrair valores numéricos (formato: XX,XX)
        df['_valor_numerico'] = df['Valor Final'].str.replace(',', '.').astype(float)

        # Calcular estatísticas
        total_rides = len(df)
        total_spent = df['_valor_numerico'].sum()
        avg_value = df['_valor_numerico'].mean()

        # Período
        df['_date'] = pd.to_datetime(df['Data'])
        start_date = df['_date'].min().strftime('%d/%m/%Y')
        end_date = df['_date'].max().strftime('%d/%m/%Y')

        # Imprimir resumo
        print("\n" + "=" * 60)
        print("RESUMO DO PROCESSAMENTO")
        print("=" * 60)
        print(f"Total de PDFs processados: {total_rides}")
        print(f"Total de corridas extraídas: {total_rides}")
        print(f"Período: {start_date} a {end_date}")
        print(f"Total gasto: R$ {total_spent:.2f}")
        print(f"Valor médio por corrida: R$ {avg_value:.2f}")
        print("=" * 60)


def main():
    """Função principal."""
    parser = argparse.ArgumentParser(
        description='Extrai dados de invoices do Uber em PDF e gera relatório CSV'
    )
    parser.add_argument(
        '--input',
        '-i',
        help='Caminho da pasta com os PDFs',
        default=None
    )
    parser.add_argument(
        '--output',
        '-o',
        help='Caminho do arquivo CSV de saída',
        default=None
    )

    args = parser.parse_args()

    # Obter pasta de entrada
    if args.input:
        folder_path = args.input
    else:
        folder_path = input("📁 Digite o caminho da pasta com os PDFs: ").strip()

    # Verificar se a pasta existe
    if not os.path.isdir(folder_path):
        print(f"❌ Pasta não encontrada: {folder_path}")
        return

    # Processar PDFs
    extractor = UberInvoiceExtractor(folder_path)
    extractor.process_all_pdfs()

    # Gerar CSV
    if extractor.data:
        output_file = extractor.generate_csv(args.output)
        if output_file:
            print(f"\n✓ {len(extractor.data)} corridas extraídas com sucesso")
            print(f"✓ CSV salvo em: {output_file}")

            # Mostrar resumo
            extractor.print_summary()
    else:
        print("\n❌ Nenhuma corrida foi extraída com sucesso")


if __name__ == "__main__":
    main()
