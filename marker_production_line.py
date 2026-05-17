from dataclasses import dataclass
        )


class ProductionLine:

    def __init__(self):

        self.barrel_maker = ComponentMaker("Barrel")
        self.ink_maker = ComponentMaker("Ink")
        self.tip_maker = ComponentMaker("Tip")
        self.cap_maker = ComponentMaker("Cap")
        self.label_maker = ComponentMaker("Label")

        self.qc = QualityControl()
        self.assembly = AssemblyStation()

        self.shipped = 0
        self.rejected = 0

        self.alarm = False

    def run_cycle(self):

        bins = {
            "barrel": deque(),
            "ink": deque(),
            "tip": deque(),
            "cap": deque(),
            "label": deque(),
        }

        makers = [
            (self.barrel_maker, bins["barrel"]),
            (self.ink_maker, bins["ink"]),
            (self.tip_maker, bins["tip"]),
            (self.cap_maker, bins["cap"]),
            (self.label_maker, bins["label"]),
        ]

        for maker, queue in makers:

            item = maker.process()
            checked = self.qc.process(item)

            if checked:
                queue.append(checked)
            else:
                self.rejected += 1

        if all(len(q) > 0 for q in bins.values()):

            marker = self.assembly.process(
                bins["barrel"].popleft(),
                bins["ink"].popleft(),
                bins["tip"].popleft(),
                bins["cap"].popleft(),
                bins["label"].popleft(),
            )

            if marker:
                self.shipped += 1
            else:
                self.rejected += 1

        if self.rejected > 5:
            self.alarm = True
        else:
            self.alarm = False

        return {
            "good": self.shipped,
            "reject": self.rejected,
            "alarm": self.alarm
        }