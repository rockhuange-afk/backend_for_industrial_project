from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Index

db = SQLAlchemy()

class IntegratedData(db.Model):
    __tablename__ = 'integrated_data'
    __table_args__ = (
        Index('idx_atm_id_timestamp', 'atm_id', 'timestamp'),
    )

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    atm_id = db.Column(db.String(64))
    timestamp = db.Column(db.DateTime(3))

    atm_application_log = db.relationship('ATMApplicationLog', backref='parent', cascade="all, delete-orphan")
    terminal_handler_app_log = db.relationship('TerminalHandlerAppLog', backref='parent', cascade="all, delete-orphan")
    windows_os_metrics = db.relationship('WindowsOSMetrics', backref='parent', cascade="all, delete-orphan")
    kafka_atm_metrics_stream = db.relationship('KafkaATMMetricsStream', backref='parent', cascade="all, delete-orphan")

class ATMApplicationLog(db.Model):
    __tablename__ = 'atm_application_log'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    parent_id = db.Column(db.BigInteger, db.ForeignKey('integrated_data.id'), nullable=False, index=True)

    log_level = db.Column(db.String(64))
    location_code = db.Column(db.String(64))
    session_id = db.Column(db.String(64))
    correlation_id = db.Column(db.String(64))
    transaction_id = db.Column(db.String(64))
    event_type = db.Column(db.String(64))
    message = db.Column(db.String(256))
    component = db.Column(db.String(64))
    thread_id = db.Column(db.String(64))
    response_time_ms = db.Column(db.String(64))
    error_code = db.Column(db.String(64))
    error_detail = db.Column(db.String(256))
    atm_status = db.Column(db.String(64))
    os_version = db.Column(db.String(64))
    app_version = db.Column(db.String(64))

class TerminalHandlerAppLog(db.Model):
    __tablename__ = 'terminal_handler_app_log'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    parent_id = db.Column(db.BigInteger, db.ForeignKey('integrated_data.id'), nullable=False, index=True)

    log_level = db.Column(db.String(64))
    service_name = db.Column(db.String(64))
    service_version = db.Column(db.String(64))
    container_id = db.Column(db.String(64))
    pod_name = db.Column(db.String(64))
    correlation_id = db.Column(db.String(64))
    transaction_id = db.Column(db.String(64))
    event_type = db.Column(db.String(64))
    message = db.Column(db.String(256))
    logger_name = db.Column(db.String(64))
    thread_name = db.Column(db.String(64))
    response_time_ms = db.Column(db.String(64))
    http_status_code = db.Column(db.String(64))
    exception_class = db.Column(db.String(64))
    exception_message = db.Column(db.String(256))
    db_query_time_ms = db.Column(db.String(64))
    environment = db.Column(db.String(64))

class WindowsOSMetrics(db.Model):
    __tablename__ = 'windows_os_metrics'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    parent_id = db.Column(db.BigInteger, db.ForeignKey('integrated_data.id'), nullable=False, index=True)

    hostname = db.Column(db.String(64))
    os_version = db.Column(db.String(64))
    cpu_usage_percent = db.Column(db.String(64))
    memory_used_mb = db.Column(db.String(64))
    memory_total_mb = db.Column(db.String(64))
    memory_usage_percent = db.Column(db.String(64))
    disk_read_bytes_per_sec = db.Column(db.String(64))
    disk_write_bytes_per_sec = db.Column(db.String(64))
    disk_free_gb = db.Column(db.String(64))
    network_bytes_sent_per_sec = db.Column(db.String(64))
    network_bytes_recv_per_sec = db.Column(db.String(64))
    network_errors = db.Column(db.String(64))
    process_count = db.Column(db.String(64))
    system_uptime_seconds = db.Column(db.String(64))
    event_log_errors_last_min = db.Column(db.String(64))

class KafkaATMMetricsStream(db.Model):
    __tablename__ = 'kafka_atm_metrics_stream'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    parent_id = db.Column(db.BigInteger, db.ForeignKey('integrated_data.id'), nullable=False, index=True)

    event_id = db.Column(db.String(64))
    correlation_id = db.Column(db.String(64))
    atm_status = db.Column(db.String(64))
    transaction_rate_tps = db.Column(db.String(64))
    response_time_ms = db.Column(db.String(64))
    transaction_volume = db.Column(db.String(64))
    transaction_success_rate = db.Column(db.String(64))
    transaction_failure_reason = db.Column(db.String(256))
    failure_count = db.Column(db.String(64))
    window_duration_seconds = db.Column(db.String(64))
    kafka_partition = db.Column(db.String(64))
    kafka_offset = db.Column(db.String(64))