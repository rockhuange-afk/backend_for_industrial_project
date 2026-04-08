from flask import Flask, jsonify, request
from flask_cors import CORS
from services.data_processor import DataProcessor
from services.data_diagnostic import DataDiagnostic
from services.ai_diagnostic import AIDiagnosticService
from config import Config
from models import db

def initialize_system(app):
    with app.app_context():
        db.create_all()
        print("[Init] Database tables verified/created.")
        """
        json_files = ["atm_application_log", "terminal_handler_app_log", "kafka_atm_metrics_stream"]
        csv_files = ["windows_os_metrics"]
        integrated_records = DataProcessor.run_integration(json_files, csv_files)
        if integrated_records:
            DataProcessor.save_integrated_data(integrated_records)
            print(f"[Init] Integrated {len(integrated_records)} records into the database.")
        else:
            print("[Init] No new data found or integration skipped.")
        """

        print("[Init] Pre-loading AI Diagnostic Model (Qwen/Qwen3.5-0.8B)...")
        AIDiagnosticService.initialize()
        print("[Init] AI Model loaded successfully.")

app = Flask(__name__)
app.config.from_object(Config)
app.config['SQLALCHEMY_DATABASE_URI'] = Config.DATABASE_URI
db.init_app(app)
CORS(app)

@app.route('/api/data', methods=['GET'])
def get_data():
    atm_id = request.args.get('atm_id')
    start_time = request.args.get('start_time')
    end_time = request.args.get('end_time')
    if not all([atm_id, start_time, end_time]):
        return jsonify({"error": "Missing required parameters: atm_id, start_time, end_time"}), 400

    try:
        records = DataProcessor.get_integrated_data(atm_id, start_time, end_time)
        results = [DataProcessor.to_full_dict(r) for r in records]
        return jsonify(results), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/diagnostic/range', methods=['GET'])
def get_ai_diagnostic_range():
    atm_id = request.args.get('atm_id')
    start_time = request.args.get('start_time')
    end_time = request.args.get('end_time')

    if not all([atm_id, start_time, end_time]):
        return jsonify({"error": "Missing atm_id, start_time, or end_time"}), 400

    try:
        report = DataDiagnostic.diagnose_data(atm_id, start_time, end_time)

        if not report:
            return jsonify({"error": "No telemetry data found for this period"}), 404

        return jsonify(report), 200
    except Exception as e:
        return jsonify({"error": "Diagnostic engine error", "details": str(e)}), 500

if __name__ == "__main__":
    initialize_system(app)
    app.run(host='127.0.0.1', port=8765, debug=False)