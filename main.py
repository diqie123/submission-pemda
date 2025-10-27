"""Main script ETL Pipeline"""
import os
from utils.extract import extract_data
from utils.transform import transform_data
from utils.load import load_data

def main():
    try:
        print("="*60)
        print("ETL PIPELINE - FASHION STUDIO DATA")
        print("="*60)
        
        print("\n[1/3] EXTRACT...")
        raw_data = extract_data()
        
        print("\n[2/3] TRANSFORM...")
        cleaned_df = transform_data(raw_data)
        
        print("\n=== Preview Data ===")
        print(cleaned_df.head())
        print(f"\nInfo Data:")
        print(cleaned_df.info())
        
        print("\n[3/3] LOAD...")
        google_sheets_creds = 'google-sheets-api.json' if os.path.exists('google-sheets-api.json') else None
        postgresql_config = None
        
        results = load_data(
            df=cleaned_df,
            csv_path='products.csv',
            google_sheets_creds=google_sheets_creds,
            postgresql_config=postgresql_config
        )
        
        print("\n" + "="*60)
        print("RINGKASAN HASIL")
        print("="*60)
        for repo, result in results.items():
            status = result.get('status', 'unknown')
            print(f"\n{repo.upper()}: {status}")
            if status == 'success':
                if 'path' in result:
                    print(f"  Path: {result['path']}")
                if 'url' in result:
                    print(f"  URL: {result['url']}")
            else:
                print(f"  Error: {result.get('error', 'Unknown')}")
        
        print("\n" + "="*60)
        print("ETL PIPELINE SELESAI!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        raise

if __name__ == "__main__":
    main()
