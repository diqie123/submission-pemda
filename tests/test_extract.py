"""Unit tests untuk extract module"""
import pytest
from unittest.mock import patch, Mock
import requests
from utils.extract import scrape_page, scrape_all_pages, extract_data, get_total_pages

class TestScrapePage:
    def test_scrape_page_success(self):
        """ Test scrape_page success """
        mock_session = Mock()
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b'''
            <div class="collection-card">
                <h3 class="product-title">Test Product</h3>
                <span class="price">$100</span>
                <p>Rating: 4.5</p>
                <p>Colors: 3</p>
                <p>Size: M</p>
                <p>Gender: Men</p>
            </div>
        '''
        mock_session.get.return_value = mock_response
        
        products = scrape_page(mock_session, 1)
        assert len(products) == 1
        assert products[0]['Title'] == "Test Product"
        mock_session.get.assert_called_once()
    
    def test_scrape_page_request_error(self):
        mock_session = Mock()
        mock_session.get.side_effect = requests.RequestException("Error")
        with pytest.raises(requests.RequestException):
            scrape_page(mock_session, 1)
    
    def test_scrape_page_no_products(self):
        mock_session = Mock()
        mock_response = Mock()
        mock_response.content = "<html></html>"
        mock_response.status_code = 200
        mock_session.get.return_value = mock_response
        with pytest.raises(Exception):
            scrape_page(mock_session, 1)
    
    def test_scrape_page_timeout(self):
        mock_session = Mock()
        mock_session.get.side_effect = requests.Timeout("Timeout")
        with pytest.raises(requests.RequestException):
            scrape_page(mock_session, 1)

class TestGetTotalPages:
    def test_get_total_pages_success(self):
        mock_session = Mock()
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b'''
            <ul class="pagination">
                <li class="page-item current">1 of 50</li>
            </ul>
        '''
        mock_session.get.return_value = mock_response
        total_pages = get_total_pages(mock_session)
        assert total_pages == 50

class TestScrapeAllPages:
    @patch('utils.extract.scrape_page')
    @patch('utils.extract.get_total_pages', return_value=2)
    @patch('requests.Session')
    def test_scrape_all_pages_success(self, MockSession, mock_get_total_pages, mock_scrape_page):
        mock_scrape_page.return_value = [{'Title': 'P1'}]
        products = scrape_all_pages(delay=0)
        assert mock_get_total_pages.called
        assert mock_scrape_page.call_count == 2
        assert len(products) == 2

    @patch('utils.extract.scrape_page')
    @patch('utils.extract.get_total_pages', return_value=3)
    @patch('requests.Session')
    def test_scrape_all_pages_with_failures(self, MockSession, mock_get_total_pages, mock_scrape_page):
        def side_effect(session, page):
            if page == 2:
                raise Exception("Failed")
            return [{'Title': f'P{page}'}]
        
        mock_scrape_page.side_effect = side_effect
        products = scrape_all_pages(delay=0, max_retries=1)
        assert mock_get_total_pages.called
        assert mock_scrape_page.call_count == 3
        assert len(products) == 2

    @patch('utils.extract.scrape_page', side_effect=Exception("Failed"))
    @patch('utils.extract.get_total_pages', return_value=2)
    @patch('requests.Session')
    def test_scrape_all_pages_all_failed(self, MockSession, mock_get_total_pages, mock_scrape_page):
        with pytest.raises(Exception, match="Tidak ada data yang berhasil di-scrape"):
            scrape_all_pages(delay=0, max_retries=1)

class TestExtractData:
    def test_extract_data_success(self):
        with patch('utils.extract.scrape_all_pages') as mock:
            mock.return_value = [{'Title': 'P1'}]
            data = extract_data()
            assert len(data) == 1
    
    def test_extract_data_error(self):
        with patch('utils.extract.scrape_all_pages') as mock:
            mock.side_effect = Exception("Failed")
            with pytest.raises(Exception):
                extract_data()
