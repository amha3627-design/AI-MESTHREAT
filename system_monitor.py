from modules.database import (
    start_downtime,
    end_downtime,
    get_active_downtime,
    get_downtime_records
)


def report_system_down(description=None):
    return start_downtime(description)


def report_system_recovered(downtime_id):
    return end_downtime(downtime_id)


def check_system_downtime():
    return get_active_downtime()


def downtime_history():
    return get_downtime_records()