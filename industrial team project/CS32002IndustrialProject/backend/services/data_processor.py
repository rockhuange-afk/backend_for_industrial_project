import json
import csv
from datetime import datetime
from typing import List, Tuple, Dict
from sqlalchemy.orm import joinedload
from models import (
    db, IntegratedData, ATMApplicationLog,
    TerminalHandlerAppLog, WindowsOSMetrics, KafkaATMMetricsStream
)
from config import Config


class DataProcessor:
    MODEL_MAP = {
        "atm_application_log": ATMApplicationLog,
        "terminal_handler_app_log": TerminalHandlerAppLog,
        "windows_os_metrics": WindowsOSMetrics,
        "kafka_atm_metrics_stream": KafkaATMMetricsStream,
    }

    @staticmethod
    def _parse_timestamp(ts_str: str) -> datetime:
        return datetime.fromisoformat(ts_str.replace('Z', '+00:00'))

    @classmethod
    def init_integrated_data(cls, atm_id: str, timestamp: str) -> IntegratedData:
        return IntegratedData(
            atm_id=atm_id,
            timestamp=cls._parse_timestamp(timestamp)
        )

    @classmethod
    def run_integration(cls, json_files: list, csv_files: list) -> List[IntegratedData]:
        lib: Dict[ Tuple[str, str], IntegratedData ] = {}

        # if there is no key[atm_id, timestamp], create one
        def check_key(data: dict) -> IntegratedData:
            atm_id = data.get("atm_id", "UNKNOWN_ATM_ID")
            timestamp = data.get("timestamp", "UNKNOWN_TIMESTAMP")
            key = (atm_id, timestamp)
            if key not in lib:
                lib[key] = cls.init_integrated_data(atm_id, timestamp)
            return lib[key]

        def process_log(file_name: str, row_data: dict) -> None:
            model_info = cls.MODEL_MAP.get(file_name)
            if not model_info:
                print(f"Error: No such model_info for {file_name}")
                return

            model_class, relation_attr = model_info
            parent_instance = check_key(row_data)

            valid_keys = [c.key for c in model_class.__table__.columns if c.key not in ['id', 'parent_id']]

            record_data = {k: str(v) for k, v in row_data.items() if k in valid_keys}
            child_instance = model_class(**record_data)

            getattr(parent_instance, relation_attr).append(child_instance)

        for file_name in json_files:
            file_path = Config.INPUT_DIR / f"{file_name}.json"
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for d in data:
                        process_log(file_name, d)
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        for file_name in csv_files:
            file_path = Config.INPUT_DIR / f"{file_name}.csv"
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for r in reader:
                        process_log(file_name, r)
            except Exception as e:
                print(f"Error reading {file_path}: {e}")

        return list(lib.values())

    @staticmethod
    def save_integrated_data(data: List[IntegratedData]) -> None:
        try:
            db.session.add_all(data)
            db.session.commit()
            print(f"Successfully saved {len(data)} integrated records to database.")
        except Exception as e:
            db.session.rollback()
            print(f"Database Error: {e}")

    @classmethod
    def get_raw_integrated_data(cls, atm_id: str, start_timestamp: str, end_timestamp: str) -> List[IntegratedData]:
        start_time = cls._parse_timestamp(start_timestamp)
        end_time = cls._parse_timestamp(end_timestamp)

        return IntegratedData.query.options(
            joinedload(IntegratedData.app_logs),
            joinedload(IntegratedData.terminal_logs),
            joinedload(IntegratedData.os_metrics),
            joinedload(IntegratedData.kafka_streams)
        ).filter(
            IntegratedData.atm_id == atm_id,
            IntegratedData.timestamp.between(start_time, end_time)
        ).all()

    @staticmethod
    def to_full_dict(record):
        def get_integrated_data(model_instance):
            if not model_instance:
                return {}
            return {c.name: getattr(model_instance, c.name)
                    for c in model_instance.__table__.columns
                    if c.name not in ['id', 'parent_id']}

        return {
            "atm_id": record.atm_id,
            "timestamp": record.timestamp.isoformat(),
            "app_logs": [model_to_dict(log) for log in record.app_logs],
            "terminal_logs": [model_to_dict(log) for log in record.terminal_logs],
            "os_metrics": [model_to_dict(metric) for metric in record.os_metrics],
            "kafka_streams": [model_to_dict(stream) for stream in record.kafka_streams]
        }