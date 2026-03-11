import math
from jarvis_reels_edition.core.common.models import Point3D, Point2D

def euclidean_distance_2d(p1: Point2D, p2: Point2D) -> float:
    """İki nokta arasındaki 2 boyutlu öklid mesafesini hesaplar."""
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def euclidean_distance_3d(p1: Point3D, p2: Point3D) -> float:
    """İki nokta arasındaki 3 boyutlu öklid mesafesini hesaplar."""
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2)

def get_angle(p1: Point2D, p2: Point2D, p3: Point2D) -> float:
    """
    Üç nokta arasındaki açıyı derece olarak hesaplar (p2 köşe noktasıdır).
    """
    # p2'den p1'e olan vektör
    v1 = (p1.x - p2.x, p1.y - p2.y)
    # p2'den p3'e olan vektör
    v2 = (p3.x - p2.x, p3.y - p2.y)
    
    dot_product = v1[0] * v2[0] + v1[1] * v2[1]
    magnitude_v1 = math.sqrt(v1[0]**2 + v1[1]**2)
    magnitude_v2 = math.sqrt(v2[0]**2 + v2[1]**2)
    
    if magnitude_v1 * magnitude_v2 == 0:
        return 0.0
        
    cos_angle = dot_product / (magnitude_v1 * magnitude_v2)
    # Kayan nokta (float) hassasiyet hatalarını önlemek için değeri koru (-1 ile 1 arası)
    cos_angle = max(-1.0, min(1.0, cos_angle))
    
    angle = math.degrees(math.acos(cos_angle))
    return angle
