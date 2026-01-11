import machine

class Display:
    def __init__(self, i2c):
        self.width = 128
        self.height = 64
        self.i2c = i2c
        try:
            # Try importing built-in or local ssd1306
            import ssd1306
            self.oled = ssd1306.SSD1306_I2C(self.width, self.height, self.i2c)
            self.active = True
        except:
            print("SSD1306 driver not found. Display disabled.")
            self.active = False

    def fill(self, col):
        if self.active:
            self.oled.fill(col)

    def show(self):
        if self.active:
            self.oled.show()

    def pixel(self, x, y, col):
        if self.active:
            self.oled.pixel(x, y, col)
        
    def text(self, string, x, y, col=1):
        if self.active:
            self.oled.text(string, x, y, col)
        
    def rect(self, x, y, w, h, col, fill=False):
        if self.active:
            if fill:
                self.oled.fill_rect(x, y, w, h, col)
            else:
                self.oled.rect(x, y, w, h, col)