class JarvisError(Exception):
    """Sistemin temel hata sınıfı."""
    pass

class CameraError(JarvisError):
    """Kamera ile ilgili genel hatalar."""
    pass

class CameraNotFoundError(CameraError):
    """Belirtilen indexteki kamera donanım olarak bulunamazsa fırlatılacak."""
    pass

class CameraReadError(CameraError):
    """Kameradan frame(kare) okunamadığında fırlatılacak."""
    pass
