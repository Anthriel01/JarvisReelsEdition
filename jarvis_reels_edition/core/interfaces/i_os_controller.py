from abc import ABC, abstractmethod

class IOSController(ABC):
    """
    Elde edilen jest veya hareketlere göre İşletim Sisteminin (OS) 
    fare ve klavye fonksiyonlarını tetikleyen arayüz.
    """

    @abstractmethod
    def move_mouse(self, x: float, y: float, smooth: bool = True) -> None:
        """Fare imlecini belirtilen mutlak koordinata taşır."""
        pass

    @abstractmethod
    def scroll(self, amount: int) -> None:
        """
        Dikey (Vertical) scroll yapar.
        Pozitif değer yukarı, negatif değer aşağı kaydırır.
        """
        pass

    @abstractmethod
    def click(self, button: str = "left") -> None:
        """Fare tıklaması gönderir."""
        pass
        
    @abstractmethod
    def swipe_action(self, direction: str) -> None:
        """
        Özel bir swipe (kaydırma) makrosu tetikler 
        (Örn: Reels geçişi için yön tuşu basmak, PgDown vb.).
        """
        pass
