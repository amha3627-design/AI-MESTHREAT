from modules.database import (
add_domain_request,
get_domain_requests,
update_domain_request_status,
get_domain,
add_domain,
normalize_domain
)

REQUEST_STATUSES = [
"Pending",
"Under Review",
"Approved",
"Rejected",
"Already Exists"
]

def submit_domain_request(
 domain,
 institution_name=None,
 reason=None,
 occurrence_count=1,
 evidence=None
):
 domain = normalize_domain(domain)

 if get_domain(domain):
    return {
        "success": False,
        "message": "Already Exists"
    }

 return add_domain_request(
    domain=domain,
    institution_name=institution_name,
    reason=reason,
    occurrence_count=occurrence_count,
    evidence=evidence
)
def list_domain_requests(status=None):
 return get_domain_requests(status)

def change_domain_request_status(request_id, status):
 if status not in REQUEST_STATUSES:
  raise ValueError("Invalid request status")

 update_domain_request_status(
    request_id,
    status
)
def approve_domain_request(
 request_id,
 institution_name,
 category,
 official_source,
 verification_date,
 institution_name_en=None,
 institution_name_ar=None
):
 if not institution_name or not institution_name.strip():
  raise ValueError("Institution name is required")

 if not official_source or not official_source.strip():
    raise ValueError("Official source is required")

 requests = get_domain_requests()

 request = next(
    (
        item for item in requests
        if item["request_id"] == request_id
    ),
    None
)

 if request is None:
    raise ValueError("Request not found")

 if request["status"] not in ["Pending", "Under Review"]:
    raise ValueError("Request cannot be approved")

 domain = request["domain"]

 if get_domain(domain):
    update_domain_request_status(
        request_id,
        "Already Exists"
    )
    return False

 add_domain(
    institution_name=institution_name,
    domain=domain,
    category=category,
    official_source=official_source,
    verification_date=verification_date,
    institution_name_en=institution_name_en,
    institution_name_ar=institution_name_ar
)

 update_domain_request_status(
    request_id,
    "Approved"
)

 return True