import cv2
import subprocess
import json

def get_camera_names_wmi():
    """WMI üzerinden dost kamera isimlerini çeker."""
    try:
        # Daha güvenli bir PowerShell komutu: JSON formatında çıktı alıyoruz
        cmd = [
            'powershell', 
            '-Command', 
            "Get-CimInstance Win32_PnPEntity | Where-Object { $_.PNPClass -eq 'Camera' -or $_.Service -eq 'usbvideo' } | Select-Object FriendlyName | ConvertTo-Json"
        ]
        output = subprocess.check_output(cmd).decode('utf-8', errors='ignore')
        if not output.strip():
            return []
            
        data = json.loads(output)
        if isinstance(data, dict):
            return [data['FriendlyName']]
        elif isinstance(data, list):
            return [item['FriendlyName'] for item in data]
        return []
    except Exception as e:
        print(f"WMI Error: {e}")
        return []

def test_matching():
    available_names = get_camera_names_wmi()
    print("Found Camera Names (WMI):", available_names)
    
    print("\nOpenCV Mapping:")
    for i in range(5):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            print(f"  - Index {i}: ACTIVE")
            cap.release()
        else:
            print(f"  - Index {i}: OFF")

if __name__ == "__main__":
    test_matching()
