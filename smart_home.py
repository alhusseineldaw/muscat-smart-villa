"""Muscat Smart Villa - automation controller.
Devices, zones, scenes and schedules for a smart villa.
Author: Alhussein Eldaw, Rawabi Systems, Muscat, Oman.
"""
from dataclasses import dataclass, field

@dataclass
class Device:
    name: str
    zone: str
    kind: str  # light, ac, curtain, gate, camera
    state: dict = field(default_factory=dict)
    def set(self, **state):
        self.state.update(state)
        print(f"{self.zone:10} {self.name:22} -> {self.state}")

@dataclass
class Villa:
    devices: dict = field(default_factory=dict)
    def add(self, device):
        self.devices[device.name] = device
        return device
    def zone(self, zone, kind=None):
        return [d for d in self.devices.values()
                if d.zone == zone and (kind is None or d.kind == kind)]
    def all_of(self, kind):
        return [d for d in self.devices.values() if d.kind == kind]

    # --- Scenes ---
    def scene_welcome(self):
        print("== Scene: Welcome ==")
        self.devices["Gate"].set(open=True)
        for d in self.zone("Garden", "light"):
            d.set(on=True, brightness=80)
        for d in self.zone("Living", "ac"):
            d.set(on=True, temp=23)
        for d in self.zone("Living", "light"):
            d.set(on=True, brightness=70)

    def scene_movie(self):
        print("== Scene: Movie ==")
        for d in self.zone("Living", "curtain"):
            d.set(position=0)
        for d in self.zone("Living", "light"):
            d.set(on=True, brightness=15)
        for d in self.zone("Living", "ac"):
            d.set(on=True, temp=22)

    def scene_away(self):
        print("== Scene: Away (presence simulation) ==")
        for d in self.all_of("ac"):
            d.set(on=False)
        for d in self.all_of("camera"):
            d.set(recording=True, motion_alert=True)
        for d in self.zone("Garden", "light"):
            d.set(on=True, brightness=60)

def build_villa():
    v = Villa()
    v.add(Device("Gate", "Entrance", "gate"))
    v.add(Device("Garden Lights", "Garden", "light"))
    v.add(Device("Living Lights", "Living", "light"))
    v.add(Device("Living AC", "Living", "ac"))
    v.add(Device("Living Curtains", "Living", "curtain"))
    v.add(Device("Majlis AC", "Majlis", "ac"))
    v.add(Device("Main Camera", "Entrance", "camera"))
    return v

if __name__ == "__main__":
    villa = build_villa()
    villa.scene_welcome()
    villa.scene_movie()
    villa.scene_away()
