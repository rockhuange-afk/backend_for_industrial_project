import json
import csv
import uuid
import random
from datetime import datetime, timedelta, timezone

# Configuration
START_TIME = datetime(2026, 3, 5, 8, 0, 0, tzinfo=timezone.utc)
END_TIME = START_TIME + timedelta(hours=3) # Generating 3 hours for testing
ATMS = ["ATM-GB-0001", "ATM-GB-0002", "ATM-GB-0003", "ATM-GB-0004"]

# Output lists
atm_app_logs = []
kafka_metrics = []
windows_os_metrics = []
terminal_handler_logs = []

# Helper Functions
def generate_timestamp(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

def create_correlation_id():
    return str(uuid.uuid4())

def create_transaction_id():
    return f"txn-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"

# Schema Templates
def get_base_atm_app_log(timestamp, atm_id):
    return {
        "timestamp": generate_timestamp(timestamp),
        "log_level": "INFO",
        "atm_id": atm_id,
        "location_code": "LOC-0101",
        "session_id": None,
        "correlation_id": None,
        "transaction_id": None,
        "event_type": "SYSTEM_PING",
        "message": "Routine system check.",
        "component": "SystemMonitor",
        "thread_id": 1,
        "response_time_ms": None,
        "error_code": None,
        "error_detail": None,
        "atm_status": "Online",
        "os_version": "Windows 10 LTSB 2016",
        "app_version": "3.4.1-build.209"
    }

def get_base_terminal_handler_log(timestamp, atm_id=None, correlation_id=None):
    return {
        "timestamp": generate_timestamp(timestamp),
        "log_level": "INFO",
        "service_name": "terminal-handler",
        "service_version": "2.7.0-SNAPSHOT",
        "container_id": "a3f2b19c04d1",
        "pod_name": "terminal-handler-pod-7d9f-xk2lp",
        "correlation_id": correlation_id,
        "transaction_id": None,
        "atm_id": atm_id,
        "event_type": "HEARTBEAT",
        "message": "Service heartbeat.",
        "logger_name": "com.synthbank.terminalhandler.Application",
        "thread_name": "main",
        "response_time_ms": None,
        "http_status_code": 200,
        "exception_class": None,
        "exception_message": None,
        "db_query_time_ms": None,
        "environment": "prod-sim"
    }

# Normal State Generators
def generate_normal_traffic(current_time):
    for atm in ATMS:
        # 1. Windows OS Metrics
        windows_os_metrics.append({
            "timestamp": generate_timestamp(current_time),
            "atm_id": atm,
            "hostname": f"{atm}-HOST",
            "os_version": "Windows 10 LTSB 2016 Build 14393",
            "cpu_usage_percent": round(random.uniform(10.0, 40.0), 2),
            "memory_used_mb": 1800.0 + random.uniform(-100, 100),
            "memory_total_mb": 4096.0,
            "memory_usage_percent": round((1800 / 4096) * 100, 2),
            "disk_read_bytes_per_sec": random.randint(1000, 5000),
            "disk_write_bytes_per_sec": random.randint(1000, 5000),
            "disk_free_gb": 18.4,
            "network_bytes_sent_per_sec": random.randint(5000, 15000),
            "network_bytes_recv_per_sec": random.randint(5000, 15000),
            "network_errors": 0,
            "process_count": 72,
            "system_uptime_seconds": 86400,
            "event_log_errors_last_min": 0
        })

        # 2. Kafka Metrics
        kafka_metrics.append({
            "timestamp": generate_timestamp(current_time),
            "event_id": str(uuid.uuid4()),
            "correlation_id": None,
            "atm_id": atm,
            "atm_status": "Online",
            "transaction_rate_tps": round(random.uniform(0.5, 2.0), 2),
            "response_time_ms": random.randint(250, 350),
            "transaction_volume": random.randint(1, 5),
            "transaction_success_rate": 100.0,
            "transaction_failure_reason": "NONE",
            "failure_count": 0,
            "window_duration_seconds": 60,
            "kafka_partition": 0,
            "kafka_offset": random.randint(1000, 9000)
        })

# Anomaly Injectors

def inject_a1_network_timeout(current_time):
    """A1: Network Timeout Cascade (ATM-GB-0003 at 10:00)"""
    atm = "ATM-GB-0003"
    corr_id = "corr-0030-nnet-disc-0001"
    
    # ATM App Log 1: Disconnect
    app_log_1 = get_base_atm_app_log(current_time, atm)
    app_log_1.update({
        "correlation_id": corr_id,
        "event_type": "NETWORK_DISCONNECT",
        "error_code": "ERR-0040",
        "log_level": "ERROR",
        "message": "Connection to Terminal Handler lost."
    })
    atm_app_logs.append(app_log_1)

    # ATM App Log 2: Timeout
    app_log_2 = get_base_atm_app_log(current_time + timedelta(seconds=30), atm)
    app_log_2.update({
        "correlation_id": corr_id,
        "event_type": "TIMEOUT",
        "error_code": "ERR-0040",
        "log_level": "ERROR",
        "message": "Transaction timed out waiting for host.",
        "response_time_ms": 30000
    })
    atm_app_logs.append(app_log_2)

    # Kafka: Offline Status
    kafka_metrics.append({
        "timestamp": generate_timestamp(current_time),
        "event_id": str(uuid.uuid4()),
        "correlation_id": corr_id,
        "atm_id": atm,
        "atm_status": "Offline",
        "transaction_rate_tps": 0.0,
        "response_time_ms": 30000,
        "transaction_volume": 0,
        "transaction_success_rate": 0.0,
        "transaction_failure_reason": "HOST_UNAVAILABLE",
        "failure_count": 1,
        "window_duration_seconds": 60,
        "kafka_partition": 0,
        "kafka_offset": 9001
    })

    # Terminal Handler Log
    th_log = get_base_terminal_handler_log(current_time + timedelta(seconds=5), atm, corr_id)
    th_log.update({
        "event_type": "NETWORK_TIMEOUT",
        "log_level": "ERROR",
        "message": f"Connection lost to {atm} during transaction.",
        "exception_class": "java.net.SocketTimeoutException"
    })
    terminal_handler_logs.append(th_log)

def inject_a6_os_memory_pressure(current_time, memory_escalation_step):
    #A6: OS Memory Pressure -> Timeout
    atm = "ATM-GB-0002"
    base_mem = 1884
    escalating_mem = base_mem + (memory_escalation_step * 50) 
    mem_percent = round((escalating_mem / 4096.0) * 100, 2)
    
    if mem_percent > 98.75:
        mem_percent = 98.75
        escalating_mem = 4044

    windows_os_metrics.append({
        "timestamp": generate_timestamp(current_time),
        "atm_id": atm,
        "hostname": f"{atm}-HOST",
        "os_version": "Windows 10 LTSB 2016 Build 14393",
        "cpu_usage_percent": 91.5 if mem_percent > 90 else round(random.uniform(30, 60), 2),
        "memory_used_mb": escalating_mem,
        "memory_total_mb": 4096.0,
        "memory_usage_percent": mem_percent,
        "disk_read_bytes_per_sec": 2048,
        "disk_write_bytes_per_sec": 1024,
        "disk_free_gb": 18.4,
        "network_bytes_sent_per_sec": 1024,
        "network_bytes_recv_per_sec": 1024,
        "network_errors": 22 if mem_percent > 95 else 0,
        "process_count": 85 if mem_percent > 90 else 72,
        "system_uptime_seconds": 86400,
        "event_log_errors_last_min": 5 if mem_percent > 95 else 0
    })

    if mem_percent >= 98.75:
        app_log = get_base_atm_app_log(current_time, atm)
        app_log.update({
            "correlation_id": create_correlation_id(),
            "event_type": "TIMEOUT",
            "log_level": "FATAL",
            "error_detail": "ThreadAbortException: System out of memory. Process terminating.",
            "response_time_ms": 15000
        })
        atm_app_logs.append(app_log)

# Main Data Generation Engine
def main():
    print("Initializing Data Generation Engine...")
    current_time = START_TIME
    a6_step_counter = 0

    while current_time < END_TIME:
        generate_normal_traffic(current_time)

        if current_time >= datetime(2026, 3, 5, 8, 30, 0, tzinfo=timezone.utc) and current_time < datetime(2026, 3, 5, 10, 30, 0, tzinfo=timezone.utc):
            inject_a6_os_memory_pressure(current_time, a6_step_counter)
            a6_step_counter += 1

        if current_time == datetime(2026, 3, 5, 10, 0, 0, tzinfo=timezone.utc):
            inject_a1_network_timeout(current_time)

        current_time += timedelta(minutes=1)

    print("Writing JSON outputs...")
    with open("atm_application_log.json", "w") as f:
        json.dump(atm_app_logs, f, indent=2)
    with open("kafka_atm_metrics_stream.json", "w") as f:
        json.dump(kafka_metrics, f, indent=2)
    with open("terminal_handler_app_log.json", "w") as f:
        json.dump(terminal_handler_logs, f, indent=2)

    print("Writing CSV outputs...")
    if windows_os_metrics:
        with open("windows_os_metrics.csv", "w", newline='') as f:
            writer = csv.DictWriter(f, fieldnames=windows_os_metrics[0].keys())
            writer.writeheader()
            writer.writerows(windows_os_metrics)

    print("Generation Complete. Datasets ready for the Backend team.")

if __name__ == "__main__":
    main()