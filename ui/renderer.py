# ui/renderer.py

class Renderer:
    def __init__(self, display):
        self.d = display

    def draw_face(self, mood, frame_tick):
        """Draws procedural faces based on mood"""
        # Clear Center Area
        # self.d.rect(32, 10, 64, 40, 0, True) 
        
        cx = 64
        cy = 32
        offset = 0
        
        # Simple animation (bobbing)
        if frame_tick % 2 == 0:
            offset = 1

        # Eyes
        eye_l_x, eye_r_x = cx - 15, cx + 15
        eye_y = cy - 5 + offset
        
        if mood == "HAPPY":
            self.d.text("^", eye_l_x, eye_y)
            self.d.text("^", eye_r_x, eye_y)
            self.d.text("u", cx-4, cy+5+offset) # Mouth
            
        elif mood == "SAD":
            self.d.text("T", eye_l_x, eye_y)
            self.d.text("T", eye_r_x, eye_y)
            self.d.text(".", cx-2, cy+5+offset)
            
        elif mood == "HUNGRY":
            self.d.text("O", eye_l_x, eye_y)
            self.d.text("O", eye_r_x, eye_y)
            self.d.rect(cx-5, cy+8+offset, 10, 4, 1, True) # Open mouth
            
        elif mood == "SLEEP":
            self.d.text("-", eye_l_x, eye_y)
            self.d.text("-", eye_r_x, eye_y)
            self.d.text("Zzz", cx+20, cy-15)
            
        elif mood == "DEAD":
            self.d.text("X", eye_l_x, eye_y)
            self.d.text("X", eye_r_x, eye_y)
            
        else: # NORMAL
            self.d.rect(eye_l_x, eye_y, 6, 6, 1, True)
            self.d.rect(eye_r_x, eye_y, 6, 6, 1, True)
            self.d.text("-", cx-4, cy+5+offset)

    def draw_ui(self, state, wifi_on):
        # Top Bar
        self.d.rect(0, 0, 128, 8, 1, True)
        self.d.text(f"H:{int(state.hunger)}", 2, 0, 0)
        self.d.text(f"E:{int(state.energy)}", 40, 0, 0)
        if wifi_on:
            self.d.text("W", 115, 0, 0)
        
        # Bottom Bar
        self.d.text(f"Gems:{state.gems}", 0, 56)
        self.d.text(f"F-Gems:{state.family_gems}", 55, 56)

    def draw_menu(self, items, selected_idx):
        self.d.fill(0)
        self.d.text("MENU", 50, 0)
        y = 12
        for i, item in enumerate(items):
            prefix = ">" if i == selected_idx else " "
            self.d.text(f"{prefix} {item}", 0, y)
            y += 10
        self.d.show()