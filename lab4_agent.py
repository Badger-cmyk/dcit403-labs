"""
Lab 4: Agent Communication using FIPA-ACL
Disaster Response & Relief Coordination System
Course: DCIT 403 - Designing Intelligent Agent
"""

import asyncio
import json
import os
import random
from datetime import datetime
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message

# Data Classes
class DisasterEvent:
    def __init__(self, event_type: str, severity: int, location: str):
        self.event_type = event_type
        self.severity = severity
        self.location = location
        self.id = f"EVENT_{int(datetime.now().timestamp() * 1000)}"
    
    def to_dict(self):
        return {
            "id": self.id,
            "type": self.event_type,
            "severity": self.severity,
            "location": self.location
        }

# Sensor Agent Behaviour
class SensorBehaviour(CyclicBehaviour):
    async def run(self):
        print(f"\n[SENSOR] Checking for disaster events...")
        
        if random.random() < 0.5:
            event = DisasterEvent(
                event_type=random.choice(["Earthquake", "Flood", "Fire"]),
                severity=random.randint(1, 5),
                location=random.choice(["Downtown", "Harbor", "Industrial"])
            )
            
            print(f"[SENSOR] Detected: {event.event_type} at {event.location}")
            print(f"         Severity: {event.severity}/5")
            
            self.agent.log_message("INFORM", "RescueAgent", event.to_dict())
            
            msg = Message(to=self.agent.rescue_jid)
            msg.set_metadata("performative", "inform")
            msg.body = json.dumps(event.to_dict())
            
            await self.send(msg)
            print(f"[SENSOR] Sent INFORM to RescueAgent")
        else:
            print(f"[SENSOR] No events detected")
        
        await asyncio.sleep(8)

# Rescue Agent Behaviour
class RescueBehaviour(CyclicBehaviour):
    async def run(self):
        msg = await self.receive(timeout=10)
        
        if msg:
            performative = msg.get_metadata("performative")
            
            if performative == "inform":
                data = json.loads(msg.body)
                print(f"\n[RESCUE] Received INFORM from SensorAgent")
                print(f"         Event: {data['type']} at {data['location']}")
                print(f"         Severity: {data['severity']}/5")
                
                self.agent.log_message("INFORM", "SensorAgent", data)
                
                await asyncio.sleep(2)
                
                if data['severity'] >= 3:
                    print(f"[RESCUE] High severity - deploying rescue team")
                    
                    request_msg = Message(to=self.agent.sensor_jid)
                    request_msg.set_metadata("performative", "request")
                    request_msg.body = json.dumps({
                        "event_id": data['id'],
                        "request": "Need additional sensors at location",
                        "location": data['location']
                    })
                    
                    await self.send(request_msg)
                    self.agent.log_message("REQUEST", "SensorAgent", 
                                          {"event_id": data['id'], 
                                           "request_type": "additional_sensors"})
                    print(f"[RESCUE] Sent REQUEST for additional monitoring")
                else:
                    print(f"[RESCUE] Low severity - standard response")
            
            elif performative == "request":
                data = json.loads(msg.body)
                print(f"\n[RESCUE] Received REQUEST from SensorAgent")
                print(f"         Request: {data.get('request', 'N/A')}")
                self.agent.log_message("REQUEST", "SensorAgent", data)

# Sensor Response Behaviour
class SensorResponseBehaviour(CyclicBehaviour):
    async def run(self):
        msg = await self.receive(timeout=10)
        
        if msg:
            performative = msg.get_metadata("performative")
            
            if performative == "request":
                data = json.loads(msg.body)
                print(f"\n[SENSOR] Received REQUEST from RescueAgent")
                print(f"         Event ID: {data['event_id']}")
                print(f"         Request: {data['request']}")
                
                self.agent.log_message("REQUEST", "RescueAgent", data)
                
                await asyncio.sleep(1)
                
                print(f"[SENSOR] Deploying additional sensors to {data['location']}")

# Sensor Agent
class SensorAgent(Agent):
    def __init__(self, jid: str, password: str, rescue_jid: str):
        super().__init__(jid, password)
        self.rescue_jid = rescue_jid
        self.message_log = []
    
    def log_message(self, performative: str, other_agent: str, content: dict):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = {
            "timestamp": timestamp,
            "performative": performative,
            "from": "SensorAgent",
            "to": other_agent,
            "content": content
        }
        self.message_log.append(log_entry)
        
        with open("communication.log", "a") as f:
            f.write(f"[{timestamp}] {performative}: SensorAgent <-> {other_agent}\n")
            f.write(f"{json.dumps(content, indent=2)}\n\n")
    
    async def setup(self):
        print("[SENSOR] Agent started")
        self.add_behaviour(SensorBehaviour())
        self.add_behaviour(SensorResponseBehaviour())

# Rescue Agent
class RescueAgent(Agent):
    def __init__(self, jid: str, password: str, sensor_jid: str):
        super().__init__(jid, password)
        self.sensor_jid = sensor_jid
        self.message_log = []
    
    def log_message(self, performative: str, other_agent: str, content: dict):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = {
            "timestamp": timestamp,
            "performative": performative,
            "agent": other_agent,
            "content": content
        }
        self.message_log.append(log_entry)
        
        with open("communication.log", "a") as f:
            f.write(f"[{timestamp}] {performative}: {other_agent} <-> RescueAgent\n")
            f.write(f"{json.dumps(content, indent=2)}\n\n")
    
    async def setup(self):
        print("[RESCUE] Agent started")
        self.add_behaviour(RescueBehaviour())

def load_credentials():
    config_file = "config.json"
    if not os.path.exists(config_file):
        print(f"\nERROR: {config_file} not found!")
        print('Create config.json with 2 agent credentials:')
        print('{')
        print('  "sensor_jid": "sensor@xmpp.jp",')
        print('  "sensor_password": "password1",')
        print('  "rescue_jid": "rescue@xmpp.jp",')
        print('  "rescue_password": "password2"')
        print('}')
        return None
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"\nERROR reading config: {str(e)}")
        return None

# Main
async def main():
    print("\n" + "="*80)
    print("LAB 4: AGENT COMMUNICATION USING FIPA-ACL")
    print("="*80 + "\n")
    
    config = load_credentials()
    if not config:
        return
    
    sensor_jid = config.get('sensor_jid')
    sensor_password = config.get('sensor_password')
    rescue_jid = config.get('rescue_jid')
    rescue_password = config.get('rescue_password')
    
    if not all([sensor_jid, sensor_password, rescue_jid, rescue_password]):
        print("ERROR: Missing credentials in config.json")
        return
    
    print(f"Sensor Agent: {sensor_jid}")
    print(f"Rescue Agent: {rescue_jid}\n")
    
    with open("communication.log", "w") as f:
        f.write("AGENT COMMUNICATION LOG\n")
        f.write(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    
    sensor = SensorAgent(sensor_jid, sensor_password, rescue_jid)
    rescue = RescueAgent(rescue_jid, rescue_password, sensor_jid)
    
    await sensor.start()
    await rescue.start()
    
    print("Both agents started successfully")
    print("\n" + "="*80)
    print("Agents communicating... Press Ctrl+C to stop")
    print("="*80 + "\n")
    
    try:
        await asyncio.sleep(40)
    except KeyboardInterrupt:
        print("\n" + "="*80)
        print("Stopping agents...")
        print("="*80)
    
    await sensor.stop()
    await rescue.stop()
    
    print("\n" + "="*80)
    print("SESSION SUMMARY")
    print("="*80)
    print(f"Sensor Messages: {len(sensor.message_log)}")
    print(f"Rescue Messages: {len(rescue.message_log)}")
    print(f"Communication Log: communication.log")
    print("="*80 + "\n")

if __name__ == "__main__":
    asyncio.run(main())