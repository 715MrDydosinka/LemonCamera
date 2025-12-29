import os

class GPIO:

    PIN       : int
    DIRECTION : bool

    def __init__(self, pin, direction):
        self.PIN = pin
        self.DIRECTION = direction
        if not os.path.exists(f"/sys/class/gpio/gpio{self.PIN}"):
            with open("/sys/class/gpio/export", 'w') as f:
                f.write(str(self.PIN))

        with open(f"/sys/class/gpio/gpio{pin}/direction", 'w') as f:
            if self.DIRECTION:
                f.write("in")
            else:
                f.write("out")

    def free(self):
        with open("/sys/class/gpio/unexport", 'w') as f:
            f.write(str(self.PIN))



class LED(GPIO):
    STATE: bool

    def __init__(self, pin, state):
        self.STATE = state
        super().__init__(pin, False)
#        self.set_state(self.STATE)

    def set_state(self, state):
        self.STATE = state
        with open(f"/sys/class/gpio/gpio{self.PIN}/value", 'w') as f:
            f.write("1" if self.STATE else "0")

    def get_state(self):
        return self.STATE

    def on(self):
        self.set_state(1)

    def off(self):
        self.set_state(0)



class Button(GPIO):
    # 0 - PullDown; 1 - PullUp
    PULL: bool
    # 0 - ActiveLow; 1 - ActiveHigh
    ACTIVE: bool

    def __init__(self, pin, active):
        self.ACTIVE = active
        super().__init__(pin, True)
        self.set_active(self.ACTIVE)

    def set_active(self, mode):
        pin_offset = self.PIN
        if os.path.exists(f"/sys/class/gpio/gpio{pin_offset}/active_low"):
            with open(f"/sys/class/gpio/gpio{pin_offset}/active_low", 'w') as f:
                f.write(str(self.ACTIVE))

    def is_pressed(self) -> bool:
        with open(f"/sys/class/gpio/gpio{self.PIN}/value", 'r') as f:
            return f.read().strip() == str("1" if self.ACTIVE else "0")
