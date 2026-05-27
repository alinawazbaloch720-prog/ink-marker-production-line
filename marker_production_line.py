import random
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class QualityState(Enum):
    GOOD = "GOOD"
    BAD  = "BAD"


@dataclass
class Component:
    name:          str
    serial:        str          = field(default_factory=lambda: hex(random.randint(0, 0xFFFFFF))[2:].upper())
    quality:       QualityState = QualityState.GOOD
    defect_reason: str          = ""
    made_at:       str          = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))



@dataclass
class InkMarker:
    barrel:        Component
    ink:           Component
    tip:           Component
    cap:           Component
    label:         Component
    serial:        str          = field(default_factory=lambda: hex(random.randint(0, 0xFFFFFF))[2:].upper())
    quality:       QualityState = QualityState.GOOD
    defect_reason: str          = ""          


class ComponentMaker:
    DEFECT_REASONS = {
        "Barrel": ["Warped body", "Short shot", "Dimensional OOT"],
        "Ink":    ["Under-fill", "Wrong colour", "Seal failure"],
        "Tip":    ["Frayed tip", "Wrong width", "Contamination"],
        "Cap":    ["Broken clip", "Cap too loose", "Colour mismatch"],
        "Label":  ["Misprint", "Adhesive fail", "Label wrinkle"],
    }

    def __init__(self, name: str, defect_rate: float = 0.08):
        self.name        = name
        self.defect_rate = defect_rate
        self.made        = 0
        self.rejected    = 0

    def process(self) -> Component:
        self.made += 1
        part = Component(name=self.name)
        if random.random() < self.defect_rate:
            part.quality       = QualityState.BAD
            part.defect_reason = random.choice(
                self.DEFECT_REASONS.get(self.name, ["Unknown defect"])
            )
            self.rejected += 1
        return part


class QualityControl:
    def __init__(self, detection_rate: float = 0.95):
        self.detection_rate = detection_rate
        self.inspected      = 0
        self.rejected       = 0
        self.escaped        = 0

    def process(self, part: Component):
        self.inspected += 1
        if part.quality == QualityState.BAD:
            if random.random() < self.detection_rate:
                self.rejected += 1
                return None
            else:
                self.escaped += 1
                return part
        return part


class AssemblyStation:
    ASSEMBLY_DEFECTS = [
        "Cap not fully seated",
        "Tip off-centre",
        "Label misaligned",
        "Cartridge retention clip missing",
    ]

    def __init__(self, defect_rate: float = 0.04):
        self.defect_rate = defect_rate
        self.assembled   = 0
        self.rejected    = 0

    
    def process(self, barrel, ink, tip, cap, label) -> InkMarker:
        self.assembled += 1
        marker = InkMarker(barrel=barrel, ink=ink, tip=tip, cap=cap, label=label)
        if random.random() < self.defect_rate:
            marker.quality       = QualityState.BAD
            marker.defect_reason = random.choice(self.ASSEMBLY_DEFECTS)  # ← ADDED
            self.rejected += 1
        return marker if marker.quality == QualityState.GOOD else None


class ProductionLine:
    ALARM_WINDOW      = 20
    ALARM_REJECT_RATE = 0.30

    def __init__(self):
        self.barrel_maker = ComponentMaker("Barrel", defect_rate=0.06)
        self.ink_maker    = ComponentMaker("Ink",    defect_rate=0.05)
        self.tip_maker    = ComponentMaker("Tip",    defect_rate=0.07)
        self.cap_maker    = ComponentMaker("Cap",    defect_rate=0.04)
        self.label_maker  = ComponentMaker("Label",  defect_rate=0.04)

        self.qc       = QualityControl(detection_rate=0.95)
        self.assembly = AssemblyStation(defect_rate=0.04)

        self.bins = {
            "barrel": deque(maxlen=10),
            "ink":    deque(maxlen=10),
            "tip":    deque(maxlen=10),
            "cap":    deque(maxlen=10),
            "label":  deque(maxlen=10),
        }

        self.shipped  = 0
        self.rejected = 0
        self.alarm    = False
        self._recent: deque = deque(maxlen=self.ALARM_WINDOW)

       
        self.temperature: float = 22.0   

    def run_cycle(self) -> dict:
        makers = [
            (self.barrel_maker, self.bins["barrel"]),
            (self.ink_maker,    self.bins["ink"]),
            (self.tip_maker,    self.bins["tip"]),
            (self.cap_maker,    self.bins["cap"]),
            (self.label_maker,  self.bins["label"]),
        ]

        cycle_rejected = 0

        for maker, buf in makers:
            part    = maker.process()
            checked = self.qc.process(part)
            if checked:
                buf.append(checked)
            else:
                self.rejected  += 1
                cycle_rejected += 1

        assembled_this_cycle = False
        if all(len(q) > 0 for q in self.bins.values()):
            marker = self.assembly.process(
                self.bins["barrel"].popleft(),
                self.bins["ink"].popleft(),
                self.bins["tip"].popleft(),
                self.bins["cap"].popleft(),
                self.bins["label"].popleft(),
            )
            if marker:
                self.shipped        += 1
                assembled_this_cycle = True
            else:
                self.rejected  += 1
                cycle_rejected += 1

        self._recent.append(cycle_rejected == 0 and assembled_this_cycle)
        if len(self._recent) >= 5:
            bad_cycles  = sum(1 for g in self._recent if not g)
            reject_rate = bad_cycles / len(self._recent)
            self.alarm  = reject_rate > self.ALARM_REJECT_RATE
        else:
            self.alarm = False

        
        if self.alarm:
            self.temperature = round(random.uniform(62, 72), 2)
        else:
            self.temperature = round(random.uniform(55, 64), 2)

        return {
            "good":          self.shipped,
            "reject":        self.rejected,
            "alarm":         self.alarm,
            "temperature":   self.temperature,   
            "defect_reason": "High reject rate detected" if self.alarm else "No active defect",
        }
