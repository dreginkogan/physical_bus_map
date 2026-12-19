import xmltodict
import requests
import json

from load_api_key import PRT_API_KEY

with open('routes.json') as f:
    routes_data = json.load(f)
    routes_dict = routes_data["ROUTES"]
    routes_list = ",".join([route for route in routes_dict])

stp_ids = []
for route in routes_dict.keys():
    stp_ids.append(routes_dict[route]["INBOUNDSTPID"])
    stp_ids.append(routes_dict[route]["OUTBOUNDSTPID"])

stp_ids_list = ",".join([stop for stop in stp_ids])

predictions_data = xmltodict.parse(
                requests.get(
                    f"http://realtime.portauthority.org/bustime/api/v3/getpredictions?key={PRT_API_KEY}&stpid={stp_ids_list}&rt={routes_list}&rtpidatafeed=Port Authority Bus"
                ).text, force_list="prd"
) # this works, now i just need to extract the data I want

# print(predictions_data['bustime-response']['error'])
# print()
print(predictions_data['bustime-response']['prd'])

for i in predictions_data['bustime-response']['prd']:
    print(i['rt'])
    print(i['rtdir'])
    print(i['prdctdn'])
    print(i['stpnm'])
    print(i['stpid'])
    print()