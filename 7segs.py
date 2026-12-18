import tm1637
import time

tm = tm1637.TM1637(clk=27, dio=17)
clear = [0, 0, 0, 0]

tm.write(clear)
time.sleep(1)
s = 'what the sigma'
tm.scroll(s, delay=250)
time.sleep(2)
print("yay")