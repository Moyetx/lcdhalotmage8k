# 🖥️ Scraper - Pantalla LCD UV Halot Mage 8K

**Web scraper que busca y compara precios de pantallas LCD UV para la impresora 3D Halot Mage 8K en tiendas mexicanas.**

Automatiza la búsqueda en múltiples plataformas y te devuelve los resultados ordenados de **menor a mayor precio**.

---

## 📋 Tabla de Contenidos

- [Características](#características)
- [Requisitos](#requisitos)
- [Instalación rápida](#instalación-rápida)
- [Uso básico](#uso-básico)
- [Archivos generados](#archivos-generados)
- [Opciones avanzadas](#opciones-avanzadas)
- [Solución de problemas](#solución-de-problemas)
- [Mejoras futuras](#mejoras-futuras)

---

## ✨ Características

✅ **Búsqueda en múltiples tiendas:**
  - Mercado Libre México
  - Amazon México
  - eBay México
  - Steren
  - Elektra
  - Best Buy México

✅ **Ordenamiento automático** de menor a mayor precio

✅ **Exportación a múltiples formatos:**
  - CSV (para Excel/análisis)
  - HTML (reporte visual interactivo)
  - Consola (visualización inmediata)

✅ **Extracción de información:**
  - Nombre del producto
  - Precio
  - Enlace directo
  - Tienda

✅ **Manejo de errores robusto** con reintentos automáticos

✅ **Logging detallado** para debugging

---

## 🔧 Requisitos

### Sistema operativo
- Windows, macOS o Linux

### Software
- **Python 3.8 o superior**
  
Para verificar si tienes Python instalado:
```bash
python --version
```

Si no tienes Python, descárgalo desde: https://www.python.org/downloads/

---

## ⚡ Instalación Rápida

### Paso 1: Descarga el repositorio

**Opción A: Usando Git (recomendado)**
```bash
git clone https://github.com/Moyetx/lcdhalotmage8k.git
cd lcdhalotmage8k
```

**Opción B: Descarga manual**
1. Ve a https://github.com/Moyetx/lcdhalotmage8k
2. Haz clic en verde **Code** → **Download ZIP**
3. Extrae la carpeta
4. Abre una terminal en la carpeta

### Paso 2: Instala las dependencias

```bash
pip install -r requirements.txt
```

**¿Qué instala?**
- `requests` - descargar páginas web
- `beautifulsoup4` - extraer datos del HTML
- `pandas` - procesar datos
- `selenium` - (opcional) para sitios con JavaScript

---

## 🚀 Uso Básico

### Opción 1: Scraper Rápido (Recomendado)

```bash
python scraper_halot_mage8k.py
```

**Esto hace:**
1. Busca en todas las tiendas
2. Muestra resultados en la consola
3. Genera archivos CSV e HTML
4. Toma aproximadamente 30-60 segundos

**Salida esperada:**
```
====================================================================================================
PANTALLA LCD UV HALOT MAGE 8K - RESULTADOS DE BÚSQUEDA
Ordenados de menor a mayor precio
====================================================================================================

Total de productos encontrados: 15

       tienda              nombre  precio                     enlace
Mercado Libre   Pantalla LCD UV 8K 2499.99  https://ejemplo.com/producto
 Amazon México  LCD UV Screen 8K     3299.00  https://amazon.com/ejemplo
  eBay México   Halot Mage Screen   4599.99  https://ebay.com.mx/ejemplo

----------------------------------------------------------------------------------------------------
Precio mínimo: $2,499.99 MXN
Precio máximo: $4,599.99 MXN
Precio promedio: $3,466.33 MXN
----------------------------------------------------------------------------------------------------
```

### Opción 2: Scraper Avanzado (con Selenium)

Para sitios que requieren JavaScript:

```bash
python advanced_scraper.py
```

**Diferencias:**
- Más lento pero más preciso
- Soporta sitios dinámicos
- Mejor manejo de errores
- Más logs detallados

---

## 📁 Archivos Generados

Después de ejecutar, encontrarás:

### 1. **halot_mage8k_prices.csv**
Tabla de datos para análisis en Excel:
```
tienda,nombre,precio,enlace,fecha_scraping
Mercado Libre,Pantalla LCD UV 8K,2499.99,https://...,2026-07-14 20:30:00
Amazon México,Screen LCD 8K,3299.00,https://...,2026-07-14 20:31:00
```

**Cómo abrir:**
- Windows: Doble clic
- Mac: Doble clic
- Excel: Importar como tabla

### 2. **halot_mage8k_prices.html**
Reporte visual e interactivo en navegador

**Cómo abrir:**
```bash
# Windows
start halot_mage8k_prices.html

# macOS
open halot_mage8k_prices.html

# Linux
xdg-open halot_mage8k_prices.html
```

O simplemente haz doble clic en el archivo desde el Explorador.

### 3. **scraper.log**
Registro detallado de todas las operaciones (para debugging)

---

## ⚙️ Opciones Avanzadas

### Personalizar la búsqueda

Edita `config.py`:

```python
# Cambiar número de resultados por tienda
RESULTS_PER_STORE = 50  # por defecto es 20

# Cambiar rango de precios
PRICE_RANGE = {
    'min': 2000,   # mínimo
    'max': 5000    # máximo
}

# Habilitar/deshabilitar tiendas
STORES = {
    'mercado_libre': {
        'enabled': True,   # cambiar a False para deshabilitar
    },
    'amazon_mexico': {
        'enabled': True,
    },
    # ...
}

# Cambiar términos de búsqueda
SEARCH_TERMS = [
    "halot mage 8k pantalla",
    "halot mage 8k lcd",
    "pantalla lcd uv halot mage"
]
```

### Usar desde Python (no desde terminal)

```python
from scraper_halot_mage8k import HalotMage8KScraper

# Crear scraper
scraper = HalotMage8KScraper()

# Buscar en tiendas
scraper.search_mercado_libre_mexico()
scraper.search_amazon_mexico()
scraper.search_ebay_mexico()

# Obtener resultados ordenados
resultados = scraper.get_sorted_results()

# Ver primeros 5
for producto in resultados[:5]:
    print(f"{producto['tienda']}: ${producto['precio']} - {producto['nombre']}")

# Guardar archivos
scraper.save_to_csv('mis_resultados.csv')
scraper.save_to_html('mis_resultados.html')
```

### Ejecutar automáticamente cada día

#### Windows (Tareas programadas)

1. Presiona `Win + R`
2. Escribe `taskschd.msc` y Enter
3. Clic en "Crear tarea básica"
4. Nombre: "HalotScraper"
5. En "Acciones" → Programa: `python.exe`
6. Argumentos: `C:\ruta\a\scraper_halot_mage8k.py`
7. Establecer hora en "Desencadenadores"

#### macOS/Linux (Cron)

```bash
# Editar crontab
crontab -e

# Agregar esta línea (ejecutar diariamente a las 10 AM)
0 10 * * * cd /ruta/proyecto && python scraper_halot_mage8k.py >> scraper.log 2>&1
```

---

## 🐛 Solución de Problemas

### Error: "No module named 'requests'"

**Solución:** Instala las dependencias
```bash
pip install -r requirements.txt
```

### Error: "Connection timeout"

**Solución:** Una o más tiendas no responden. Intenta:
1. Verifica tu conexión a Internet
2. Espera un minuto y vuelve a intentar
3. Deshabilita una tienda en `config.py`

### Error: "No products found!"

**Solución:**
1. Las tiendas pueden haber cambiado su estructura HTML
2. Intenta actualizar los selectores CSS en el código
3. Usa el scraper avanzado (selenium) que es más flexible

### El HTML se ve mal

**Solución:** Abre en un navegador diferente (Chrome, Firefox, Edge)

### Tarda mucho tiempo

**Solución:**
1. Reduce `RESULTS_PER_STORE` en `config.py`
2. Deshabilita tiendas que no necesites
3. Aumenta `REQUEST_TIMEOUT` si es problema de conexión lenta

### ¿Cómo veo los logs?

```bash
# Ver logs en tiempo real
tail -f scraper.log

# O simplemente abre el archivo scraper.log en un editor
```

---

## 📊 Entender los Resultados

### Tabla de resultados

| Columna | Significado |
|---------|-----------|
| **tienda** | Dónde comprar |
| **nombre** | Descripción del producto |
| **precio** | Costo en MXN (pesos) |
| **enlace** | URL para comprar |
| **fecha_scraping** | Cuándo se extrajo la info |

### Estadísticas

```
Precio mínimo: $2,499.99 MXN  → La mejor opción
Precio máximo: $4,599.99 MXN  → La más cara
Precio promedio: $3,466.33 MXN → Para referencia
```

---

## 🔗 Información sobre Halot Mage 8K

### ¿Qué es?
Impresora 3D UV LCD de alta resolución para modelos detallados.

### ¿Por qué cambiar la pantalla?
- La pantalla LCD se desgasta después de 600-800 horas de uso
- Es el componente clave para la calidad de impresión
- El reemplazo es más económico que comprar otra impresora

### Especificaciones típicas
- **Resolución:** 3840 x 2160 píxeles (4K+)
- **Tamaño:** ~7.4 pulgadas
- **Tecnología:** LCD UV
- **Voltaje:** 24V DC
- **Compatible:** Resinas UV estándar

### Precio promedio
- Rango típico: $2,500 - $4,500 MXN
- Tiempo de entrega: 3-7 días (Mercado Libre), 1-2 semanas (Amazon)

---

## 📈 Mejoras Futuras

- [ ] Notificaciones por email cuando el precio baja
- [ ] Histórico de precios (base de datos)
- [ ] Gráficos de tendencias
- [ ] Bot de Telegram para alertas
- [ ] Interfaz web (Flask/Django)
- [ ] API REST
- [ ] Comparador visual de precios

---

## 📝 Licencia

Este proyecto está bajo licencia **MIT**. Puedes usarlo libremente.

---

## 🤝 Contribuciones

¿Encontraste un bug o tienes una idea? ¡Colabora!

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/mejora`)
3. Commit tus cambios (`git commit -m 'Agregué mejora'`)
4. Push (`git push origin feature/mejora`)
5. Abre un Pull Request

---

## ❓ Preguntas Frecuentes

**P: ¿Es legal hacer web scraping?**
R: Sí, mientras respetes los términos de servicio de cada tienda. Este proyecto solo lee información pública.

**P: ¿Cuánto tarda en ejecutarse?**
R: Aproximadamente 30-60 segundos según tu conexión.

**P: ¿Puedo cambiar el producto a buscar?**
R: Sí, edita `SEARCH_TERMS` en `config.py`.

**P: ¿Los precios están actualizados?**
R: Sí, cada vez que ejecutas el scraper obtiene datos en tiempo real.

**P: ¿Necesito una VPN?**
R: No, pero si las tiendas te bloquean por muchas solicitudes, puedes usar una.

**P: ¿Funciona en Mac/Linux?**
R: Sí, funciona en cualquier sistema con Python 3.8+.

---

## 📞 Soporte

Si necesitas ayuda:
1. Revisa la sección "Solución de problemas"
2. Abre un Issue en GitHub
3. Revisa los logs en `scraper.log`

---

## ⭐ Si te fue útil

Por favor deja una ⭐ en GitHub para apoyar el proyecto:
https://github.com/Moyetx/lcdhalotmage8k

---

**Hecho con ❤️ para la comunidad de impresoras 3D UV**

Última actualización: 2026-07-14
