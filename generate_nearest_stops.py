from time import time, sleep
import requests
import xmltodict
import os
import json

from load_api_key import PRT_API_KEY

dirs = ["INBOUND", "OUTBOUND"]
home_coords = open("home_coords.txt").read().split()
home_coords = (float(home_coords[0]), float(home_coords[1]))

def find_nearest_stop(data, home_coords):
    min_sq_dist = 10000
    closest_stop_id = 0
    closest_stop_coords = (0,0)
    closest_stop_name = ""
    for i in data["bustime-response"]["stop"]:
        stpid = i["stpid"]
        name = i["stpnm"]
        coord = (float(i["lat"]), float(i['lon']))
        dist = (home_coords[0]-coord[0])**2 + (home_coords[1]-coord[1])**2
        if dist<min_sq_dist:
            min_sq_dist=dist
            closest_stop_id=stpid
            closest_stop_coords = coord
            closest_stop_name = name

    return closest_stop_id, closest_stop_coords, closest_stop_name

def update_json():
    for route in routes_list:

        for dr in dirs:
            data = xmltodict.parse(requests.get(f"http://realtime.portauthority.org/bustime/api/v3/getstops?key={PRT_API_KEY}&rt={route}&rtpidatafeed=Port Authority Bus&dir={dr}").text)

            stpid, stpcoord, stpnm = find_nearest_stop(data, home_coords)

            route_data["ROUTES"][route][dr+"STPID"] = stpid
            route_data["ROUTES"][route][dr+"STPCOORD"] = stpcoord
            route_data["ROUTES"][route][dr+"STPNM"] = stpnm
            

with open('routes.json') as f:
    route_data = json.load(f)
    routes_dict = route_data["ROUTES"]
    routes_list = list(routes_dict.keys())

update_json()

with open('routes.json', "w") as f:
    json.dump(route_data, f)