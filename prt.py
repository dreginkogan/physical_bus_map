from time import time, sleep
import requests
import xmltodict
import os
import json

from state import State, StateManager

from load_api_key import PRT_API_KEY

with open('routes.json') as f:
    routes_data = json.load(f)
    routes_dict = routes_data["ROUTES"]
    routes_list = ",".join([route for route in routes_dict])

map_corners = [(40.467143, -79.955775), (40.456565, -79.938941)]

# get list of stop ids
stp_ids = []
for route in routes_dict.keys():
    stp_ids.append(routes_dict[route]["INBOUNDSTPID"])
    stp_ids.append(routes_dict[route]["OUTBOUNDSTPID"])

def purge_outside_busses(vehicles, corners):
    """Returns a dict with busses that are only within the physical bounds of the map

    Parameters
    ----------
    vehicles : list
        list returned from api, e.g. vehicle_data["bustime-response"]["vehicle"]
    corners : list
        A list of two tuples demarcating the NW and SE corners of the map

    Returns
    -------
    dict
        vehicle dict with busses only within the defined bounds
    """
    new_vehicles_list = []

    for vehicle in vehicles:
        lat = float(vehicle["lat"])
        lon = float(vehicle["lon"])

        if lat<corners[0][0] and lat>corners[1][0] and lon>corners[0][1] and lon<corners[1][1]:
            new_vehicles_list.append(vehicle)

    return new_vehicles_list

def update_state_from_prt(state: State):
    # routes_list = ",".join([route for route in routes_dict])

    try:
        vehicle_data = xmltodict.parse(
                    requests.get(
                    f"http://realtime.portauthority.org/bustime/api/v3/getvehicles?key={PRT_API_KEY}&rt={routes_list}&rtpidatafeed=Port Authority Bus"
                    ).text, force_list=('vehicle',))
        
        vehicles_list = purge_outside_busses(vehicle_data["bustime-response"]["vehicle"], map_corners)

        # DEBUG
        # print("the vehicles that are in the map irl arn are:")
        # print()
        # for vehicle in vehicles_list:
        #     print(f"The Humble {vehicle["rt"]} heading {vehicle["rtdir"]}")
        # print()
        
        stp_ids_list = ",".join([stop for stop in stp_ids])

        predictions_data = xmltodict.parse(
                        requests.get(
                            f"http://realtime.portauthority.org/bustime/api/v3/getpredictions?key={PRT_API_KEY}&rt={routes_list}&stpid={stp_ids_list}&rtpidatafeed=Port Authority Bus"
                        ).text, force_list="prd"
        ) # this works, now i just need to extract the data I want

        # set all displays to '-', and then only update the ones that return preds
        predictions_dict = {}
        # for route in routes_dict.keys():
        #     if route in predictions_data['rt']:
        #         pred = {"dir": predictions_data[route][rtdir]}

        # sometimes doubles stops??
        for pred in predictions_data['bustime-response']['prd']:
            prd = {"prdctdn": pred["prdctdn"], "stpid": pred["stpid"], "stpnm": pred["stpnm"]}
            print(prd)
            print(pred["rt"]+pred["rtdir"])
            if pred["rt"]+pred["rtdir"] in predictions_dict:
                print(int(prd["prdctdn"]))
                if int(prd["prdctdn"]) < (predictions_dict[pred["rt"]+pred["rtdir"]]["prdctdn"]) or prd["prdctdn"]=="DUE":
                    predictions_dict.update({pred["rt"]+pred["rtdir"]: prd})
            

        print(predictions_dict)


  


        state.busses = vehicles_list
        state.estimates = predictions_dict

    except Exception as e:
        print(f"Error: {e}")


    # state.busses

def prt_loop(state_mgr: StateManager):
    while True:
        with state_mgr as state:
            update_state_from_prt(state)

            update_interval = 15 # TODO: modify interval depending on situational factors

            state.last_state_update = time()
            state.state_update_interval = update_interval


        sleep(update_interval)