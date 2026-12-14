from modules.database import (
add_issue_report,
get_issue_reports,
update_issue_status
)

ISSUE_TYPES = {
"Technical": "برمجي",
"Analysis": "خطأ في تحليل الرسالة",
"Text Processing": "معالجة النصوص",
"Domain": "التحقق من النطاقات",
"UI": "واجهة المستخدم",
"Other": "أخرى"
}

ISSUE_STATUSES = [
"New",
"Under Review",
"Resolved",
"Rejected"
]

def submit_feedback(
 issue_type,
 description,
 error_details=None,
 downtime_minutes=None,
 analysis_channel=None
):
 if issue_type not in ISSUE_TYPES:
  raise ValueError("Invalid issue category")

 if not description or not description.strip():
    raise ValueError("Description cannot be empty")

 if issue_type == "Analysis":
    if analysis_channel not in ["SMS", "Email"]:
        raise ValueError(
            "Please select SMS or Email"
        )
 else:
    analysis_channel = None

 if downtime_minutes is not None:
    downtime_minutes = float(downtime_minutes)

    if downtime_minutes < 0:
        raise ValueError(
            "Downtime cannot be negative"
        )

 return add_issue_report(
    issue_type=issue_type,
    description=description,
    error_details=error_details,
    downtime_minutes=downtime_minutes,
    analysis_channel=analysis_channel
)
def list_feedback(status=None):
 return get_issue_reports(status)

def change_feedback_status(report_id, status):
 if status not in ISSUE_STATUSES:
  raise ValueError("Invalid issue status")

 update_issue_status(report_id, status)