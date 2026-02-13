"""
Lab 3: Goals, Events, and Reactive Behavior
Disaster Response & Relief Coordination System
Course: DCIT 403 - Designing Intelligent Agent
"""

import asyncio
import json
import os
import random
from datetime import datetime
from enum import Enum
from spade.agent import Agent
from spade.behaviour import FSMBehaviour, State

# Data Classes
class RescueGoal(Enum):
    STANDBY = "standby"
    ASSESS_SITUATION = "assess_situation"
    PERFORM_RESCUE = "perform_rescue"
    PROVIDE_MEDICAL_AID = "provide_aid"
    EVACUATION = "evacuation"
    MISSION_COMPLETE = "mission_complete"

class DisasterEvent:
    def __init__(self, event_type: str, severity: int, location: str, affected_people: int):
        self.event_type = event_type
        self.severity = severity
        self.location = location
        self.affected_people = affected_people
        self.id = f"EVENT_{int(datetime.now().timestamp() * 1000)}"
    
    def __str__(self):
        return f"{self.event_type} at {self.location} (Severity: {self.severity}, Affected: {self.affected_people})"

# FSM States
class StandbyState(State):
    async def run(self):
        print(f"\n[STANDBY] Monitoring for events...")
        self.agent.log_action("STANDBY", "Waiting for disaster events")
        await asyncio.sleep(3)
        
        if not hasattr(self.agent, 'current_event') or not self.agent.current_event:
            self.agent.generate_simulated_event()
        
        print(f"[EVENT] {self.agent.current_event}")
        self.set_next_state("ASSESS")

class AssessState(State):
    async def run(self):
        print(f"\n[ASSESS] Assessing situation...")
        event = self.agent.current_event
        
        if not event:
            self.set_next_state("STANDBY")
            return
        
        print(f"Type: {event.event_type}, Location: {event.location}, Severity: {event.severity}/5, Affected: {event.affected_people}")
        self.agent.log_action("ASSESS", f"Severity {event.severity}, {event.affected_people} affected")
        await asyncio.sleep(2)
        
        if event.severity >= 4:
            print("[CRITICAL] Immediate rescue required")
            self.set_next_state("RESCUE")
        elif event.affected_people > 50:
            print("[MASS CASUALTY] Prioritizing evacuation")
            self.set_next_state("EVACUATE")
        else:
            print("[MODERATE] Providing medical aid")
            self.set_next_state("MEDICAL")

class RescueState(State):
    async def run(self):
        print(f"\n[RESCUE] Performing rescue operation...")
        event = self.agent.current_event
        self.agent.log_action("RESCUE", f"Rescuing {event.affected_people} people")
        
        for i in range(3):
            await asyncio.sleep(2)
            rescued = min(10, event.affected_people - (i * 10))
            print(f"Phase {i+1}: Rescued {rescued} people")
        
        print("[COMPLETE] All accessible victims rescued")
        self.set_next_state("MEDICAL")

class MedicalAidState(State):
    async def run(self):
        print(f"\n[MEDICAL] Providing medical assistance...")
        self.agent.log_action("MEDICAL", "Treating injuries")
        await asyncio.sleep(3)
        print("[COMPLETE] Medical aid provided")
        self.set_next_state("COMPLETE")

class EvacuateState(State):
    async def run(self):
        print(f"\n[EVACUATE] Coordinating evacuation...")
        event = self.agent.current_event
        self.agent.log_action("EVACUATE", f"Evacuating {event.affected_people} people")
        await asyncio.sleep(3)
        print(f"{event.affected_people} people evacuated successfully")
        self.set_next_state("COMPLETE")

class CompleteState(State):
    async def run(self):
        print(f"\n[COMPLETE] Mission accomplished")
        event = self.agent.current_event
        print(f"Event: {event.event_type}, Location: {event.location}, Severity: {event.severity}/5, People Helped: {event.affected_people}")
        self.agent.log_action("COMPLETE", f"Responded to {event.event_type}")
        await asyncio.sleep(2)
        self.agent.current_event = None
        self.set_next_state("STANDBY")

# FSM Behaviour
class RescueFSMBehaviour(FSMBehaviour):
    async def on_start(self):
        print(f"\nRESCUE AGENT FSM STARTED\n")

# Rescue Agent
class RescueAgent(Agent):
    def __init__(self, jid: str, password: str):
        super().__init__(jid, password)
        self.current_event = None
        self.action_log = []
        self.mission_count = 0
    
    def log_action(self, action: str, details: str):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.action_log.append({"timestamp": timestamp, "action": action, "details": details})
        with open("rescue_agent_trace.log", "a") as f:
            f.write(f"[{timestamp}] {action}: {details}\n")
    
    def generate_simulated_event(self):
        event_types = ["Earthquake", "Flood", "Fire"]
        locations = ["Downtown District", "Harbor Area", "Industrial Zone"]
        self.current_event = DisasterEvent(
            event_type=random.choice(event_types),
            severity=random.randint(2, 5),
            location=random.choice(locations),
            affected_people=random.randint(20, 150)
        )
        self.mission_count += 1
    
    async def setup(self):
        print("\n" + "="*70)
        print("RESCUE AGENT INITIALIZATION")
        print("="*70)
        print(f"Agent ID: {self.jid}")
        print("="*70 + "\n")
        
        with open("rescue_agent_trace.log", "w") as f:
            f.write("RESCUE AGENT EXECUTION TRACE\n")
            f.write(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        fsm = RescueFSMBehaviour()
        
        fsm.add_state(name="STANDBY", state=StandbyState(), initial=True)
        fsm.add_state(name="ASSESS", state=AssessState())
        fsm.add_state(name="RESCUE", state=RescueState())
        fsm.add_state(name="MEDICAL", state=MedicalAidState())
        fsm.add_state(name="EVACUATE", state=EvacuateState())
        fsm.add_state(name="COMPLETE", state=CompleteState())
        
        fsm.add_transition(source="STANDBY", dest="ASSESS")
        fsm.add_transition(source="ASSESS", dest="RESCUE")
        fsm.add_transition(source="ASSESS", dest="MEDICAL")
        fsm.add_transition(source="ASSESS", dest="EVACUATE")
        fsm.add_transition(source="RESCUE", dest="MEDICAL")
        fsm.add_transition(source="MEDICAL", dest="COMPLETE")
        fsm.add_transition(source="EVACUATE", dest="COMPLETE")
        fsm.add_transition(source="COMPLETE", dest="STANDBY")
        
        self.add_behaviour(fsm)

def load_credentials():
    config_file = "config.json"
    if not os.path.exists(config_file):
        print(f"\nERROR: {config_file} not found!")
        print('Create a config.json file with your credentials like:')
        print('{"jid": "yourusername@xmpp.jp","password": "yourpassword"}')
        return None, None
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
            return config.get('jid'), config.get('password')
    except Exception as e:
        print(f"\nERROR reading config: {str(e)}")
        return None, None

# Main
async def main():
    print("\n" + "="*80)
    print("LAB 3: GOALS, EVENTS, AND REACTIVE BEHAVIOR")
    print("="*80 + "\n")
    
    JID, PASSWORD = load_credentials()
    if not JID or not PASSWORD:
        print("Please set up your credentials first.")
        return
    
    print(f"Starting agent: {JID}\n")
    
    agent = RescueAgent(JID, PASSWORD)
    await agent.start()
    
    print("RescueAgent started successfully\n")
    print("="*80)
    print("Press Ctrl+C to stop the agent")
    print("="*80 + "\n")
    
    try:
        await asyncio.sleep(60)
    except KeyboardInterrupt:
        print("\n" + "="*80)
        print("Stopping RescueAgent...")
        print("="*80)
    
    await agent.stop()
    
    print("\n" + "="*80)
    print("SESSION SUMMARY")
    print("="*80)
    print(f"Missions Completed: {agent.mission_count}")
    print(f"Actions Logged: {len(agent.action_log)}")
    print(f"Trace File: rescue_agent_trace.log")
    print("="*80 + "\n")

if __name__ == "__main__":
    asyncio.run(main())