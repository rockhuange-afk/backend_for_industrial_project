import json
import csv
from typing import List, Tuple, Dict
from data_format import IntegratedData, ATMApplicationLog, TerminalHandlerLog, WindowsOSMetrics, KafkaATMMetricsStream


def init_integrated_data(atm_id: str, timestamp: str) -> IntegratedData:
    return {
        "atm_id": atm_id,
        "timestamp": timestamp,
        "atm_application_log": [],
        "terminal_handler_log": [],
        "windows_os_metrics": [],
        "kafka_atm_metrics_stream": [],
    }

def integrate_data(json_files: list, csv_files: list) -> List[IntegratedData]:
    lib: Dict[ Tuple[str, str], IntegratedData ] = {}

    # if there is no key[atm_id, timestamp], create one
    def check_key(data: dict) -> IntegratedData:
        atm_id = data.get("atm_id", "UNKNOWN_ATM_ID")
        timestamp = data.get("timestamp", "UNKNOWN_TIMESTAMP")
        key = (atm_id, timestamp)
        if key not in lib:
            lib[key] = init_integrated_data(atm_id, timestamp)
        return lib[key]

    def json_processor(file_name: str) -> None:
        format_map = {
            "atm_application_log": ATMApplicationLog,
            "terminal_handler_log": TerminalHandlerLog,
            "kafka_atm_metrics_stream": KafkaATMMetricsStream,
        }
        data_format = format_map.get(file_name)
        if not data_format:
            print(f"Error: No such data_format for {f'{file_name}.json'}, please check data_format.py")
            return
        try:
            with open(f"{file_name}.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                # get all valid keys for this data format
                valid_keys = data_format.__annotations__.keys()
                for d in data:
                    integrated_data = check_key(d)
                    record = {k: v for k, v in d.items() if k in valid_keys}
                    integrated_data[file_name].append(record)
        except Exception as e:
            print(f"Error: {e} while reading {f'{file_name}.json'}")

    def csv_processor(file_name: str) -> None:
        format_map = {
            "windows_os_metrics": WindowsOSMetrics,
        }
        data_format = format_map.get(file_name)
        if not data_format:
            print(f"Error: No such data_format for {f'{file_name}.csv'}, please check data_format.py")
            return
        try:
            with open(f"{file_name}.csv", "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                # get all valid keys for this data format
                valid_keys = data_format.__annotations__.keys()
                for r in reader:
                    integrated_data = check_key(r)
                    record = {k: v for k, v in r.items() if k in valid_keys}
                    integrated_data[file_name].append(record)
        except Exception as e:
            print(f"Error: {e} while reading {f'{file_name}.csv'}")

    for file in json_files:
        json_processor(file)
    for file in csv_files:
        csv_processor(file)

    return list(lib.values())

list1 = integrate_data(["atm_application_log"], [])
print(list1)
