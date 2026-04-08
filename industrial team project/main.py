from transformers import AutoProcessor, AutoModelForImageTextToText
import torch


processor = AutoProcessor.from_pretrained("Qwen/Qwen3.5-0.8B")

model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3.5-0.8B",
    dtype=torch.float32,
    device_map="auto"
)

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
    #Few-shot example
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
    #actual task
    {
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": (
                    "{\"timestamp\": \"2026-06-12T14:35:00.000Z\", \"atm_id\": \"ATM-JP-0844\", \"atm_application_log\": {\"event_type\": \"EXCEPTION\", \"log_level\": \"FATAL\", \"error_detail\": \"System.OutOfMemoryException: Exception of type 'System.OutOfMemoryException' was thrown.\", \"message\": \"Client application memory exhausted\"}, \"atm_hardware_sensor_log\": {\"component\": \"SCREEN\", \"event_type\": \"STATUS_OK\", \"severity\": \"INFO\"}, \"gcp_cloud_metrics\": {\"resource_type\": \"gke_container\", \"metric_name\": \"container/cpu/usage_time\", \"metric_value\": 0.12}, \"kafka_atm_metrics\": {\"atm_status\": \"Offline\", \"transaction_failure_reason\": \"UNKNOWN_ERROR\", \"failure_count\": 1}, \"prometheus_metrics\": {\"metric_name\": \"terminal_handler_atm_connected_total\", \"metric_value\": 499}, \"terminal_handler_app_log\": {\"event_type\": \"NETWORK_DISCONNECT\", \"log_level\": \"WARN\", \"message\": \"Endpoint TCP socket terminated unexpectedly\"}, \"windows_os_metrics_log\": {\"cpu_usage_percent\": 15.0, \"memory_usage_percent\": 99.5, \"process_count\": 80, \"event_log_errors_last_min\": 10}}"
                )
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

print(processor.decode(outputs[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True))