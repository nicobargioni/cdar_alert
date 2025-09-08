CEDEARS = {
    'tecnologia': [
        {
            'ticker': 'AAPL',
            'byma': 'AAPL',
            'nombre': 'Apple',
            'descripcion': 'iPhone, servicios y ecosistema hardware+software premium',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'MSFT',
            'byma': 'MSFT',
            'nombre': 'Microsoft',
            'descripcion': 'Nube (Azure), Windows, Office e IA empresarial',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'NVDA',
            'byma': 'NVDA',
            'nombre': 'NVIDIA',
            'descripcion': 'GPUs y plataforma de cómputo para IA y data centers',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'AMZN',
            'byma': 'AMZN',
            'nombre': 'Amazon',
            'descripcion': 'E-commerce global y nube (AWS)',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'GOOGL',
            'byma': 'GOOGL',
            'nombre': 'Alphabet/Google',
            'descripcion': 'Buscador, YouTube, publicidad e IA (Gemini)',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'META',
            'byma': 'META',
            'nombre': 'Meta',
            'descripcion': 'Facebook/Instagram/WhatsApp y ads; apuesta a IA y realidad mixta',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'AMD',
            'byma': 'AMD',
            'nombre': 'AMD',
            'descripcion': 'CPUs/GPUs para PC, servidores e IA',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'TSLA',
            'byma': 'TSLA',
            'nombre': 'Tesla',
            'descripcion': 'Autos eléctricos, software de conducción y energía',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'MELI',
            'byma': 'MELI',
            'nombre': 'MercadoLibre',
            'descripcion': 'E-commerce y fintech líder en LatAm (Mercado Pago)',
            'sector': 'Tecnología'
        },
        {
            'ticker': 'GLOB',
            'byma': 'GLOB',
            'nombre': 'Globant',
            'descripcion': 'Servicios de software y transformación digital',
            'sector': 'Tecnología'
        }
    ],
    'salud': [
        {
            'ticker': 'JNJ',
            'byma': 'JNJ',
            'nombre': 'Johnson & Johnson',
            'descripcion': 'Dispositivos médicos, pharma y consumo salud',
            'sector': 'Salud'
        },
        {
            'ticker': 'PFE',
            'byma': 'PFE',
            'nombre': 'Pfizer',
            'descripcion': 'Farmacéutica global (vacunas, terapias)',
            'sector': 'Salud'
        }
    ],
    'consumo_defensivo': [
        {
            'ticker': 'KO',
            'byma': 'KO',
            'nombre': 'Coca-Cola',
            'descripcion': 'Bebidas no alcohólicas icónicas y red global',
            'sector': 'Consumo Defensivo'
        },
        {
            'ticker': 'PG',
            'byma': 'PG',
            'nombre': 'Procter & Gamble',
            'descripcion': 'Marcas de consumo masivo (hogar, higiene)',
            'sector': 'Consumo Defensivo'
        },
        {
            'ticker': 'WMT',
            'byma': 'WMT',
            'nombre': 'Walmart',
            'descripcion': 'Retail físico+online a escala mundial',
            'sector': 'Consumo Defensivo'
        }
    ],
    'energia_materias': [
        {
            'ticker': 'XOM',
            'byma': 'XOM',
            'nombre': 'Exxon Mobil',
            'descripcion': 'Petróleo y gas integrados; fuerte flujo y dividendos',
            'sector': 'Energía'
        },
        {
            'ticker': 'CVX',
            'byma': 'CVX',
            'nombre': 'Chevron',
            'descripcion': 'Petrolera integrada con foco en disciplina de capital',
            'sector': 'Energía'
        },
        {
            'ticker': 'VALE',
            'byma': 'VALE',
            'nombre': 'Vale',
            'descripcion': 'Minera brasileña (hierro, níquel y metales)',
            'sector': 'Materias Primas'
        },
        {
            'ticker': 'PBR',
            'byma': 'PBR',
            'nombre': 'Petrobras',
            'descripcion': 'Petrolera brasileña con producción costa afuera',
            'sector': 'Energía'
        },
        {
            'ticker': 'GOLD',
            'byma': 'GOLD',
            'nombre': 'Barrick Gold',
            'descripcion': 'Minera global de oro y cobre',
            'sector': 'Materias Primas'
        }
    ],
    'financiero': [
        {
            'ticker': 'JPM',
            'byma': 'JPM',
            'nombre': 'JPMorgan',
            'descripcion': 'Banco global líder en banca corporativa y mercados',
            'sector': 'Financiero'
        },
        {
            'ticker': 'BRK.B',
            'byma': 'BRKB',
            'nombre': 'Berkshire Hathaway',
            'descripcion': 'Holding de Buffett (seguros, energía, consumo)',
            'sector': 'Financiero'
        },
        {
            'ticker': 'BAC',
            'byma': 'BAC',
            'nombre': 'Bank of America',
            'descripcion': 'Banca de consumo y corporativa global',
            'sector': 'Financiero'
        },
        {
            'ticker': 'C',
            'byma': 'C',
            'nombre': 'Citigroup',
            'descripcion': 'Banca institucional y servicios financieros internacionales',
            'sector': 'Financiero'
        },
        {
            'ticker': 'GS',
            'byma': 'GS',
            'nombre': 'Goldman Sachs',
            'descripcion': 'Banca de inversión y gestión de activos',
            'sector': 'Financiero'
        }
    ]
}

def get_all_cedears():
    """Obtiene todos los CEDEARs de todos los sectores"""
    all_cedears = []
    for sector_cedears in CEDEARS.values():
        all_cedears.extend(sector_cedears)
    return all_cedears

def get_cedear_by_ticker(ticker):
    """Busca un CEDEAR por su ticker"""
    for cedear in get_all_cedears():
        if cedear['ticker'] == ticker or cedear['byma'] == ticker:
            return cedear
    return None