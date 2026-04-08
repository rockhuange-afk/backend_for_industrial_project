from typing import TypedDict, List
"""
IntegratedData
    ├── atm_id: str
    ├── timestamp: str
    ├── atm_application_log List
    │   └── ...
    ├── terminal_handler_log List
    │   └── ...
    ├── windows_os_metrics List
    │   └── ...
    └── kafka_atm_metrics_stream List
        └── ...
"""

class ATMApplicationLog(TypedDict, total=False):
    log_level: str
    location_code: str
    session_id: str
    correlation_id: str
    transaction_id: str
    event_type: str
    message: str
    component: str
    thread_id: str
    response_time_ms: str
    error_code: str
    error_detail: str
    atm_status: str
    os_version: str
    app_version: str

class TerminalHandlerLog(TypedDict, total=False):
    log_level: str
    service_name: str
    service_version: str
    container_id: str
    pod_name: str
    correlation_id: str
    transaction_id: str
    event_type: str
    message: str
    logger_name: str
    thread_name: str
    response_time_ms: str
    http_status_code: str
    exception_class: str
    exception_message: str
    db_query_time_ms: str
    environment: str

class WindowsOSMetrics(TypedDict, total=False):
    hostname: str
    os_version: str
    cpu_usage_percent: str
    memory_used_mb: str
    memory_total_mb: str
    memory_usage_percent: str
    disk_read_bytes_per_sec: str
    disk_write_bytes_per_sec: str
    disk_free_gb: str
    network_bytes_sent_per_sec: str
    network_bytes_recv_per_sec: str
    network_errors: str
    process_count: str
    system_uptime_seconds: str
    event_log_errors_last_min: str

class KafkaATMMetricsStream(TypedDict, total=False):
    event_id: str
    correlation_id: str
    atm_status: str
    transaction_rate_tps: str
    response_time_ms: str
    transaction_volume: str
    transaction_success_rate: str
    transaction_failure_reason: str
    failure_count: str
    window_duration_seconds: str
    kafka_partition: str
    kafka_offset: str

class IntegratedData(TypedDict, total=False):
    atm_id: str
    timestamp: str
    atm_application_log: List[ATMApplicationLog]
    terminal_handler_log: List[TerminalHandlerLog]
    windows_os_metrics: List[WindowsOSMetrics]
    kafka_atm_metrics_stream: List[KafkaATMMetricsStream]