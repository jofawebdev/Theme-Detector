import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# CMS detection patterns with priorities
CMS_DETECTORS = [
    ('Shopify', re.compile(r'shopify|cdn\.shopify\.com', re.I)),
    ('Magento', re.compile(r'magento|/skin/frontend/|/js/mage/', re.I)),
    ('Wix', re.compile(r'wix\.com|static\.parastorage\.com', re.I)),
    ('Squarespace', re.compile(r'squarespace|static\.squarespace\.com', re.I)),
    ('Webflow', re.compile(r'webflow|assets\.website-files\.com', re.I)),
    ('Blogger', re.compile(r'blogger|blogspot', re.I)),
    ('Ghost', re.compile(r'ghost|ghost\.org', re.I)),
    ('TYPO3', re.compile(r'typo3|typo3conf', re.I)),
    ('PrestaShop', re.compile(r'prestashop|prestashop\.js', re.I)),
    ('OpenCart', re.compile(r'opencart|catalog/view/theme', re.I)),
    ('BigCommerce', re.compile(r'bigcommerce\.com|bcapi', re.I)),
    ('HubSpot CMS', re.compile(r'hs-scripts\.com|hs-analytics\.net', re.I)),
    ('Concrete5', re.compile(r'concrete5|concrete5\.org', re.I)),
    ('Craft CMS', re.compile(r'craftcms|/craft/app/', re.I)),
    ('ExpressionEngine', re.compile(r'expressionengine|exp:channel:', re.I)),
    ('Duda', re.compile(r'dudamobile\.com|duda', re.I)),
    ('Weebly', re.compile(r'weebly\.com|weebly', re.I)),
    ('WordPress', re.compile(r'/wp-content/|wp-includes|wordpress', re.I)),
    ('Joomla', re.compile(r'joomla|media/system/js/', re.I)),
    ('Drupal', re.compile(r'drupal|/sites/default/', re.I)),
]

# Theme detection patterns by CMS
THEME_PATTERNS = {
    'WordPress': re.compile(r'/themes/([^/]+)/'),
    'Joomla': re.compile(r'/templates/([^/]+)/'),
    'Drupal': re.compile(r'/themes/([^/]+)/'),
    'Magento': re.compile(r'/skin/frontend/([^/]+)/'),
    'OpenCart': re.compile(r'/catalog/view/theme/([^/]+)/'),
    'PrestaShop': re.compile(r'/themes/([^/]+)/'),
    'TYPO3': re.compile(r'/typo3conf/ext/([^/]+)/'),
    'Ghost': re.compile(r'/assets/built/([^/]+)\.css'),
    'HubSpot CMS': re.compile(r'/hs_([^/]+)_theme\.css'),
}

# Plugin detection patterns by CMS
PLUGIN_PATTERNS = {
    'WordPress': re.compile(r'/plugins/([^/]+)/'),
    'Joomla': re.compile(r'/plugins/([^/]+)/'),
    'Drupal': re.compile(r'/modules/([^/]+)/'),
    'Magento': re.compile(r'/app/code/([^/]+)/'),
    'Shopify': re.compile(r'//cdn\.shopify\.com/s/files/.*?/([^/]+)\.js'),
    'PrestaShop': re.compile(r'/modules/([^/]+)/'),
    'OpenCart': re.compile(r'/extension/([^/]+)/'),
    'TYPO3': re.compile(r'/typo3conf/ext/([^/]+)/'),
    'HubSpot CMS': re.compile(r'/hs_([^/]+)_module\.js'),
}

def fetch_html(url):
    """Fetch HTML content from a URL"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.text
    except (requests.RequestException, ValueError):
        return None

def detect_cms(html, url):
    """Detect CMS platform from HTML content or URL"""
    # Combine HTML and URL for detection
    content = html + " " + url
    
    # Check for Shopify first (common pattern)
    if re.search(r'shopify|cdn\.shopify\.com', content, re.I):
        return 'Shopify'
    
    # Check other CMS platforms
    for cms, pattern in CMS_DETECTORS:
        if pattern.search(content):
            return cms
            
    return 'Unknown'

def detect_theme(html, cms):
    """Detect theme based on CMS platform"""
    if cms in THEME_PATTERNS:
        pattern = THEME_PATTERNS[cms]
        soup = BeautifulSoup(html, 'html.parser')
        
        # Check CSS links first
        for link in soup.find_all('link', rel='stylesheet'):
            href = link.get('href', '')
            match = pattern.search(href)
            if match:
                return match.group(1)
        
        # Check script tags as fallback
        for script in soup.find_all('script', src=True):
            src = script.get('src', '')
            match = pattern.search(src)
            if match:
                return match.group(1)
    
    return 'Unknown'

def detect_plugins(html, cms):
    """Detect plugins/extensions based on CMS platform"""
    plugins = set()
    soup = BeautifulSoup(html, 'html.parser')
    
    if cms in PLUGIN_PATTERNS:
        pattern = PLUGIN_PATTERNS[cms]
        
        # Check script tags
        for script in soup.find_all('script', src=True):
            match = pattern.search(script['src'])
            if match:
                plugins.add(match.group(1))
        
        # Check link tags
        for link in soup.find_all('link', href=True):
            match = pattern.search(link['href'])
            if match:
                plugins.add(match.group(1))
    
    # Special cases
    if cms == 'WordPress':
        # Check generator meta tag
        generator = soup.find('meta', attrs={'name': 'generator'})
        if generator and 'WordPress' in generator.get('content', ''):
            plugins.add('WordPress Core')
    
    return list(plugins)

def scan_website(url):
    """Main function to scan a website"""
    html = fetch_html(url)
    if not html:
        return None
    
    cms = detect_cms(html, url)
    theme = detect_theme(html, cms)
    plugins = detect_plugins(html, cms)
    
    return {
        'cms': cms,
        'theme': theme,
        'plugins': plugins
    }