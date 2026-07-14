"""
Web Scraper for Halot Mage 8K LCD UV Panel
Searches for replacement LCD UV panels in Mexican online stores
Orders results from lowest to highest price
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class HalotMage8KScraper:
    """Web scraper for Halot Mage 8K LCD UV panel replacement parts in Mexico"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.products = []
    
    def search_mercado_libre_mexico(self):
        """Search in Mercado Libre Mexico"""
        logger.info("Searching Mercado Libre Mexico...")
        try:
            url = "https://listado.mercadolibre.com.mx/halot-mage-8k-pantalla"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products_html = soup.find_all('div', {'class': 'andes-card'})
            
            for product in products_html[:20]:  # Limit to 20 results
                try:
                    name = product.find('h2')
                    price = product.find('span', {'class': 'price-tag'})
                    link = product.find('a', {'class': 'item-link'})
                    
                    if name and price and link:
                        product_info = {
                            'tienda': 'Mercado Libre',
                            'nombre': name.get_text(strip=True),
                            'precio': self._extract_price(price.get_text()),
                            'enlace': link.get('href'),
                            'fecha_scraping': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        self.products.append(product_info)
                except Exception as e:
                    logger.warning(f"Error parsing product: {e}")
                    
        except Exception as e:
            logger.error(f"Error searching Mercado Libre: {e}")
    
    def search_amazon_mexico(self):
        """Search in Amazon Mexico"""
        logger.info("Searching Amazon Mexico...")
        try:
            # Note: Amazon may require more sophisticated scraping
            url = "https://www.amazon.com.mx/s?k=halot+mage+8k+pantalla"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products_html = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            for product in products_html[:20]:
                try:
                    name = product.find('h2')
                    price = product.find('span', {'class': 'a-price-whole'})
                    link = product.find('a', {'class': 'a-link-normal'})
                    
                    if name and price and link:
                        product_info = {
                            'tienda': 'Amazon México',
                            'nombre': name.get_text(strip=True),
                            'precio': self._extract_price(price.get_text()),
                            'enlace': 'https://www.amazon.com.mx' + link.get('href', ''),
                            'fecha_scraping': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        self.products.append(product_info)
                except Exception as e:
                    logger.warning(f"Error parsing Amazon product: {e}")
                    
        except Exception as e:
            logger.error(f"Error searching Amazon Mexico: {e}")
    
    def search_ebay_mexico(self):
        """Search in eBay Mexico"""
        logger.info("Searching eBay Mexico...")
        try:
            url = "https://www.ebay.com.mx/sch/i.html?_nkw=halot+mage+8k+pantalla"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products_html = soup.find_all('div', {'class': 's-item'})
            
            for product in products_html[:20]:
                try:
                    name = product.find('div', {'class': 's-item__title'})
                    price = product.find('span', {'class': 's-item__price'})
                    link = product.find('a', {'class': 's-item__link'})
                    
                    if name and price and link:
                        product_info = {
                            'tienda': 'eBay México',
                            'nombre': name.get_text(strip=True),
                            'precio': self._extract_price(price.get_text()),
                            'enlace': link.get('href'),
                            'fecha_scraping': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        self.products.append(product_info)
                except Exception as e:
                    logger.warning(f"Error parsing eBay product: {e}")
                    
        except Exception as e:
            logger.error(f"Error searching eBay Mexico: {e}")
    
    def search_tiendas_especializadas(self):
        """Search in specialized electronics stores"""
        logger.info("Searching specialized electronics stores...")
        
        stores = [
            {
                'name': 'Steren',
                'url': 'https://www.steren.com.mx/buscar?q=halot+mage+8k'
            },
            {
                'name': 'Elektra',
                'url': 'https://www.elektra.com.mx/search?searchTerm=halot+mage+8k'
            },
            {
                'name': 'Best Buy México',
                'url': 'https://www.bestbuy.com.mx/search?q=halot+mage+8k'
            }
        ]
        
        for store in stores:
            try:
                response = requests.get(store['url'], headers=self.headers, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                # Generic approach - adjust selectors based on actual page structure
                products_html = soup.find_all('div', {'class': ['product', 'item']})
                
                for product in products_html[:10]:
                    try:
                        name_elem = product.find(['h2', 'h3', 'span'], {'class': 'name'})
                        price_elem = product.find(['span', 'div'], {'class': 'price'})
                        
                        if name_elem and price_elem:
                            product_info = {
                                'tienda': store['name'],
                                'nombre': name_elem.get_text(strip=True),
                                'precio': self._extract_price(price_elem.get_text()),
                                'enlace': store['url'],
                                'fecha_scraping': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            }
                            self.products.append(product_info)
                    except Exception as e:
                        logger.warning(f"Error parsing {store['name']} product: {e}")
                        
            except Exception as e:
                logger.error(f"Error searching {store['name']}: {e}")
    
    @staticmethod
    def _extract_price(price_text):
        """Extract numeric price from text"""
        import re
        # Remove common currency symbols and extract numbers
        price_text = price_text.replace('$', '').replace('MXN', '').strip()
        match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', ''))
        if match:
            try:
                return float(match.group())
            except ValueError:
                return 0
        return 0
    
    def get_sorted_results(self):
        """Return products sorted by price (lowest to highest)"""
        # Filter out products with price 0 (failed to extract)
        valid_products = [p for p in self.products if p['precio'] > 0]
        
        # Remove duplicates based on nombre
        unique_products = []
        seen = set()
        for product in valid_products:
            key = product['nombre'].lower()
            if key not in seen:
                unique_products.append(product)
                seen.add(key)
        
        # Sort by price
        sorted_products = sorted(unique_products, key=lambda x: x['precio'])
        return sorted_products
    
    def save_to_csv(self, filename='halot_mage8k_prices.csv'):
        """Save results to CSV file"""
        try:
            df = pd.DataFrame(self.get_sorted_results())
            df.to_csv(filename, index=False, encoding='utf-8')
            logger.info(f"Results saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")
            return None
    
    def save_to_html(self, filename='halot_mage8k_prices.html'):
        """Save results to HTML file"""
        try:
            df = pd.DataFrame(self.get_sorted_results())
            
            html_content = f"""
            <!DOCTYPE html>
            <html lang="es">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Pantalla LCD UV Halot Mage 8K - Precios en México</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        margin: 20px;
                        background-color: #f5f5f5;
                    }}
                    .container {{
                        max-width: 1000px;
                        margin: 0 auto;
                        background-color: white;
                        padding: 20px;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    }}
                    h1 {{
                        color: #333;
                        border-bottom: 3px solid #007bff;
                        padding-bottom: 10px;
                    }}
                    table {{
                        width: 100%;
                        border-collapse: collapse;
                        margin-top: 20px;
                    }}
                    th {{
                        background-color: #007bff;
                        color: white;
                        padding: 12px;
                        text-align: left;
                        border-bottom: 2px solid #0056b3;
                    }}
                    td {{
                        padding: 10px;
                        border-bottom: 1px solid #ddd;
                    }}
                    tr:hover {{
                        background-color: #f9f9f9;
                    }}
                    .price {{
                        font-weight: bold;
                        color: #28a745;
                        font-size: 1.1em;
                    }}
                    .tienda {{
                        background-color: #e7f3ff;
                        padding: 3px 8px;
                        border-radius: 4px;
                        font-weight: bold;
                    }}
                    .link {{
                        color: #007bff;
                        text-decoration: none;
                    }}
                    .link:hover {{
                        text-decoration: underline;
                    }}
                    .info {{
                        color: #666;
                        font-size: 0.9em;
                        margin-top: 10px;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🖥️ Pantalla LCD UV Halot Mage 8K - Precios en México</h1>
                    <p class="info">
                        <strong>Fecha de búsqueda:</strong> {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}<br>
                        <strong>Total de productos encontrados:</strong> {len(df)}<br>
                        <strong>Precio mínimo:</strong> ${df['precio'].min():,.2f} MXN<br>
                        <strong>Precio máximo:</strong> ${df['precio'].max():,.2f} MXN<br>
                        <strong>Precio promedio:</strong> ${df['precio'].mean():,.2f} MXN
                    </p>
                    <table>
                        <thead>
                            <tr>
                                <th>Tienda</th>
                                <th>Producto</th>
                                <th>Precio (MXN)</th>
                                <th>Enlace</th>
                            </tr>
                        </thead>
                        <tbody>
            """
            
            for _, row in df.iterrows():
                html_content += f"""
                            <tr>
                                <td><span class="tienda">{row['tienda']}</span></td>
                                <td>{row['nombre']}</td>
                                <td class="price">${row['precio']:,.2f}</td>
                                <td><a class="link" href="{row['enlace']}" target="_blank">Ver producto</a></td>
                            </tr>
                """
            
            html_content += """
                        </tbody>
                    </table>
                </div>
            </body>
            </html>
            """
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"Results saved to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving HTML: {e}")
            return None
    
    def display_results(self):
        """Display results in the console"""
        results = self.get_sorted_results()
        
        if not results:
            logger.warning("No products found!")
            return
        
        print("\n" + "="*100)
        print("PANTALLA LCD UV HALOT MAGE 8K - RESULTADOS DE BÚSQUEDA")
        print("Ordenados de menor a mayor precio")
        print("="*100)
        print(f"\nTotal de productos encontrados: {len(results)}\n")
        
        df = pd.DataFrame(results)
        print(df.to_string(index=False))
        
        print("\n" + "-"*100)
        print(f"Precio mínimo: ${df['precio'].min():,.2f} MXN")
        print(f"Precio máximo: ${df['precio'].max():,.2f} MXN")
        print(f"Precio promedio: ${df['precio'].mean():,.2f} MXN")
        print("-"*100 + "\n")


def main():
    """Main execution function"""
    logger.info("Starting Halot Mage 8K LCD UV panel scraper for Mexico...")
    
    scraper = HalotMage8KScraper()
    
    # Execute searches
    scraper.search_mercado_libre_mexico()
    scraper.search_amazon_mexico()
    scraper.search_ebay_mexico()
    scraper.search_tiendas_especializadas()
    
    # Display results
    scraper.display_results()
    
    # Save results
    csv_file = scraper.save_to_csv()
    html_file = scraper.save_to_html()
    
    logger.info("Scraping completed!")
    print(f"\n✅ Archivos generados:")
    print(f"   - CSV: {csv_file}")
    print(f"   - HTML: {html_file}")


if __name__ == "__main__":
    main()
