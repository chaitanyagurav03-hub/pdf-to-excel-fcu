import pdfplumber
import pandas as pd
import re

def extract(pattern, text):
    match = re.search(pattern, text, re.S)
    return match.group(1).strip() if match else ""

def extract_fcu_data(pdf_path):
    records = []

    with pdfplumber.open(pdf_path) as pdf:
        text = "
".join(page.extract_text() or "" for page in pdf.pages)

    units = re.split(r"FCU-TYP\d+", text)
    unit_numbers = re.findall(r"FCU-TYP\d+", text)

    for i, unit in enumerate(units[1:]):
        try:
            unit_name = unit_numbers[i]

            record = {
                "Unit Name": unit_name,
                "Model": extract(r"Unit model\s+([A-Z0-9\-]+)", unit),
                "Type": "Cassette",
                "Eurovent Certification": "Eurovent",
                "Motor Type": "DC",
                "No's of Rows": extract(r"Rows\s+(\d+)", unit),
                "Fan Speed": extract(r"Fan speed\s+([A-Z])", unit),
                "Tube Diamm": extract(r"Tube diameter\s+mm\s+(\d+)", unit),
                "External Static Pressure": "",
                "Air Volume": extract(r"Air flow\s+m\^3/h\s+(\d+)", unit),
                "Total Capacity": extract(r"Total capacity\s+kW\s+([\d\.]+)", unit),
                "Sensible Capacity": extract(r"Sensible capacity\s+kW\s+([\d\.]+)", unit),
                "Water Flow": extract(r"Water flow\s+m\^3/h\s+([\d\.]+)", unit),
                "Water Pressure Drop": extract(r"Water pressure drop\s+kPa\s+([\d\.]+)", unit),
                "Indoor Air Temp (DB/WB)": extract(r"Inlet air temp.*?(\d+\.\d+/\d+\.\d+)", unit),
                "Leaving Air Temp (DB/WB)": extract(r"Outlet air temp.*?(\d+\.\d+/\d+\.\d+)", unit),
                "Chilled Water Temp (ENT/LEV)": (
                    extract(r"Inlet water temp.*?(\d+\.\d+)", unit) + "/" +
                    extract(r"Outlet water temp.*?(\d+\.\d+)", unit)
                ),
                "Sound Pressure Level": extract(r"Sound Pressure Level Data.*?(\d+\.\d+)", unit),
                "Power Input": extract(r"Power input\(Cooling\)\s+W\s+(\d+)", unit),
                "Net Weight": extract(r"Net weight\s+kg\s+([\d\.]+)", unit),
                "Net Dimensions (W/H/D)": extract(r"Dimension \(W\*H\*D\)\s+mm\s+([\d\*]+)", unit),
                "Power Supply": extract(r"Power supply\s+([0-9\-/\(\)]+)", unit)
            }

            records.append(record)

        except:
            continue

    df = pd.DataFrame(records)

    columns = [
        "Unit Name", "Model", "Type", "Eurovent Certification",
        "Motor Type", "No's of Rows", "Fan Speed", "Tube Diamm",
        "External Static Pressure", "Air Volume", "Total Capacity",
        "Sensible Capacity", "Water Flow", "Water Pressure Drop",
        "Indoor Air Temp (DB/WB)", "Leaving Air Temp (DB/WB)",
        "Chilled Water Temp (ENT/LEV)", "Sound Pressure Level",
        "Power Input", "Net Weight", "Net Dimensions (W/H/D)",
        "Power Supply"
    ]

    return df[columns]
