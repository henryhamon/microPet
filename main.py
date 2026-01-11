# main.py
import machine
import time
import json
from core.pet_state import PetState
from core.pet_logic import PetLogic
from ui.display import Display
from ui.renderer import Renderer
from sensors.mpu6050 import MPU6050
from family.mqtt_client import FamilyModule

# --- HARDWARE SETUP ---
# I2C for OLED and MPU6050 (Common pins on ESP32-S3/ESP32)
i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21))

# Buttons (A, B, X, Menu) - Adjust pins to your wiring
btn_a = machine.Pin(15, machine.Pin.IN, machine.Pin.PULL_UP) # Feed/Confirm
btn_b = machine.Pin(4, machine.Pin.IN, machine.Pin.PULL_UP)  # Play/Back
btn_menu = machine.Pin(5, machine.Pin.IN, machine.Pin.PULL_UP) # Toggle Menu

# --- MODULES INIT ---
# Config
try:
    with open('config.json', 'r') as f:
        config = json.load(f)
except:
    config = {}

# System
state = PetState()
state.load()

# Sync pet_id with config
state.pet_id = config.get("pet_id", state.pet_id)

logic = PetLogic(state)
display = Display(i2c)
renderer = Renderer(display)
mpu = MPU6050(i2c)
family = FamilyModule(config, state)
family.connect()

# Globals
MODE_PET = 0
MODE_MENU = 1
MODE_TASKS = 2
current_mode = MODE_PET
menu_items = ["Feed", "Clean", "Tasks", "Sleep", "Exit"]
menu_sel = 0

last_save = time.time()
frame_tick = 0

# Debounce State
last_btn_a = 0
last_btn_b = 0
last_btn_menu = 0
DEBOUNCE_MS = 200

def current_ms():
    return time.ticks_ms()

def handle_buttons():
    global current_mode, menu_sel, last_btn_a, last_btn_b, last_btn_menu
    
    now = current_ms()
    
    # Read buttons
    a_pressed = not btn_a.value()
    b_pressed = not btn_b.value()
    m_pressed = not btn_menu.value()

    # Debounce checks
    if a_pressed and time.ticks_diff(now, last_btn_a) < DEBOUNCE_MS:
        a_pressed = False
    elif a_pressed:
        last_btn_a = now
        
    if b_pressed and time.ticks_diff(now, last_btn_b) < DEBOUNCE_MS:
        b_pressed = False
    elif b_pressed:
        last_btn_b = now
        
    if m_pressed and time.ticks_diff(now, last_btn_menu) < DEBOUNCE_MS:
        m_pressed = False
    elif m_pressed:
        last_btn_menu = now

    if current_mode == MODE_PET:
        if m_pressed:
            current_mode = MODE_MENU
        elif a_pressed:
            # Quick action: Feed
            logic.interact("FEED")

    elif current_mode == MODE_MENU:
        if m_pressed:
            menu_sel = (menu_sel + 1) % len(menu_items)
        elif a_pressed:
            # Execute Menu Item
            action = menu_items[menu_sel]
            if action == "Feed":
                logic.interact("FEED")
                current_mode = MODE_PET
            elif action == "Clean":
                logic.interact("CLEAN")
                current_mode = MODE_PET
            elif action == "Sleep":
                logic.interact("SLEEP")
                current_mode = MODE_PET
            elif action == "Tasks":
                current_mode = MODE_TASKS
            elif action == "Exit":
                current_mode = MODE_PET
            
    elif current_mode == MODE_TASKS:
        # Show pending tasks
        if b_pressed: 
            current_mode = MODE_MENU
        elif a_pressed and family.pending_tasks:
            # Complete first task
            task = family.pending_tasks[0]
            family.complete_task(task)
            display.fill(0)
            display.text("DONE!", 40, 30)
            display.show()
            time.sleep(1) # Visual feedback pause, usually acceptable

def game_loop():
    global last_save, frame_tick
    
    while True:
        # 1. Update Logic
        logic.update()
        family.check()
        
        # 2. Sensors (Bitzee Style)
        gesture = mpu.detect_gesture()
        if gesture == "SHAKE":
            logic.interact("PLAY")
        elif gesture == "TILT_F":
            # Extra gesture: maybe a quick "Pet" or "Play" variation
            # Or just show a happy face without stats change? 
            # Request says: "interaction de PLAY alternativa ou um micro-feedback de felicidade"
            logic.interact("PLAY") 
            # Or make it slightly different? 
            # I'll stick to logic.interact("PLAY") as requested "PLAY alternativa"
        
        # 3. Input
        handle_buttons()
        
        # 4. Render
        display.fill(0)
        
        if current_mode == MODE_PET:
            mood = logic.get_mood()
            renderer.draw_ui(state, family.connected)
            renderer.draw_face(mood, frame_tick)
            if gesture != "NONE":
                display.text(gesture, 0, 10)
                
        elif current_mode == MODE_MENU:
            renderer.draw_menu(menu_items, menu_sel)
            
        elif current_mode == MODE_TASKS:
            display.text("FAMILY TASKS", 20, 0)
            if not family.pending_tasks:
                display.text("No pending tasks", 0, 20)
                display.text("Good job!", 30, 30)
            else:
                for i, t in enumerate(family.pending_tasks[:4]):
                    display.text(f"- {t}", 0, 15 + (i*10))
            display.text("[A] Done  [B] Back", 0, 55)

        display.show()
        
        # 5. Autosave
        if time.time() - last_save > config.get('autosave_interval', 60):
            state.save()
            last_save = time.time()
            
        frame_tick += 1
        time.sleep(0.05) # ~20 FPS

# Start
try:
    game_loop()
except KeyboardInterrupt:
    print("Stopping...")