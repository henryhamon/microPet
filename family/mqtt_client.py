import json
import time
from umqtt.simple import MQTTClient

class FamilyModule:
    def __init__(self, config, state):
        self.config = config
        self.state = state
        self.client = None
        self.connected = False
        self.pending_tasks = []
        
        # Topics
        self.base_topic = config.get('parent_app_topic', 'uPet/family/default')
        self.topic_pending = f"{self.base_topic}/tasks/pending"
        self.topic_approve = f"{self.base_topic}/tasks/approve"
        self.topic_report = f"{self.base_topic}/stats"

    def connect(self):
        if 'mqtt_broker' not in self.config: return
        
        try:
            self.client = MQTTClient(
                self.config['pet_id'], 
                self.config['mqtt_broker'], 
                port=self.config.get('mqtt_port', 1883),
                user=self.config.get('mqtt_user', ''),
                password=self.config.get('mqtt_pass', ''),
                keepalive=60
            )
            self.client.set_callback(self.on_message)
            self.client.connect()
            self.client.subscribe(self.topic_pending.encode())
            self.client.subscribe(self.topic_approve.encode())
            self.connected = True
            print("MQTT Connected to Family Cloud")
        except Exception as e:
            print(f"MQTT Connect Fail: {e}")
            self.connected = False

    def on_message(self, topic, msg):
        topic_str = topic.decode()
        msg_str = msg.decode()
        print(f"MQTT Msg on {topic_str}: {msg_str}")
        
        if topic_str == self.topic_pending:
            try:
                # Expecting JSON list: ["Clean Room", "Homework"]
                self.pending_tasks = json.loads(msg_str)
            except:
                pass
                
        elif topic_str == self.topic_approve:
            # Parent approved a task -> Grant Gems!
            try:
                data = json.loads(msg_str)
                reward = data.get('gems', 100)
                self.state.family_gems += reward
                self.state.happiness = 100
                print(f"FAMILY REWARD: +{reward} Gems!")
            except:
                pass

    def check(self):
        if self.connected:
            try:
                self.client.check_msg()
            except:
                self.connected = False
    
    def complete_task(self, task_name):
        """Child claims completion"""
        if self.connected:
            payload = json.dumps({"pet_id": self.state.pet_id, "task": task_name, "status": "waiting_approval"})
            self.client.publish(f"{self.base_topic}/tasks/complete", payload)
            # Remove locally immediately for UX, but waits for approval for gems
            if task_name in self.pending_tasks:
                self.pending_tasks.remove(task_name)