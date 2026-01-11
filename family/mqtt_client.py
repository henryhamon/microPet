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
        self.last_reconnect_attempt = 0
        
        # Topics
        self.base_topic = config.get('parent_app_topic', 'uPet/family/default')
        self.topic_pending = f"{self.base_topic}/tasks/pending"
        self.topic_approve = f"{self.base_topic}/tasks/approve"
        self.topic_report = f"{self.base_topic}/stats"

    def connect(self):
        if 'mqtt_broker' not in self.config:
            return
        
        if time.time() - self.last_reconnect_attempt < 10:
            return

        self.last_reconnect_attempt = time.time()

        try:
            self.client = MQTTClient(
                self.config['pet_id'], 
                self.config['mqtt_broker'], 
                port=self.config.get('mqtt_port', 1883),
                user=self.config.get('mqtt_user', ''),
                password=self.config.get('mqtt_pass', ''),
                keepalive=60
            )  # FIXED: Added closing parenthesis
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
                
                # Save state immediately
                self.state.save()
            except:
                pass

    def check(self):
        if self.connected:
            try:
                self.client.check_msg()
            except:
                print("MQTT Check Failed. Disconnected.")
                self.connected = False
        else:
            # Reconnect Logic
            self.connect()
    
    def complete_task(self, task_name):
        """Child claims completion"""
        if self.connected:
            try:
                payload = json.dumps({"pet_id": self.state.pet_id, "task": task_name, "status": "waiting_approval"})
                self.client.publish(f"{self.base_topic}/tasks/complete".encode(), payload.encode())
                # Remove locally immediately for UX, but waits for approval for gems
                if task_name in self.pending_tasks:
                    self.pending_tasks.remove(task_name)
            except Exception as e:
                print(f"Failed to publish completion: {e}")