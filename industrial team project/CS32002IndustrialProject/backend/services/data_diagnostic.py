from typing import Dict, List
from services.data_processor import DataProcessor
from services.ai_diagnostic import AIDiagnosticService

class DataDiagnostic:

    @staticmethod
    def _model_to_dict(model_instance) -> dict:
        if not model_instance:
            return {}
        return {
            c.name: getattr(model_instance, c.name)
            for c in model_instance.__table__.columns
            if c.name not in ['id', 'parent_id'] and getattr(model_instance, c.name) is not None
        }

    @classmethod
    def diagnose_data(cls, atm_id: str, start: str, end: str) -> dict:
        records = DataProcessor.get_integrated_data(atm_id, start, end)
        if not records:
            return None

        aggregated_telemetry = {
            "atm_id": atm_id,
            "time_range": {"start": start, "end": end},
            "metrics_history": []
        }

        for r in records:
            snapshot = {
                "ts": r.timestamp.isoformat(),
                "logs": [cls._model_to_dict(l) for l in r.app_logs],
                "os": [cls._model_to_dict(o) for o in r.os_metrics],
                "kafka": [cls._model_to_dict(k) for k in r.kafka_streams]
            }
            aggregated_telemetry["metrics_history"].append(snapshot)

        ai_report = AIDiagnosticService.generate_report(aggregated_telemetry)

        result = {
            "summary": f"Diagnostic for {atm_id} from {start} to {end}",
            "data_points_analyzed": len(records),
            "report": ai_report
        }

        return result