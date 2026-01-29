import asyncio
import json
import os
import random
import time
from datetime import datetime
from enum import Enum
from typing import Dict, List

from spade.agent import Agent
from spade.behaviour import PeriodicBehaviour


class DisasterType(Enum):
    FLOOD = "Flood"
    EARTHQUAKE = "Earthquake"
    FIRE = "Fire"


class SeverityLevel(Enum):
    LOW = 1
    MODERATE = 2
    HIGH = 3
    CRITICAL = 4
    CATASTROPHIC = 5


class Location:
    def __init__(self, name: str, latitude: float, longitude: float):
        self.name = name
        self.latitude = latitude
        self.longitude = longitude
    
    def __str__(self):
        return f"{self.name} ({self.latitude}, {self.longitude})"


class DisasterEvent:
    def __init__(self, disaster_type: DisasterType, severity: SeverityLevel, 
                 location: Location, affected_population: int):
        self.disaster_type = disaster_type
        self.severity = severity
        self.location = location
        self.affected_population = affected_population
        self.timestamp = datetime.now()
        self.id = f"EVENT_{int(time.time() * 1000)}"
    
    def __str__(self):
        return (f"[{self.id}] {self.disaster_type.value} - "
                f"Severity: {self.severity.name} at {self.location.name} "
                f"(Affected: {self.affected_population} people) "
                f"[{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}]")
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "type": self.disaster_type.value,
            "severity": self.severity.name,
            "severity_level": self.severity.value,
            "location_name": self.location.name,
            "latitude": self.location.latitude,
            "longitude": self.location.longitude,
            "affected_population": self.affected_population,
            "timestamp": self.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        }


class EnvironmentConditions:
    def __init__(self):
        self.temperature = 25.0
        self.humidity = 60.0
        self.wind_speed = 10.0
        self.air_quality = 50
        self.visibility = 10.0
        self.timestamp = datetime.now()
    
    def update(self):
        self.temperature += random.uniform(-2, 2)
        self.humidity += random.uniform(-5, 5)
        self.wind_speed += random.uniform(-3, 3)
        self.air_quality += random.randint(-10, 10)
        self.visibility += random.uniform(-1, 1)
        self.temperature = max(0, min(50, self.temperature))
        self.humidity = max(0, min(100, self.humidity))
        self.wind_speed = max(0, min(100, self.wind_speed))
        self.air_quality = max(0, min(500, self.air_quality))
        self.visibility = max(0, min(20, self.visibility))
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict:
        return {
            "temperature": round(self.temperature, 2),
            "humidity": round(self.humidity, 2),
            "wind_speed": round(self.wind_speed, 2),
            "air_quality": self.air_quality,
            "visibility": round(self.visibility, 2),
            "timestamp": self.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def __str__(self):
        return (f"Temp: {self.temperature:.1f}°C, Humidity: {self.humidity:.1f}%, "
                f"Wind: {self.wind_speed:.1f}km/h, AQI: {self.air_quality}, "
                f"Visibility: {self.visibility:.1f}km")


class DisasterEnvironment:
    def __init__(self):
        self.locations = self._initialize_locations()
        self.active_events: List[DisasterEvent] = []
        self.event_history: List[DisasterEvent] = []
        self.conditions = EnvironmentConditions()
        self.event_probability = 0.3
    
    def _initialize_locations(self) -> List[Location]:
        return [
            Location("Downtown District", 5.6037, -0.1870),
            Location("Harbor Area", 5.5500, -0.2167),
            Location("Industrial Zone", 5.6500, -0.1500),
            Location("Residential Suburbs", 5.5800, -0.2200),
            Location("Medical District", 5.6100, -0.1800),
        ]
    
    def generate_event(self) -> DisasterEvent:
        disaster_type = random.choice(list(DisasterType))
        severity = random.choice(list(SeverityLevel))
        location = random.choice(self.locations)
        affected_population = random.randint(10, 5000)
        event = DisasterEvent(disaster_type, severity, location, affected_population)
        self.active_events.append(event)
        self.event_history.append(event)
        return event
    
    def check_for_events(self) -> List[DisasterEvent]:
        new_events = []
        if random.random() < self.event_probability:
            new_events.append(self.generate_event())
        return new_events
    
    def update_conditions(self):
        self.conditions.update()
    
    def get_percepts(self) -> Dict:
        return {
            "conditions": self.conditions.to_dict(),
            "active_events": [event.to_dict() for event in self.active_events],
            "num_active_events": len(self.active_events),
            "locations_monitored": len(self.locations),
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def get_critical_events(self) -> List[DisasterEvent]:
        return [event for event in self.active_events 
                if event.severity in [SeverityLevel.CRITICAL, SeverityLevel.CATASTROPHIC]]
    
    def get_status_summary(self) -> str:
        critical_count = len(self.get_critical_events())
        return (f"Environment Status: {len(self.active_events)} active events "
                f"({critical_count} critical), Conditions: {self.conditions}")


_environment_instance = None
def get_environment() -> DisasterEnvironment:
    global _environment_instance
    if _environment_instance is None:
        _environment_instance = DisasterEnvironment()
    return _environment_instance


class SensorBehaviour(PeriodicBehaviour):
    def __init__(self, period, environment: DisasterEnvironment, log_file: str):
        super().__init__(period=period)
        self.environment = environment
        self.log_file = log_file
        self.perception_count = 0
        self._initialize_log_file()
    
    def _initialize_log_file(self):
        with open(self.log_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("SENSOR AGENT EVENT LOG\n")
            f.write(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")
    
    def log_event(self, message: str, data: dict = None):
        with open(self.log_file, 'a') as f:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"[{timestamp}] {message}\n")
            if data:
                f.write(json.dumps(data, indent=2) + "\n")
            f.write("\n")
    
    async def run(self):
        self.perception_count += 1
        print(f"\n{'='*70}")
        print(f"[PERCEPTION CYCLE #{self.perception_count}]")
        print(f"{'='*70}")
        new_events = self.environment.check_for_events()
        if new_events:
            for event in new_events:
                print(f"DETECTED NEW EVENT: {event}")
                self.log_event(f"NEW DISASTER EVENT DETECTED: {event.disaster_type.value}", event.to_dict())
                if event.severity.value >= 4:
                    print(f"CRITICAL ALERT: {event.disaster_type.value} at {event.location.name}")
                    self.log_event(f"CRITICAL ALERT: High severity event detected", {"event_id": event.id, "severity": event.severity.name})
        else:
            print("No new events detected")
        self.environment.update_conditions()
        conditions = self.environment.conditions
        print(f"\nENVIRONMENTAL CONDITIONS:")
        print(f"   Temperature: {conditions.temperature:.1f}°C")
        print(f"   Humidity: {conditions.humidity:.1f}%")
        print(f"   Wind Speed: {conditions.wind_speed:.1f} km/h")
        print(f"   Air Quality Index: {conditions.air_quality}")
        print(f"   Visibility: {conditions.visibility:.1f} km")
        if self.perception_count % 5 == 0:
            self.log_event("Environmental Conditions Update", conditions.to_dict())
        if conditions.air_quality > 150:
            print(f"WARNING: Poor air quality detected (AQI: {conditions.air_quality})")
            self.log_event("HAZARD: Poor air quality", {"aqi": conditions.air_quality})
        if conditions.wind_speed > 50:
            print(f"WARNING: High wind speed detected ({conditions.wind_speed:.1f} km/h)")
            self.log_event("HAZARD: High wind speed", {"wind_speed": conditions.wind_speed})
        active_events = self.environment.active_events
        critical_events = self.environment.get_critical_events()
        print(f"\nACTIVE EVENTS SUMMARY:")
        print(f"   Total Active Events: {len(active_events)}")
        print(f"   Critical Events: {len(critical_events)}")
        if critical_events:
            print(f"\nCRITICAL EVENTS REQUIRING ATTENTION:")
            for event in critical_events:
                print(f"   - {event}")
        percepts = self.environment.get_percepts()
        print(f"\nCOMPLETE PERCEPTS:")
        print(f"   Locations Monitored: {percepts['locations_monitored']}")
        print(f"   Active Events: {percepts['num_active_events']}")
        if self.perception_count % 3 == 0:
            self.log_event("Perception Cycle Summary", {
                "cycle_number": self.perception_count,
                "active_events": percepts['num_active_events'],
                "critical_events": len(critical_events),
                "conditions": conditions.to_dict()
            })
        print(f"{'='*70}\n")


class SensorAgent(Agent):
    def __init__(self, jid: str, password: str, monitoring_interval: float = 5.0, log_file: str = "sensor_agent.log"):
        super().__init__(jid, password)
        self.monitoring_interval = monitoring_interval
        self.log_file = log_file
        self.environment = get_environment()
    
    async def setup(self):
        print("\n" + "="*70)
        print("SENSOR AGENT INITIALIZATION")
        print("="*70)
        print(f"Agent ID: {self.jid}")
        print(f"Monitoring Interval: {self.monitoring_interval} seconds")
        print(f"Log File: {self.log_file}")
        print(f"Environment: {len(self.environment.locations)} locations monitored")
        print("="*70 + "\n")
        sensor_behaviour = SensorBehaviour(period=self.monitoring_interval, environment=self.environment, log_file=self.log_file)
        self.add_behaviour(sensor_behaviour)
        print("Sensor behaviour activated")
        print("Agent is now monitoring the environment...\n")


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


async def main():
    print("\n" + "="*80)
    print("LAB 2: PERCEPTION AND ENVIRONMENT MODELING")
    print("Disaster Response & Relief Coordination System")
    print("="*80 + "\n")
    JID, PASSWORD = load_credentials()
    if not JID or not PASSWORD:
        print("Please set up your credentials first.")
        return
    environment = get_environment()
    print(f"Disaster environment initialized")
    print(f"  Monitoring {len(environment.locations)} locations")
    print(f"  Initial conditions: {environment.conditions}\n")
    MONITORING_INTERVAL = 5.0
    LOG_FILE = "sensor_agent.log"
    agent = SensorAgent(JID, PASSWORD, MONITORING_INTERVAL, LOG_FILE)
    await agent.start()
    print(f"SensorAgent started successfully")
    print(f"Monitoring every {MONITORING_INTERVAL} seconds")
    print(f"Logging to: {LOG_FILE}")
    print("\n" + "="*80)
    print("Press Ctrl+C to stop the agent")
    print("="*80 + "\n")
    try:
        await asyncio.sleep(60)
    except KeyboardInterrupt:
        print("\n\n" + "="*80)
        print("Stopping SensorAgent...")
        print("="*80)
    await agent.stop()
    print("\n" + "="*80)
    print("SENSOR AGENT SESSION SUMMARY")
    print("="*80)
    print(f"Total Events in History: {len(environment.event_history)}")
    print(f"Active Events: {len(environment.active_events)}")
    print(f"Log File: {LOG_FILE}")
    print("\nEvent History:")
    for event in environment.event_history:
        print(f"  - {event}")
    print("="*80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
