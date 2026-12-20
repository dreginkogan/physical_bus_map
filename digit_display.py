from tm1637 import TM1637
# ^ has errors with this on the pi

class DigitDisplay:
    # hardcode pins here:
    clks = [27, 24, 10, None, None]
    dios = [17, 23, 9, None, None]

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
        in_est = "0" + in_est if len(in_est) == 1 else in_est
        out_est = "0" + out_est if len(out_est) == 1 else out_est
        self.displays[index].show(in_est+out_est)