from tm1637 import TM1637
# ^ has errors with this on the pi

class DigitDisplay:
    # hardcode pins here:
    clks = [27, None, 27, None, None]
    dios = [17, None, 17, None, None]

    displays = []
    clear = [0, 0, 0, 0]

    def __init__(self, routes):
        # need to make it so max routes I can give is 5 (thats how many displays I have)
        self.routes = routes

        for i in range(len(routes)):
            tm = TM1637(clk=self.clks[i], dio=self.dios[i])
            self.displays.append(tm)

    def display_estimate(self, rt, in_est, out_est):
        index = self.routes.index(rt)
        self.displays[index].numbers(int(in_est), int(out_est), colon=True)