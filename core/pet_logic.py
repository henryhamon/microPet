import time

class PetLogic:
    def __init__(self, state):
        self.state = state
        self.last_tick = time.time()

    def update(self):
        """Called periodically to decay stats and check evolution"""
        if not self.state.is_alive:
            return

        current_time = time.time()
        dt = current_time - self.last_tick
        self.last_tick = current_time
        
        # Ensure dt is reasonable (e.g. if clock jump)
        if dt < 0: dt = 0
        if dt > 10: dt = 1 # Cap max delta if lag spike to avoid huge decay

        # Evolution Logic
        elapsed_days = (current_time - self.state.born_time) / 86400
        self.state.age_days = elapsed_days
        
        if self.state.level == 1 and elapsed_days > 3:
            self.state.level = 2 # Evolve to Adult
            print("EVOLUTION: ADULT!")
        elif self.state.level == 2 and elapsed_days > 10:
            self.state.level = 3 # Evolve to Super
            print("EVOLUTION: SUPER!")

        # Decay Logic (only if not sleeping)
        # Scaling decay by dt (assuming original values were for approx 0.05s tick? 
        # No, request says "Hunger -= 0.05 per call assuming fixed FPS".
        # Valid assumption: Frame time was 0.05s (20FPS).
        # So rate is 0.05 units per 0.05s = 1 unit per second.
        # Check: 0.05 hunger / 0.05s = 1 hunger/sec. That's too fast? 
        # 100 hunger in 100 seconds? Maybe. 
        # But wait, original code: time.sleep(0.05). 
        # So yes, logic.update() called every ~0.05s.
        # 0.05 hunger per tick = 1 per second. 
        # Let's use 1.0 * dt for hunger? 
        # Or maybe the user wants me to keep the *rate*.
        # "Escale os decaimentos pelos segundos (hunger -= 0.05 * dt, etc.)"
        # Wait, if I do 0.05 * dt, and dt is 0.05, that is 0.0025. 
        # That is 20x slower.
        # But maybe the user meant "Use rate such that result is same".
        # "hunger -= 0.05 per tick" -> "hunger -= rate * dt".
        # If tick is 0.05s, then rate = 0.05 / 0.05 = 1.0.
        # If user explicitly said "hunger -= 0.05 * dt", then they effectively requested to SLOW DOWN the decay by 1/0.05 = 20x.
        # Or they meant "0.05 is the rate per second".
        # Original: "hunger -= 0.05". With 20FPS -> 1.0 per second.
        # If I change to "0.05 * dt", implies 0.05 per second.
        # That is 100 hunger in 2000 seconds (~33 mins). This seems more realistic for a Tamagotchi-like.
        # 100 seconds (1.5 mins) to starve is too fast.
        # So I will assume "0.05 * dt" literally means 0.05 units per second.
        
        if not self.state.is_sleeping:
            self.state.hunger -= 0.05 * dt
            self.state.cleanliness -= 0.03 * dt
            self.state.energy -= 0.02 * dt
            
            # Mood impact
            if self.state.hunger < 20 or self.state.cleanliness < 20:
                self.state.happiness -= 0.1 * dt
                self.state.health -= 0.05 * dt
        else:
            self.state.energy += 0.1 * dt # Recover energy
            self.state.hunger -= 0.01 * dt

        # Check Death
        if self.state.health <= 0:
            self.state.is_alive = False
            self.state.happiness = 0

        self.state.clamp_stats()

    def get_mood(self):
        s = self.state
        if not s.is_alive: return "DEAD"
        if s.is_sleeping: return "SLEEP"
        if s.health < 40: return "SICK"
        if s.hunger < 30: return "HUNGRY"
        if s.cleanliness < 30: return "DIRTY"
        if s.happiness > 80: return "HAPPY"
        if s.happiness < 30: return "SAD"
        return "NORMAL"

    def interact(self, action_type):
        s = self.state
        if not s.is_alive: return
        
        if action_type == "FEED":
            s.hunger += 20
            s.energy += 5
        elif action_type == "PLAY":
            s.happiness += 15
            s.energy -= 10
            s.hunger -= 5
        elif action_type == "CLEAN":
            s.cleanliness = 100
        elif action_type == "SLEEP":
            s.is_sleeping = not s.is_sleeping
        
        s.clamp_stats()