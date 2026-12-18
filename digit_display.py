import tm1637
import time

class DigitDisplay:
    # hardcode pins here:
    clks = [27, None, None, None, None]
    dios = [17, None, None, None, None]

    displays = []
    clear = [0, 0, 0, 0]

    def __init__(self, routes):
        # need to make it so max routes I can give is 5 (thats how many displays I have)
        self.routes = routes

        for i in range(len(routes)):
            tm = tm1637.TM1637(clk=self.clks[i], dio=self.dios[i])
            self.displays.append(tm)

    def display_estimate(self, rt, in_est, out_est):
        # 0 for here, or set to arrive now
        # '-' for no prediction available
        # idk if i should do this here, prolly not

        index = self.routes.index(rt)
        self.displays[index].numbers(in_est, out_est, colon=True)