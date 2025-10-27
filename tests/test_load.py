"""Unit tests untuk load module"""
import pytest
import pandas as pd
import os
from unittest.mock import patch, MagicMock
from utils.load import load_to_csv, load_to_google_sheets, load_to_postgresql, load_data

class TestLoadToCSV:
    def test_load_to_csv_success(self, tmp_path):
        df = pd.DataFrame({'Title': ['P1', 'P2'], 'Price': [100, 200]})
        result = load_to_csv(df, 'test.csv', str(tmp_path))
        assert os.path.exists(result)
        loaded = pd.read_csv(result)
        assert len(loaded) == 2
    
    def test_load_to_csv_empty(self):
        with pytest.raises(Exception):
            load_to_csv(pd.DataFrame())
    
    def test_load_to_csv_none(self):
        with pytest.raises(Exception):
            load_to_csv(None)
    
    def test_load_to_csv_creates_directory(self, tmp_path):
        df = pd.DataFrame({'Col': [1,2,3]})
        new_dir = os.path.join(str(tmp_path), 'new_folder')
        result = load_to_csv(df, 'test.csv', new_dir)
        assert os.path.exists(result)

class TestLoadToGoogleSheets:
    def test_load_missing_credentials(self):
        df = pd.DataFrame({'Col': [1,2]})
        with pytest.raises(Exception):
            load_to_google_sheets(df, 'nonexistent.json')
    
    def test_load_empty_dataframe(self):
        with patch('os.path.exists', return_value=True):
            with pytest.raises(Exception):
                load_to_google_sheets(pd.DataFrame(), 'creds.json')
    
    @patch('google.oauth2.service_account.Credentials')
    @patch('gspread.authorize')
    @patch('os.path.exists', return_value=True)
    def test_load_success(self, mock_exists, mock_authorize, mock_creds):
        df = pd.DataFrame({'Title': ['P1'], 'Price': [100.0], 
                          'Timestamp': [pd.Timestamp('2024-01-01')]})
        mock_client = MagicMock()
        mock_spreadsheet = MagicMock()
        mock_worksheet = MagicMock()
        mock_spreadsheet.url = 'https://sheets.google.com/test'
        mock_spreadsheet.worksheet.return_value = mock_worksheet
        mock_client.open.return_value = mock_spreadsheet
        mock_authorize.return_value = mock_client
        mock_creds.from_service_account_file.return_value = MagicMock()
        
        result = load_to_google_sheets(df, 'creds.json')
        assert 'sheets.google.com' in result

class TestLoadToPostgreSQL:
    def test_empty_dataframe(self):
        with pytest.raises(Exception):
            load_to_postgresql(pd.DataFrame())
    
    @patch('sqlalchemy.create_engine')
    def test_load_success(self, mock_create_engine):
        df = pd.DataFrame({'Title': ['P1'], 'Price': [100.0]})
        mock_engine = MagicMock()
        mock_create_engine.return_value = mock_engine
        result = load_to_postgresql(df, host='localhost', database='test_db',
                                    user='test', password='test')
        assert 'test_db' in result
    
    @patch('sqlalchemy.create_engine')
    def test_load_connection_error(self, mock_create_engine):
        df = pd.DataFrame({'Col': [1,2]})
        mock_create_engine.side_effect = Exception("Connection failed")
        with pytest.raises(Exception):
            load_to_postgresql(df)

class TestLoadData:
    @patch('utils.load.load_to_csv')
    def test_load_csv_only(self, mock_csv):
        df = pd.DataFrame({'Col': [1,2]})
        mock_csv.return_value = 'test.csv'
        results = load_data(df, csv_path='test.csv')
        assert 'csv' in results
        assert results['csv']['status'] == 'success'
    
    @patch('utils.load.load_to_csv')
    def test_load_csv_error(self, mock_csv):
        df = pd.DataFrame({'Col': [1,2]})
        mock_csv.side_effect = Exception("Failed")
        results = load_data(df, csv_path='test.csv')
        assert results['csv']['status'] == 'failed'
        assert 'error' in results['csv']
    
    @patch('utils.load.load_to_google_sheets')
    @patch('utils.load.load_to_csv')
    @patch('os.path.exists', return_value=True)
    def test_load_csv_and_sheets(self, mock_exists, mock_csv, mock_sheets):
        df = pd.DataFrame({'Col': [1,2]})
        mock_csv.return_value = 'test.csv'
        mock_sheets.return_value = 'https://sheets.google.com/test'
        results = load_data(df, csv_path='test.csv', google_sheets_creds='creds.json')
        assert 'csv' in results
        assert 'google_sheets' in results
        assert results['csv']['status'] == 'success'
        assert results['google_sheets']['status'] == 'success'
    
    @patch('utils.load.load_to_postgresql')
    @patch('utils.load.load_to_google_sheets')
    @patch('utils.load.load_to_csv')
    @patch('os.path.exists', return_value=True)
    def test_load_all_repositories(self, mock_exists, mock_csv, mock_sheets, mock_pg):
        df = pd.DataFrame({'Col': [1,2]})
        mock_csv.return_value = 'test.csv'
        mock_sheets.return_value = 'https://sheets.google.com/test'
        mock_pg.return_value = 'Data saved'
        
        postgresql_config = {'host': 'localhost', 'database': 'test', 'user': 'test', 'password': 'test'}
        results = load_data(df, csv_path='test.csv', google_sheets_creds='creds.json',
                           postgresql_config=postgresql_config)
        assert 'csv' in results
        assert 'google_sheets' in results
        assert 'postgresql' in results
        assert all(r['status'] == 'success' for r in results.values())
