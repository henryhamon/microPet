import time
import random

class PetLogic:
    def __init__(self, state):
        self.state = state
        self.last_tick = time.time()

    def update(self):
        """Called periodically to decay stats and check evolution"""
        if not self.state.is_alive: return

        # Evolution Logic
        elapsed_days = (time.time() - self.state.born_time) / 86400
        self.state.age_days = elapsed_days
        
        if self.state.level == 1 and elapsed_days > 3:
            self.state.level = 2 # Evolve to Adult
            print("EVOLUTION: ADULT!")
        elif self.state.level == 2 and elapsed_days > 10:
            self.state.level = 3 # Evolve to Super
            print("EVOLUTION: SUPER!")

        # Decay Logic (only if not sleeping)
        if not self.state.is_sleeping:
            self.state.hunger -= 0.05
            self.state.cleanliness -= 0.03
            self.state.energy -= 0.02
            
            # Mood impact
            if self.state.hunger < 20 or self.state.cleanliness < 20:
                self.state.happiness -= 0.1
                self.state.health -= 0.05
        else:
            self.state.energy += 0.1 # Recover energy
            self.state.hunger -= 0.01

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