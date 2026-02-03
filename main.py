import time
import socket
import subprocess
import netifaces
from PIL import Image, ImageDraw, ImageFont
import Adafruit_GPIO as GPIO
import Adafruit_GPIO.SPI as SPI
import lgpio
from ST7789 import ST7789

# Configuração dos Pinos
DC_PIN = 25
RST_PIN = 27
BLK_PIN = 24
SPI_PORT = 0
SPI_DEVICE = 0
SPI_SPEED_HZ = 40000000

class LGPIOAdapter:
    """Adapta a interface do lgpio para o formato esperado pela biblioteca Adafruit_GPIO/ST7789"""
    def __init__(self):
        self._chip = lgpio.gpiochip_open(0)
        
    def setup(self, pin, mode):
        # Adafruit_GPIO.OUT é 1, IN é 0
        if mode == GPIO.OUT:
            lgpio.gpio_claim_output(self._chip, pin)
        else:
            lgpio.gpio_claim_input(self._chip, pin)
            
    def output(self, pin, value):
        lgpio.gpio_write(self._chip, pin, 1 if value else 0)
        
    def set_high(self, pin):
        lgpio.gpio_write(self._chip, pin, 1)
        
    def set_low(self, pin):
        lgpio.gpio_write(self._chip, pin, 0)
        
    def cleanup(self):
        try:
            lgpio.gpiochip_close(self._chip)
        except:
            pass
            
    # ST7789 pode chamar métodos plataforma-específicos, adicionamos stubs se necessário

def create_image(width, height, folder, frame):
    """Cria a imagem para ser exibida."""
    image = Image.new("RGB", (width, height), (30, 30, 46)) # Dark blue background
    draw = ImageDraw.Draw(image)
    
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
        font_text = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except IOError:
        font_title = ImageFont.load_default()
        font_text = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # --- Branding VIRTUS CC ---
    # --- Branding VIRTUS CC ---
    
    y_start = 70 # Valor padrão caso o logo falhe
    
    logo_path = f"./assets/bart/bart-{folder}/ezgif-frame-{frame}.jpg"
    logo = Image.open(logo_path).convert("RGBA")
    
    # Redimensiona para largura total (240px) mantendo aspect ratio
    logo = logo.resize((width, height), Image.LANCZOS)
    
    # Cola o logo no topo (0,0)
    # Usamos paste com máscara para transparência, mas o fundo padrão é azul escuro
    image.paste(logo, (0, 0), logo)    
        
    return image

def main():
    print("Inicializando Display ST7789 (User Lib + lgpio adapter)...")
    
    # Adaptador GPIO para evitar erro de detecção de plataforma da Adafruit_GPIO
    gpio_adapter = LGPIOAdapter()
    
    try:
        # Configura Hardware SPI
        spi = SPI.SpiDev(SPI_PORT, SPI_DEVICE, max_speed_hz=SPI_SPEED_HZ)
        
        # Instancia Display com adaptador GPIO customizado
        disp = ST7789(spi, mode=3, rst=RST_PIN, dc=DC_PIN, led=BLK_PIN, gpio=gpio_adapter)
        
        # Inicializa
        disp.begin()
        disp.clear()
        
        # Força Backlight (caso a lib tenha falhado nisso)
        gpio_adapter.set_high(BLK_PIN)
        
        print("Display iniciado. Loop de atualização...")
        
        while True:
            frame = ""
            for folder in range(1, 6):
                for i in range(1, 301):
                    if i < 100:
                        if i < 10:
                            frame = f"00{i}"
                        else:
                            frame = f"0{i}"
                    else:
                        frame = f"{i}"
                    img = create_image(disp.width, disp.height, folder, frame)
                    disp.display(img)
                    time.sleep(1 / 60)
            
    except KeyboardInterrupt:
        print("Encerrando...")
        disp.clear()
        gpio_adapter.cleanup()
    except Exception as e:
        print(f"Erro: {e}")
        gpio_adapter.cleanup()
        raise

if __name__ == "__main__":
    main()
