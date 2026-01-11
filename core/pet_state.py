import json
import time

class PetState:
    def __init__(self):
        # Vital Stats (0-100)
        self.hunger = 50
        self.happiness = 50
        self.energy = 80
        self.cleanliness = 80
        self.health = 100
        self.affection = 0
        
        # Progression
        self.age_days = 0
        self.born_time = time.time()
        self.level = 1 # 1: Baby, 2: Adult, 3: Super
        self.gems = 0
        self.family_gems = 0 # Earned via MQTT tasks
        
        # Config
        self.pet_id = "default"
        self.name = "MicroPet"
        self.is_alive = True
        self.is_sleeping = False

    def to_dict(self):
        return {
            "stats": [self.hunger, self.happiness, self.energy, self.cleanliness, self.health, self.affection],
            "prog": [self.age_days, self.born_time, self.level, self.gems, self.family_gems],
            "meta": [self.pet_id, self.name, self.is_alive, self.is_sleeping]
        }

    def from_dict(self, data):
        try:
            self.hunger, self.happiness, self.energy, self.cleanliness, self.health, self.affection = data["stats"]
            self.age_days, self.born_time, self.level, self.gems, self.family_gems = data["prog"]
            self.pet_id, self.name, self.is_alive, self.is_sleeping = data["meta"]
        except Exception as e:
            print(f"Save file incompatible: {e}")

    def save(self, filename="pet_save.json"):
        try:
            with open(filename, "w") as f:
                json.dump(self.to_dict(), f)
            print("State Saved.")
        except Exception as e:
            print(f"Save failed: {e}")

    def load(self, filename="pet_save.json"):
        try:
            with open(filename, "r") as f:
                data = json.load(f)
                self.from_dict(data)
            print("State Loaded.")
            return True
        except:
            print("No save file found. Starting new.")
            return False
            
    def clamp_stats(self):
        # Helper to keep stats in 0-100
        for attr in ['hunger', 'happiness', 'energy', 'cleanliness', 'health', 'affection']:
            val = getattr(self, attr)
            setattr(self, attr, max(0, min(100, val)))