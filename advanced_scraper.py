"""
Advanced Web Scraper for Halot Mage 8K LCD UV Panel
Includes Selenium support for JavaScript-heavy websites
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import logging
import time
import json
from typing import List, Dict, Optional
import re

# Optional: Selenium support
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

from config import *

# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Product:
    """Represents a product found during scraping"""
    
    def __init__(self, tienda: str, nombre: str, precio: float, 
                 enlace: str, fecha_scraping: str = None):
        self.tienda = tienda
        self.nombre = nombre
        self.precio = precio
        self.enlace = enlace
        self.fecha_scraping = fecha_scraping or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self):
        return {
            'tienda': self.tienda,
            'nombre': self.nombre,
            'precio': self.precio,
            'enlace': self.enlace,
            'fecha_scraping': self.fecha_scraping
        }
    
    def __repr__(self):
        return f"Product(tienda='{self.tienda}', precio=${self.precio:,.2f}, nombre='{self.nombre}')"


class AdvancedHalotMage8KScraper:
    """Advanced web scraper with Selenium support for Halot Mage 8K"""
    
    def __init__(self, use_selenium: bool = False):
        self.headers = {'User-Agent': USER_AGENT}
        self.products: List[Product] = []
        self.use_selenium = use_selenium and SELENIUM_AVAILABLE
        self.session = requests.Session()
        self.retry_count = 0
        
        if self.use_selenium and not SELENIUM_AVAILABLE:
            logger.warning("Selenium not available. Install it with: pip install selenium")
    
    def _extract_price(self, price_text: str) -> float:
        """Extract numeric price from text"""
        if not price_text:
            return 0
        
        # Remove common currency symbols and text
        price_text = (price_text.replace('$', '')
                               .replace('MXN', '')
                               .replace('Pesos', '')
                               .replace(',', '')
                               .strip())
        
        # Extract number pattern
        match = re.search(r'\d+\.?\d*', price_text)
        if match:
            try:
                return float(match.group())
            except ValueError:
                return 0
        return 0
    
    def _is_valid_product(self, nombre: str, precio: float) -> bool:
        """Validate if product meets quality criteria"""
        if not nombre or len(nombre) < MIN_NAME_LENGTH:
            return False
        if precio < MIN_PRICE or precio > MAX_PRICE:
            return False
        return True
    
    def _fetch_page(self, url: str, use_selenium: bool = False) -> Optional[BeautifulSoup]:
        """Fetch page content with retry logic"""
        for attempt in range(MAX_RETRIES):
            try:
                if use_selenium and self.use_selenium:
                    return self._fetch_with_selenium(url)
                else:
                    response = self.session.get(
                        url,
                        headers=self.headers,
                        timeout=REQUEST_TIMEOUT
                    )
                    response.raise_for_status()
                    return BeautifulSoup(response.content, 'html.parser')
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/{MAX_RETRIES} failed for {url}: {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY)
        
        logger.error(f"Failed to fetch {url} after {MAX_RETRIES} attempts")
        return None
    
    def _fetch_with_selenium(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch page using Selenium for JavaScript-heavy sites"""
        driver = None
        try:
            driver = webdriver.Chrome() if BROWSER_TYPE == 'chrome' else webdriver.Firefox()
            driver.set_page_load_timeout(REQUEST_TIMEOUT)
            driver.get(url)
            
            # Wait for content to load
            WebDriverWait(driver, IMPLICIT_WAIT).until(
                EC.presence_of_all_elements_located((By.TAG_NAME, "body"))
            )
            
            time.sleep(2)  # Additional wait for dynamic content
            return BeautifulSoup(driver.page_source, 'html.parser')
        except Exception as e:
            logger.error(f"Selenium fetch failed for {url}: {e}")
            return None
        finally:
            if driver:
                driver.quit()
    
    def search_mercado_libre_mexico(self):
        """Search in Mercado Libre Mexico"""
        logger.info("🔍 Searching Mercado Libre Mexico...")
        
        for search_term in SEARCH_TERMS[:2]:  # Use first 2 search terms
            try:
                url = f"https://listado.mercadolibre.com.mx/{search_term.replace(' ', '-')}"
                soup = self._fetch_page(url)
                
                if not soup:
                    continue
                
                # Try multiple selectors for robustness
                products_html = soup.find_all('div', {'class': 'andes-card'})
                if not products_html:
                    products_html = soup.find_all('li', {'class': 'ui-search-layout__item'})
                
                for product_elem in products_html[:RESULTS_PER_STORE]:
                    try:
                        # Extract name
                        name_elem = product_elem.find(['h2', 'h3'])
                        if not name_elem:
                            name_elem = product_elem.find('a', {'class': 'ui-search-link'})
                        
                        # Extract price
                        price_elem = product_elem.find('span', {'class': 'price-tag'})
                        if not price_elem:
                            price_elem = product_elem.find('span', {'class': 'ui-search-price'})
                        
                        # Extract link
                        link_elem = product_elem.find('a')
                        
                        if name_elem and price_elem and link_elem:
                            nombre = name_elem.get_text(strip=True)
                            precio = self._extract_price(price_elem.get_text())
                            enlace = link_elem.get('href', '')
                            
                            if self._is_valid_product(nombre, precio):
                                product = Product('Mercado Libre', nombre, precio, enlace)
                                self.products.append(product)
                                logger.debug(f"Found: {product}")
                    except Exception as e:
                        logger.debug(f"Error parsing Mercado Libre product: {e}")
                        continue
                
                logger.info(f"✅ Mercado Libre: {len([p for p in self.products if p.tienda == 'Mercado Libre'])} products found")
            except Exception as e:
                logger.error(f"❌ Error searching Mercado Libre: {e}")
    
    def search_amazon_mexico(self):
        """Search in Amazon Mexico"""
        logger.info("🔍 Searching Amazon Mexico...")
        
        try:
            url = "https://www.amazon.com.mx/s?k=halot+mage+8k+pantalla"
            soup = self._fetch_page(url, use_selenium=True)
            
            if not soup:
                return
            
            products_html = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            for product_elem in products_html[:RESULTS_PER_STORE]:
                try:
                    # Extract name
                    name_elem = product_elem.find('h2', {'class': 's-size-mini'})
                    
                    # Extract price
                    price_elem = product_elem.find('span', {'class': 'a-price-whole'})
                    
                    # Extract link
                    link_elem = product_elem.find('a', {'class': 's-no-outline'})
                    
                    if name_elem and price_elem and link_elem:
                        nombre = name_elem.get_text(strip=True)
                        precio = self._extract_price(price_elem.get_text())
                        enlace = 'https://www.amazon.com.mx' + link_elem.get('href', '')
                        
                        if self._is_valid_product(nombre, precio):
                            product = Product('Amazon México', nombre, precio, enlace)
                            self.products.append(product)
                            logger.debug(f"Found: {product}")
                except Exception as e:
                    logger.debug(f"Error parsing Amazon product: {e}")
                    continue
            
            logger.info(f"✅ Amazon México: {len([p for p in self.products if p.tienda == 'Amazon México'])} products found")
        except Exception as e:
            logger.error(f"❌ Error searching Amazon Mexico: {e}")
    
    def search_ebay_mexico(self):
        """Search in eBay Mexico"""
        logger.info("🔍 Searching eBay Mexico...")
        
        try:
            url = "https://www.ebay.com.mx/sch/i.html?_nkw=halot+mage+8k+pantalla"
            soup = self._fetch_page(url)
            
            if not soup:
                return
            
            products_html = soup.find_all('div', {'class': 's-item'})
            
            for product_elem in products_html[:RESULTS_PER_STORE]:
                try:
                    # Extract name
                    name_elem = product_elem.find('div', {'class': 's-item__title'})
                    
                    # Extract price
                    price_elem = product_elem.find('span', {'class': 's-item__price'})
                    
                    # Extract link
                    link_elem = product_elem.find('a', {'class': 's-item__link'})
                    
                    if name_elem and price_elem and link_elem:
                        nombre = name_elem.get_text(strip=True)
                        precio = self._extract_price(price_elem.get_text())
                        enlace = link_elem.get('href', '')
                        
                        if self._is_valid_product(nombre, precio):
                            product = Product('eBay México', nombre, precio, enlace)
                            self.products.append(product)
                            logger.debug(f"Found: {product}")
                except Exception as e:
                    logger.debug(f"Error parsing eBay product: {e}")
                    continue
            
            logger.info(f"✅ eBay México: {len([p for p in self.products if p.tienda == 'eBay México'])} products found")
        except Exception as e:
            logger.error(f"❌ Error searching eBay Mexico: {e}")
    
    def search_specialized_stores(self):
        """Search in specialized electronics stores"""
        logger.info("🔍 Searching specialized stores...")
        
        for store_key, store_config in STORES.items():
            if not store_config['enabled'] or store_key in ['mercado_libre', 'amazon_mexico', 'ebay_mexico']:
                continue
            
            try:
                store_name = store_config['name']
                logger.info(f"   Searching {store_name}...")
                
                # Build URL with search query
                url_base = store_config['url_base']
                url = f"{url_base}?q=halot+mage+8k"
                
                soup = self._fetch_page(url, use_selenium=store_key != 'steren')
                
                if not soup:
                    continue
                
                # Generic selectors
                products_html = soup.find_all('div', {'class': ['product', 'item', 'producto']})
                
                for product_elem in products_html[:RESULTS_PER_STORE]:
                    try:
                        # Try to find product information
                        name_elem = product_elem.find(['h2', 'h3', 'span', 'a'])
                        price_elem = product_elem.find(['span', 'div'], 
                                                     {'class': ['price', 'precio', 'amount']})
                        
                        if name_elem and price_elem:
                            nombre = name_elem.get_text(strip=True)
                            precio = self._extract_price(price_elem.get_text())
                            enlace = url
                            
                            if self._is_valid_product(nombre, precio):
                                product = Product(store_name, nombre, precio, enlace)
                                self.products.append(product)
                                logger.debug(f"Found: {product}")
                    except Exception as e:
                        logger.debug(f"Error parsing {store_name} product: {e}")
                        continue
                
                logger.info(f"✅ {store_name}: {len([p for p in self.products if p.tienda == store_name])} products found")
            except Exception as e:
                logger.error(f"❌ Error searching {store_config['name']}: {e}")
    
    def get_sorted_results(self) -> List[Product]:
        """Return products sorted by price (lowest to highest)"""
        # Remove duplicates
        if REMOVE_DUPLICATES:
            unique_products = []
            seen = set()
            for product in self.products:
                key = (product.nombre.lower(), product.precio)
                if key not in seen:
                    unique_products.append(product)
                    seen.add(key)
            products = unique_products
        else:
            products = self.products
        
        # Sort by price
        sorted_products = sorted(products, key=lambda x: x.precio)
        return sorted_products
    
    def display_results(self):
        """Display results in console"""
        results = self.get_sorted_results()
        
        if not results:
            logger.warning("❌ No products found!")
            return
        
        print("\n" + "="*120)
        print("🖥️  PANTALLA LCD UV HALOT MAGE 8K - RESULTADOS DE BÚSQUEDA EN MÉXICO".center(120))
        print("Ordenados de menor a mayor precio".center(120))
        print("="*120)
        print(f"\n📊 Total de productos encontrados: {len(results)}\n")
        
        # Create DataFrame
        data = [p.to_dict() for p in results]
        df = pd.DataFrame(data)
        
        # Display table
        print(df.to_string(index=False))
        
        # Statistics
        print("\n" + "-"*120)
        print(f"💰 Precio mínimo: ${df['precio'].min():,.2f} MXN")
        print(f"💰 Precio máximo: ${df['precio'].max():,.2f} MXN")
        print(f"💰 Precio promedio: ${df['precio'].mean():,.2f} MXN")
        print(f"📦 Total de tiendas: {df['tienda'].nunique()}")
        print("-"*120 + "\n")
        
        # Best deals per store
        print("🏆 Mejor precio por tienda:")
        for tienda in df['tienda'].unique():
            tienda_df = df[df['tienda'] == tienda]
            min_price = tienda_df['precio'].min()
            print(f"   {tienda}: ${min_price:,.2f} MXN")
    
    def save_to_csv(self, filename: str = CSV_FILENAME) -> Optional[str]:
        """Save results to CSV"""
        try:
            results = self.get_sorted_results()
            data = [p.to_dict() for p in results]
            df = pd.DataFrame(data)
            
            df.to_csv(filename, index=False, encoding=CSV_ENCODING)
            logger.info(f"✅ Results saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"❌ Error saving CSV: {e}")
            return None
    
    def save_to_json(self, filename: str = 'halot_mage8k_prices.json') -> Optional[str]:
        """Save results to JSON"""
        try:
            results = self.get_sorted_results()
            data = [p.to_dict() for p in results]
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"✅ Results saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"❌ Error saving JSON: {e}")
            return None
    
    def save_to_html(self, filename: str = HTML_FILENAME) -> Optional[str]:
        """Save results to HTML"""
        try:
            results = self.get_sorted_results()
            data = [p.to_dict() for p in results]
            df = pd.DataFrame(data)
            
            # Determine theme
            theme = 'light' if HTML_THEME == 'light' else 'dark'
            bg_color = '#ffffff' if theme == 'light' else '#1e1e1e'
            text_color = '#333333' if theme == 'light' else '#e0e0e0'
            table_header = '#007bff' if theme == 'light' else '#0056b3'
            hover_color = '#f9f9f9' if theme == 'light' else '#2a2a2a'
            
            html_content = f"""
            <!DOCTYPE html>
            <html lang="es">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Pantalla LCD UV Halot Mage 8K - Precios en México</title>
                <style>
                    * {{
                        margin: 0;
                        padding: 0;
                        box-sizing: border-box;
                    }}
                    body {{
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                        background-color: {bg_color};
                        color: {text_color};
                        padding: 20px;
                        transition: all 0.3s ease;
                    }}
                    .container {{
                        max-width: 1200px;
                        margin: 0 auto;
                        background-color: {bg_color};
                        padding: 30px;
                        border-radius: 12px;
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    }}
                    h1 {{
                        color: {table_header};
                        border-bottom: 4px solid {table_header};
                        padding-bottom: 15px;
                        margin-bottom: 20px;
                        font-size: 2em;
                    }}
                    .info-grid {{
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                        gap: 20px;
                        margin-bottom: 30px;
                    }}
                    .info-card {{
                        background: {table_header};
                        color: white;
                        padding: 20px;
                        border-radius: 8px;
                        text-align: center;
                    }}
                    .info-card h3 {{
                        font-size: 0.9em;
                        opacity: 0.9;
                        margin-bottom: 10px;
                    }}
                    .info-card .value {{
                        font-size: 1.5em;
                        font-weight: bold;
                    }}
                    table {{
                        width: 100%;
                        border-collapse: collapse;
                        margin-top: 20px;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
                    }}
                    thead {{
                        background-color: {table_header};
                        color: white;
                    }}
                    th {{
                        padding: 15px;
                        text-align: left;
                        font-weight: 600;
                        letter-spacing: 0.5px;
                    }}
                    td {{
                        padding: 12px 15px;
                        border-bottom: 1px solid #ddd;
                    }}
                    tbody tr {{
                        transition: background-color 0.2s ease;
                    }}
                    tbody tr:hover {{
                        background-color: {hover_color};
                    }}
                    .precio {{
                        font-weight: bold;
                        color: #28a745;
                        font-size: 1.1em;
                    }}
                    .tienda {{
                        background-color: {table_header};
                        color: white;
                        padding: 6px 12px;
                        border-radius: 20px;
                        font-size: 0.85em;
                        font-weight: 600;
                        display: inline-block;
                    }}
                    .link {{
                        color: {table_header};
                        text-decoration: none;
                        font-weight: 500;
                        transition: all 0.2s ease;
                    }}
                    .link:hover {{
                        text-decoration: underline;
                    }}
                    .footer {{
                        margin-top: 30px;
                        padding-top: 20px;
                        border-top: 1px solid #ddd;
                        text-align: center;
                        color: #666;
                        font-size: 0.9em;
                    }}
                    @media (max-width: 768px) {{
                        .container {{
                            padding: 15px;
                        }}
                        h1 {{
                            font-size: 1.5em;
                        }}
                        table {{
                            font-size: 0.9em;
                        }}
                        th, td {{
                            padding: 10px;
                        }}
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🖥️ Pantalla LCD UV Halot Mage 8K</h1>
                    
                    <div class="info-grid">
                        <div class="info-card">
                            <h3>Total de productos</h3>
                            <div class="value">{len(df)}</div>
                        </div>
                        <div class="info-card">
                            <h3>Precio mínimo</h3>
                            <div class="value">${df['precio'].min():,.2f}</div>
                        </div>
                        <div class="info-card">
                            <h3>Precio máximo</h3>
                            <div class="value">${df['precio'].max():,.2f}</div>
                        </div>
                        <div class="info-card">
                            <h3>Precio promedio</h3>
                            <div class="value">${df['precio'].mean():,.2f}</div>
                        </div>
                    </div>
                    
                    <table>
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Tienda</th>
                                <th>Producto</th>
                                <th>Precio (MXN)</th>
                                <th>Enlace</th>
                            </tr>
                        </thead>
                        <tbody>
            """
            
            for idx, (_, row) in enumerate(df.iterrows(), 1):
                html_content += f"""
                            <tr>
                                <td>{idx}</td>
                                <td><span class="tienda">{row['tienda']}</span></td>
                                <td>{row['nombre']}</td>
                                <td class="precio">${row['precio']:,.2f}</td>
                                <td><a class="link" href="{row['enlace']}" target="_blank">🔗 Ver</a></td>
                            </tr>
                """
            
            html_content += f"""
                        </tbody>
                    </table>
                    
                    <div class="footer">
                        <p>
                            <strong>Fecha de búsqueda:</strong> {datetime.now().strftime("%d/%m/%Y a las %H:%M:%S")}<br>
                            <strong>Tiendas buscadas:</strong> {len(df['tienda'].unique())}<br>
                            <em>Hecho con ❤️ by Halot Mage 8K Scraper</em>
                        </p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            with open(filename, 'w', encoding=HTML_ENCODING) as f:
                f.write(html_content)
            
            logger.info(f"✅ Results saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"❌ Error saving HTML: {e}")
            return None


def main():
    """Main execution"""
    logger.info("="*60)
    logger.info("🚀 Starting Halot Mage 8K Advanced Web Scraper")
    logger.info("="*60)
    
    # Initialize scraper
    scraper = AdvancedHalotMage8KScraper(use_selenium=HEADLESS_BROWSER)
    
    # Run searches
    logger.info("\n📍 Starting searches in Mexican online stores...")
    start_time = time.time()
    
    scraper.search_mercado_libre_mexico()
    scraper.search_amazon_mexico()
    scraper.search_ebay_mexico()
    scraper.search_specialized_stores()
    
    elapsed_time = time.time() - start_time
    
    # Display and export results
    scraper.display_results()
    
    # Save files
    logger.info("\n💾 Saving results...")
    files_created = []
    
    if OUTPUT_FORMAT.get('csv'):
        files_created.append(scraper.save_to_csv())
    if OUTPUT_FORMAT.get('html'):
        files_created.append(scraper.save_to_html())
    if OUTPUT_FORMAT.get('json'):
        files_created.append(scraper.save_to_json())
    
    # Summary
    print("\n" + "="*120)
    print("✅ SCRAPING COMPLETADO".center(120))
    print("="*120)
    print(f"\n📋 Resumen:")
    print(f"   • Tiempo total: {elapsed_time:.2f} segundos")
    print(f"   • Productos encontrados: {len(scraper.get_sorted_results())}")
    print(f"   • Tiendas consultadas: {len(set(p.tienda for p in scraper.products))}")
    print(f"\n📁 Archivos generados:")
    for file in files_created:
        if file:
            print(f"   ✓ {file}")
    print("\n" + "="*120 + "\n")
    
    logger.info("✅ Scraper finished successfully!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("⚠️  Scraper interrupted by user")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
