import mysql.connector
import json
from datetime import datetime

base_path = r'C:\Users\hemanshu.marwadi\Desktop\Database_Connection\flight.json'

def load_json(data):
    with open(data,'r') as file:
        json_data = json.load(file)
        return json_data

def extract_json_data(extract_data):
    flight_data = []

    flight_id = extract_data.get('data').get('flightJourneys')
    for flight_key in flight_id:

        if "flightFare" in flight_key:
            for k in flight_key["flightFare"]:
                flight_details = dict()
                flight_details['Flight_Id'] = k.get('flightKeys')
                flight_details['Meal'] =  k.get('isFreeMealAvailable')
                flight_details['Refund'] = k.get('refundableType')
                for air_line in k['flightDetails']:
                    flight_details['AirLine_Name'] = air_line.get('headerTextWeb')
                    flight_details['AirLine_ID'] = air_line.get('airlineCode')
                    flight_details['DepartureTime'] = air_line.get('departureTime')
                    flight_details['ArrivalTime'] = air_line.get('arrivalTime')
                    for duration in air_line['layover']:
                        flight_details['Duration'] = duration.get('duration')
                for stops in k['flightFilter']:
                    flight_details['Stops'] = stops.get('stops')
                for price in k['fares']:
                    flight_details['Price'] = price.get('fareDetails').get('displayFare')
                    flight_details['FareType'] = price.get('fareType')
                    for cabin_class in price['fareMetadata']:
                        flight_details['Class'] = cabin_class.get('cabinClass')
                        flight_details['Baggage_Limit'] = cabin_class.get('baggageDetails').get('checkInBaggage')
                        flight_details['Hand_Baggage'] = cabin_class.get('baggageDetails').get('handBaggage')

                if "key" in flight_key:
                    for source in flight_key['key']:
                        flight_details['Source'] = source.get('origin')
                        flight_details['Destination'] = source.get('destination')
                        raw_date = source.get('date')
                        if raw_date:
                            formatted_date = datetime.strptime(raw_date, "%d%m%Y").strftime("%Y-%m-%d")
                            flight_details['Date'] = formatted_date

                flight_data.append(flight_details)
    return flight_data


def convert_json(d):
    with open('jk.json','w') as file:
        json.dump(d,file,indent=4)


load_file = load_json(base_path)
p = extract_json_data(load_file)
convert_json(p)

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="actowiz",
    database="Extract_Json_Databse"
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Flight_Information (
    Date VARCHAR(50),
    Flight_Id VARCHAR(100),
    AirLine_Name VARCHAR(50),
    AirLine_ID VARCHAR(100),
    Source VARCHAR(50),
    Destination VARCHAR(50),
    DepartureTime VARCHAR(100),
    ArrivalTime VARCHAR(100),
    Stops INT,
    Price INT(10),
    Meal BOOLEAN,
    FareType VARCHAR(100),
    Class VARCHAR(100),
    Baggage_Limit VARCHAR(50),
    Hand_Baggage VARCHAR(50),
    Refund VARCHAR(20) Not Null
)
""")
insert_query = """
INSERT INTO Flight_Information (
    Date,
    Flight_Id,
    AirLine_Name,
    AirLine_ID,
    Source,
    Destination,
    DepartureTime,
    ArrivalTime,
    Stops,
    Price,
    Meal,
    FareType,
    Class,
    Baggage_Limit,
    Hand_Baggage,
    Refund
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

for row in p:
    values = (
        row.get('Date'),
        row.get('Flight_Id'),
        row.get('AirLine_Name'),
        row.get('AirLine_ID'),
        row.get('Source'),
        row.get('Destination'),
        row.get('DepartureTime'),
        row.get('ArrivalTime'),
        row.get('Stops'),
        row.get('Price'),
        row.get('Meal'),
        row.get('FareType'),
        row.get('Class'),
        row.get('Baggage_Limit'),
        row.get('Hand_Baggage'),
        row.get('Refund')
    )

    cursor.execute(insert_query, values)

conn.commit()
print("Data Inserted Successfully")



    