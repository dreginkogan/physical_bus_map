from time import sleep
import board
import neopixel
import json

from state import State, StateManager

from coord_to_led import coords_to_led
from digit_display import DigitDisplay

LED_PIN = board.D18 # fyi this has to run on rpi, will throw errors if just ran on laptop 
LED_COUNT = 362
BRIGHTNESS = 0.6

stop_color = "333333" # make stops white for now, temporary

# auto_write = False means that changes won't show until pixels.show() is called
pixels = neopixel.NeoPixel(LED_PIN, LED_COUNT, brightness=BRIGHTNESS, auto_write=False)

digs = DigitDisplay(["88", "86", "64"]) # just 64 for now, temp


with open('routes.json') as f:
    routes_data = json.load(f)
    routes_list = list(routes_data["ROUTES"].keys())

def hex_to_rgb(value):
    value = value.lstrip('#')
    lv = len(value)
    return tuple(int(value[i:i + lv // 3], 16) for i in range(0, lv, lv // 3))

def get_stop_coords(rt, dir):
    with open('routes.json') as f:
        route_data = json.load(f)

    return route_data["ROUTES"][rt][dir+"STPCOORD"]

def update_display(state: State):
    pixels.fill((0, 0, 0)) #off for now

    # only lighting bus stops for busses on the map
    # eh nah idt this is the best thing?

    vehicles_list = state.busses

    for bus in vehicles_list:
        bus_rt = bus["rt"]
        bus_dir = bus["rtdir"]

        bus_lat = float(bus["lat"])
        bus_lon = float(bus["lon"])

        leds_to_light, color = coords_to_led(bus_rt, bus_dir, bus_lat, bus_lon)

        print(f"Lighting {leds_to_light} the color {color} for route {bus_rt} heading {bus_dir} at ({bus_lat}, {bus_lon})")
        
        stop_coord = get_stop_coords(bus["rt"], bus["rtdir"])
        # light these in white for now
        stop_leds, _ = coords_to_led(bus_rt, bus_dir, stop_coord[0], stop_coord[1])

        for led in stop_leds:
            pixels[led] = hex_to_rgb(stop_color)

        for led in leds_to_light:
            pixels[led] = hex_to_rgb(color)

    print()
    pixels.show()

    pass

def update_estimates(state: State):
    estimates_dict = state.estimates

    display = ["--", "--", "--", "--", "--", "--", "--", "--", "--", "--"]

    for estimate in estimates_dict:
        rt = estimate[:2]
        dr = estimate[2:]
        dr = 0 if dr=="INBOUND" else 1

        prd = estimates_dict[estimate]["prdctdn"]
        prd = "0" if prd=="DUE" else prd # haha pord

        display[routes_list.index(rt)*2+dr] = prd

    print(display)

    # i observed and the estimates dont seem to line up with the shown bus locations
    # maybe multiple estimates for one bus return, and it doesnt show the soonest one?
    digs.display_estimate("88", display[0], display[1])
    digs.display_estimate("86", display[2], display[3])
    digs.display_estimate("64", display[4], display[5])


def display_loop(state_mgr: StateManager):
    while True:
        with state_mgr as state:
            update_display(state)
            update_estimates(state)

        sleep(1) # temporarily this fast