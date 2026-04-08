from flask import Flask, request, jsonify, render_template_string
from transformers import AutoProcessor, AutoModelForImageTextToText
import torch

app = Flask(__name__)

processor = AutoProcessor.from_pretrained("Qwen/Qwen3.5-0.8B")

model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3.5-0.8B",
    dtype=torch.float32,
    device_map="auto"
)

def generate_diagnostic_report(log_data_str):
    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "You are an Intelligent Diagnostic Recommendation Engine for ATMs."
                        "Your task is to analyze data and provide structured technical reports."
                        "Strictly follow the format: \n"
                        "### 1. Probable Root Cause\n"
                        "- [Technical Reason]\n"
                        "### 2. Recommended Next Actions\n"
                        "1. [Action Step]"
                    )
                }
            ]
        },
        # Few-shot example
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        '"source": "ATM Application Log",'
                        '"timestamp": "2026-03-05T10:00:00.000Z",'
                        '"log_level": "ERROR",'
                        '"atm_id": "ATM-GB-0003",'
                        '"location_code": "LOC-0303",'
                        '"session_id": null,'
                        '"correlation_id": "corr-0030-nnet-disc-0001",'
                        '"transaction_id": null,'
                        '"event_type": "NETWORK_DISCONNECT",'
                        '"message": "Network connection to Terminal Handler lost. Attempting reconnection.",'
                        '"component": "NetworkClient",'
                        '"thread_id": 2,'
                        '"response_time_ms": null,'
                        '"error_code": "ERR-0040",'
                        '"error_detail": "IOException: Connection reset by peer. Remote endpoint: 10.0.0.50:8443",'
                        '"atm_status": "Offline",'
                        '"os_version": "Windows 10 LTSB 2016 Build 14393",'
                        '"app_version": "3.4.1-build.209",'
                    )
                }
            ]
        },
        {
            "role": "assistant",
            "content": [
                {
                    "type": "text",
                    "text": '### 1. Probable Root Cause\n- Remote Host TCP Reset: The "Connection reset by peer" (ERR-0040) indicates the Terminal Handler (10.0.0.50) or an intermediate firewall forcibly closed the TCP session during the TLS handshake or active communication.\n### 2. Recommended Next Actions\n1. Verify Connectivity: Perform a telnet or Test-NetConnection to 10.0.0.50 on port 8443 from the ATM to confirm port availability.\n2. Check Server Logs: Review the Terminal Handler logs to identify why the remote end terminated the session.'
                }
            ]
        },
        # actual task
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": log_data_str
                }
            ]
        }
    ]

    inputs = processor.apply_chat_template(
        messages,
        add_generation_prompt=True,
        tokenize=True,
        return_dict=True,
        return_tensors="pt",
    ).to(model.device)

    outputs = model.generate(
        **inputs,
        max_new_tokens=2048,
        temperature=0.2,
        do_sample=True,
        top_p=0.95,
    )

    return processor.decode(outputs[0][inputs["input_ids"].shape[-1]:])


HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>ATM Diagnostic Engine</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background-color: #f4f4f9; }
        .container { display: flex; gap: 20px; }
        .box { flex: 1; display: flex; flex-direction: column; }
        textarea { height: 300px; padding: 10px; font-family: monospace; resize: vertical; }
        button { padding: 10px; margin-top: 10px; background-color: #007bff; color: white; border: none; cursor: pointer; }
        button:hover { background-color: #0056b3; }
        #report { background-color: #fff; padding: 10px; border: 1px solid #ccc; white-space: pre-wrap; height: 300px; overflow-y: auto; }
    </style>
</head>
<body>
    <h2>ATM Intelligent Diagnostic Recommendation Engine</h2>
    <div class="container">
        <div class="box">
            <label>Input ATM JSON Log:</label>
            <textarea id="logInput" placeholder='{"source": "ATM Application Log"...}'></textarea>
            <button onclick="analyzeLog()">Analyze</button>
        </div>
        <div class="box">
            <label>Diagnostic Report:</label>
            <div id="report">Waiting for input...</div>
        </div>
    </div>

    <script>
        async function analyzeLog() {
            const logData = document.getElementById('logInput').value;
            const reportDiv = document.getElementById('report');
            reportDiv.innerText = "Analyzing...";

            try {
                const response = await fetch('/api/diagnose', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ log: logData })
                });
                const result = await response.json();
                if(response.ok) {
                    reportDiv.innerText = result.report;
                } else {
                    reportDiv.innerText = "Error: " + result.error;
                }
            } catch (error) {
                reportDiv.innerText = "Network Error: " + error;
            }
        }
    </script>
</body>
</html>
"""

# Web UI 路由
@app.route('/', methods=['GET'])
def index():
    return render_template_string(HTML_PAGE)


@app.route('/api/diagnose', methods=['POST'])
def api_diagnose():
    try:
        data = request.get_json()
        if not data or 'log' not in data:
            return jsonify({"error": "Missing 'log' in JSON payload (缺少日志数据)"}), 400

        log_content = data['log']
        report = generate_diagnostic_report(str(log_content))

        return jsonify({"status": "success", "report": report}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host='127.0.0.1', port=8765, debug=False)