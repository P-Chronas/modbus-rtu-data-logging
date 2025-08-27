'''
Code to read wind speed and direction from a Modbus sensor via serial connection (RS-485). Tested with a WS200-UMB sensor configured to Modbus RTU protocol.
Results are saved to an .xlsx file, with new runs appending to the existing data.

Author: Peter Chronas
Date: August 2025
'''

from pymodbus.client import ModbusSerialClient
import pandas as pd
import time

client = ModbusSerialClient(
    port='COM7',
    baudrate=19200,
    bytesize=8,
    parity='N',
    stopbits=1,
    timeout=2
)

if not client.connect():
    raise RuntimeError("Failed to connect to the Modbus server. Ensure COM port is not taken by another process/application. Ensure settings match those of the sensor.")
else:
    print("Connected to the Modbus server successfully.")

# setup register addresses and parameters
reg_address_wind_dir = 22
reg_address_wind_speed = 47
reg_address_data_quality = 26
slave_id = 1
factor = 10

# excel file path
file = r"C:\Users\peter.chronas\OneDrive - LSA\Desktop\Work\R&D\Wind Tunnel\code\output.xlsx"

# load existing .xlsx data to allow appending new data
try:
    existing = pd.read_excel(file)
except FileNotFoundError:
    existing = pd.DataFrame()

# parameters for loop
duration = 5 # seconds
count = 0
# user_in = input("Type speed or direction that this test corresponds to: ")

ws_list = []
wd_list = []
dq_list = []

for i in range(duration):

    count += 1
    print(f"\nReading {count}/{duration}:")
    time.sleep(1) # wait for 1 second between reads

    # read input registers (0x004)
    resp_dir = client.read_input_registers(address = reg_address_wind_dir, count = 2, device_id= slave_id) 
    resp_speed = client.read_input_registers(address = reg_address_wind_speed, count = 2, device_id= slave_id)
    resp_quality = client.read_input_registers(address = reg_address_data_quality, count = 2, device_id= slave_id)

    wd_deg  = resp_dir.registers[0] / 10.0     # degrees
    ws_ms   = resp_speed.registers[0] / 10.0     # m/s
    data_quality = resp_quality.registers[0]    # quality indicator

    ws_list.append(ws_ms)
    wd_list.append(wd_deg)
    dq_list.append(data_quality)

    if resp_dir.isError() or resp_speed.isError():
        raise RuntimeError("Failed to read registers. Check the connection and register addresses.")

    print(f"Wind Direction: {wd_deg} degrees")
    print(f"Wind Speed: {ws_ms} m/s")
    print(f"Data Quality: {data_quality}%")

print("Finished reading data.")

data = {
    'Wind Speed (m/s)': ws_list,
    'Wind Direction (degrees)': wd_list,
    'Data Quality (%)': dq_list
}

df = pd.DataFrame(data, columns=['Wind Speed (m/s)', 'Wind Direction (degrees)', 'Data Quality (%)'])
print(df)

# concatenate old + new
combined = pd.concat([existing, df], ignore_index=True)
# save back
combined.to_excel(file, sheet_name="results", index=False)