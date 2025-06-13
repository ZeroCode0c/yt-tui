"""
Analizador y limpiador de URLs de YouTube
"""

import urllib.parse

try:
    from config.settings import URL_TYPES
except ImportError:
    from ..config.settings import URL_TYPES


def clean_url_for_single_video(url: str) -> str:
    """
    Limpia URL para asegurar descarga de video único.
    Remueve parámetros de playlist si es un video específico de playlist.
    
    Args:
        url: URL original
        
    Returns:
        URL limpia para video único
    """
    parsed = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed.query)
    
    # Si tiene tanto 'v' (video ID) como 'list', es un video específico de playlist
    if 'v' in query_params and 'list' in query_params:
        # Mantener solo el video ID, remover parámetros de playlist
        clean_params = {'v': query_params['v']}
        new_query = urllib.parse.urlencode(clean_params, doseq=True)
        clean_url = urllib.parse.urlunparse((
            parsed.scheme, parsed.netloc, parsed.path,
            parsed.params, new_query, parsed.fragment
        ))
        print(f"🔄 URL limpiada para video único:")
        print(f"   Original: {url}")
        print(f"   Limpia:   {clean_url}")
        return clean_url
    
    return url


def is_playlist_url(url: str) -> bool:
    """
    Determina si la URL es una playlist completa.
    Retorna True solo para URLs de playlist completa (sin video específico).
    
    Args:
        url: URL a analizar
        
    Returns:
        True si es una playlist completa
    """
    parsed = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed.query)
    
    # URL directa de playlist
    if parsed.path.startswith('/playlist'):
        return True
    
    # Tiene parámetro list pero no video ID específico
    has_list = 'list' in query_params
    has_video = 'v' in query_params
    
    return has_list and not has_video


def analyze_url_type(url: str) -> str:
    """
    Analiza la URL y retorna su tipo para información del usuario.
    
    Args:
        url: URL a analizar
        
    Returns:
        Tipo de URL como string
    """
    parsed = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed.query)
    
    if parsed.path.startswith('/playlist'):
        return "PLAYLIST_COMPLETA"
    elif 'v' in query_params and 'list' in query_params:
        return "VIDEO_DE_PLAYLIST"
    elif 'v' in query_params:
        return "VIDEO_INDIVIDUAL"
    elif 'list' in query_params:
        return "PLAYLIST_COMPLETA"
    else:
        return "DESCONOCIDO"


def get_url_type_description(url_type: str) -> str:
    """
    Obtiene la descripción legible del tipo de URL
    
    Args:
        url_type: Tipo de URL
        
    Returns:
        Descripción legible del tipo
    """
    return URL_TYPES.get(url_type, URL_TYPES["DESCONOCIDO"])


def validate_youtube_url(url: str) -> bool:
    """
    Valida si una URL es de YouTube
    
    Args:
        url: URL a validar
        
    Returns:
        True si es una URL válida de YouTube
    """
    try:
        parsed = urllib.parse.urlparse(url)
        youtube_domains = ['youtube.com', 'www.youtube.com', 'youtu.be', 'm.youtube.com']
        return parsed.netloc.lower() in youtube_domains
    except Exception:
        return False


def extract_video_id(url: str) -> str:
    """
    Extrae el ID del video de una URL de YouTube
    
    Args:
        url: URL de YouTube
        
    Returns:
        ID del video o string vacío si no se puede extraer
    """
    try:
        parsed = urllib.parse.urlparse(url)
        
        # Para URLs de youtu.be
        if parsed.netloc == 'youtu.be':
            return parsed.path[1:]  # Remover el '/' inicial
        
        # Para URLs de youtube.com
        query_params = urllib.parse.parse_qs(parsed.query)
        if 'v' in query_params:
            return query_params['v'][0]
            
    except Exception:
        pass
    
    return ""
