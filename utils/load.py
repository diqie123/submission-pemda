"""Module untuk loading data"""
import pandas as pd
import os
from pathlib import Path

def load_to_csv(df, filename='products.csv', output_dir='.'):
    try:
        if df is None or len(df) == 0:
            raise ValueError("DataFrame kosong")
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
        df.to_csv(filepath, index=False)
        print(f"Data disimpan ke {filepath}")
        return filepath
    except Exception as e:
        raise Exception(f"Error menyimpan CSV: {str(e)}")

def load_to_google_sheets(df, credentials_file, spreadsheet_name='Fashion Studio Data'):
    try:
        import gspread
        from google.oauth2.service_account import Credentials
        if df is None or len(df) == 0:
            raise ValueError("DataFrame kosong")
        if not os.path.exists(credentials_file):
            raise FileNotFoundError(f"Credentials tidak ditemukan: {credentials_file}")
        scopes = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
        creds = Credentials.from_service_account_file(credentials_file, scopes=scopes)
        client = gspread.authorize(creds)
        try:
            spreadsheet = client.open(spreadsheet_name)
        except:
            spreadsheet = client.create(spreadsheet_name)
        try:
            worksheet = spreadsheet.worksheet('Data')
            worksheet.clear()
        except:
            worksheet = spreadsheet.add_worksheet(title='Data', rows=1000, cols=20)
        df_copy = df.copy()
        df_copy['Timestamp'] = df_copy['Timestamp'].astype(str)
        data = [df_copy.columns.tolist()] + df_copy.values.tolist()
        worksheet.update(data, 'A1')
        spreadsheet.share('', perm_type='anyone', role='writer')
        print(f"Data disimpan ke Google Sheets: {spreadsheet.url}")
        return spreadsheet.url
    except Exception as e:
        raise Exception(f"Error Google Sheets: {str(e)}")

def load_to_postgresql(df, host='localhost', database='fashion_db', user='postgres', 
                       password='', port=5432, table_name='products'):
    try:
        from sqlalchemy import create_engine
        if df is None or len(df) == 0:
            raise ValueError("DataFrame kosong")
        connection_string = f"postgresql://{user}:{password}@{host}:{port}/{database}"
        engine = create_engine(connection_string)
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"Data disimpan ke PostgreSQL: {database}.{table_name}")
        return f"Data disimpan ke {database}.{table_name}"
    except Exception as e:
        raise Exception(f"Error PostgreSQL: {str(e)}")

def load_data(df, csv_path='products.csv', google_sheets_creds=None, postgresql_config=None):
    try:
        results = {}
        print("\n=== Loading ke CSV ===")
        try:
            csv_file = load_to_csv(df, filename=csv_path)
            results['csv'] = {'status': 'success', 'path': csv_file}
        except Exception as e:
            results['csv'] = {'status': 'failed', 'error': str(e)}
        if google_sheets_creds:
            print("\n=== Loading ke Google Sheets ===")
            try:
                sheets_url = load_to_google_sheets(df, google_sheets_creds)
                results['google_sheets'] = {'status': 'success', 'url': sheets_url}
            except Exception as e:
                results['google_sheets'] = {'status': 'failed', 'error': str(e)}
        if postgresql_config:
            print("\n=== Loading ke PostgreSQL ===")
            try:
                pg_result = load_to_postgresql(df, **postgresql_config)
                results['postgresql'] = {'status': 'success', 'message': pg_result}
            except Exception as e:
                results['postgresql'] = {'status': 'failed', 'error': str(e)}
        return results
    except Exception as e:
        raise Exception(f"Error loading: {str(e)}")
