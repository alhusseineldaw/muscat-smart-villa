"""Muscat Smart Villa - professional automation controller (v2.0).
Rooms/zones, lights, AC, curtains, gate, intercom, CCTV, scenes,
schedules, security modes (home/away/night), energy estimation,
device health, event log, installation quote with VAT, JSON report,
self-tests. Author: Alhussein Eldaw, Rawabi Systems, Muscat, Oman.
Run: python smart_home.py  |  python smart_home.py --test
"""
import argparse, json
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
VAT=0.05; KINDS=('light','ac','curtain','gate','lock','intercom','camera','sensor')
@dataclass
class Device:
    name: str; zone: str; kind: str; watts: float=0.0; price_omr: float=0.0
    online: bool=True; state: dict=field(default_factory=dict)
    def __post_init__(self):
        if self.kind not in KINDS: raise ValueError('unknown kind '+self.kind)
        self.state.setdefault('on',False)
    def set(self,**state):
        if 'brightness' in state and not 0<=state['brightness']<=100: raise ValueError('brightness 0-100')
        if 'temp_c' in state and not 16<=state['temp_c']<=30: raise ValueError('temp_c 16-30')
        if 'open_pct' in state and not 0<=state['open_pct']<=100: raise ValueError('open_pct 0-100')
        self.state.update(state); return self.state
    @property
    def power_now_w(self): return self.watts if self.state.get('on') else 0.0
class Villa:
    def __init__(self,name='Muscat Smart Villa'):
        self.name=name; self.devices={}; self.mode='home'; self.log=[]
    def add(self,device):
        if device.name in self.devices: raise ValueError('duplicate device')
        self.devices[device.name]=device; return device
    def zone(self,zone,kind=None):
        return [d for d in self.devices.values() if d.zone==zone and (kind is None or d.kind==kind)]
    def all_of(self,kind): return [d for d in self.devices.values() if d.kind==kind]
    def _log(self,msg): self.log.append({'at':datetime.now(timezone.utc).isoformat(),'event':msg})
    def scene(self,name):
        scenes={'morning':self._morning,'movie':self._movie,'away':self._away,'night':self._night,'welcome':self._welcome}
        if name not in scenes: raise ValueError('unknown scene '+name)
        scenes[name](); self._log('scene:'+name); return name
    def _morning(self):
        for d in self.all_of('curtain'): d.set(on=True,open_pct=100)
        for d in self.all_of('light'): d.set(on=False)
        for d in self.all_of('ac'): d.set(on=True,temp_c=24)
    def _movie(self):
        for d in self.zone('living','light'): d.set(on=True,brightness=20)
        for d in self.zone('living','curtain'): d.set(on=True,open_pct=0)
        for d in self.zone('living','ac'): d.set(on=True,temp_c=23)
    def _away(self):
        self.mode='away'
        for d in self.all_of('light')+self.all_of('ac'): d.set(on=False)
        for d in self.all_of('lock'): d.set(on=True,locked=True)
        for d in self.all_of('camera'): d.set(on=True,recording=True,alerts=True)
        for d in self.all_of('gate'): d.set(on=True,open_pct=0)
    def _night(self):
        self.mode='night'
        for d in self.all_of('lock'): d.set(on=True,locked=True)
        for d in self.zone('bedroom','ac'): d.set(on=True,temp_c=23)
        for d in self.zone('garden','light'): d.set(on=True,brightness=60)
    def _welcome(self):
        self.mode='home'
        for d in self.all_of('gate'): d.set(on=True,open_pct=100)
        for d in self.zone('living','light'): d.set(on=True,brightness=80)
        for d in self.all_of('ac'): d.set(on=True,temp_c=24)
    def schedule(self):
        return [('06:30','morning'),('13:00','away'),('18:30','welcome'),('21:00','movie'),('23:30','night')]
    def run_schedule_at(self,hhmm):
        for t,scene in self.schedule():
            if t==hhmm: return self.scene(scene)
        return None
    def energy_kwh_per_day(self,hours_on=8):
        return round(sum(d.power_now_w for d in self.devices.values())*hours_on/1000,2)
    def health(self):
        online=sum(d.online for d in self.devices.values())
        return {'devices':len(self.devices),'online':online,'offline':len(self.devices)-online,
          'by_kind':dict(Counter(d.kind for d in self.devices.values())),
          'zones':sorted(set(d.zone for d in self.devices.values())),'mode':self.mode}
    def quote(self,installation_pct=20):
        equipment=round(sum(d.price_omr for d in self.devices.values()),3)
        install=round(equipment*installation_pct/100,3); sub=round(equipment+install,3); vat=round(sub*VAT,3)
        return {'equipment_omr':equipment,'installation_omr':install,'subtotal_omr':sub,'vat_omr':vat,'total_omr':round(sub+vat,3)}
    def report(self):
        return {'villa':self.name,'health':self.health(),'power_now_w':sum(d.power_now_w for d in self.devices.values()),
          'energy_kwh_day_est':self.energy_kwh_per_day(),'schedule':self.schedule(),'quote':self.quote(),'log':self.log[-5:]}
def build_demo():
    v=Villa()
    data=[('Living Lights','living','light',60,45),('Living AC','living','ac',1800,320),('Living Curtains','living','curtain',40,120),
      ('Majlis Lights','majlis','light',80,55),('Majlis AC','majlis','ac',2400,420),('Bedroom AC','bedroom','ac',1500,300),
      ('Bedroom Lights','bedroom','light',40,35),('Garden Lights','garden','light',100,70),('Main Gate','garden','gate',250,350),
      ('Front Door Lock','entrance','lock',5,39),('Video Intercom','entrance','intercom',12,55),
      ('Gate Camera','garden','camera',8,18.5),('Yard Camera','garden','camera',8,18.5),('Motion Sensor','entrance','sensor',2,12)]
    for n,z,k,w,p in data: v.add(Device(n,z,k,w,p))
    return v
def demo():
    v=build_demo(); v.scene('welcome'); v.scene('movie')
    print(json.dumps(v.report(),indent=2))
def self_test():
    v=build_demo(); assert len(v.devices)==14 and len(v.all_of('camera'))==2
    v.scene('away'); assert v.mode=='away'
    assert all(not d.state['on'] for d in v.all_of('ac'))
    assert all(d.state.get('locked') for d in v.all_of('lock'))
    assert v.run_schedule_at('06:30')=='morning'
    assert v.devices['Living Curtains'].state['open_pct']==100
    try:
        v.devices['Living AC'].set(temp_c=10); raise AssertionError('temp check failed')
    except ValueError: pass
    assert v.quote()['total_omr']>v.quote()['equipment_omr']
    print('ALL TESTS PASSED: muscat-smart-villa')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--test',action='store_true'); a=ap.parse_args()
    self_test() if a.test else demo()
