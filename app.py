import streamlit as st
import pandas as pd
from datetime import datetime
from html import escape

def backend_unavailable(name, error):
    def unavailable(*args, **kwargs):
        raise RuntimeError(
            f"{name} is unavailable: {error}"
        )
    return unavailable


try:
    from modules.message_analyzer import analyze_message
except Exception as e:
    analyze_message = backend_unavailable("Message Analyzer", e)

try:
    from modules.sender_analyzer import analyze_sender
except Exception as e:
    analyze_sender = backend_unavailable("Sender Analyzer", e)

try:
    from modules.risk_assessment import assess_risk
except Exception as e:
    assess_risk = backend_unavailable("Risk Assessment", e)

try:
    from modules.feedback_manager import (
        submit_feedback,
        list_feedback
    )
except Exception as e:
    submit_feedback = backend_unavailable("Submit Feedback", e)
    list_feedback = backend_unavailable("List Feedback", e)

try:
    from modules.domain_requests import (
        submit_domain_request,
        list_domain_requests
    )
except Exception as e:
    submit_domain_request = backend_unavailable("Submit Domain Request", e)
    list_domain_requests = backend_unavailable("List Domain Requests", e)


# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="AI_MESTHREAT | Cybersecurity",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM DESIGN
# =========================================================
st.markdown("""
<style>
.metric-card {
    background: #122d35;
    border: 1px solid #24665f;
    padding: 18px;
    border-radius: 12px;
}
.metric-label {
    color: #a9c4d2;
    font-size: 12px;
    font-weight: 700;
}
.metric-value {
    color: #ffffff;
    font-size: 30px;
    font-weight: 800;
    margin-top: 6px;
}
.metric-note {
    color: #a9c4d2;
    font-size: 12px;
    margin-top: 4px;
}
.result-panel {
    background: #122d35;
    border: 1px solid #24665f;
    padding: 16px;
    border-radius: 12px;
    margin-bottom: 12px;
}
.section-header {
    margin-bottom: 14px;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================
if "analysis_logs" not in st.session_state:
    st.session_state.analysis_logs = []

if "last_analysis" not in st.session_state:
    st.session_state.last_analysis = None

if "total_analyses" not in st.session_state:
    st.session_state.total_analyses = 0


# =========================================================
# HELPER FUNCTIONS
# =========================================================
def safe_value(value, default="Not available"):
    if value is None:
        return default

    if isinstance(value, (dict, list)):
        return str(value)

    return str(value)


def get_risk_color(level):
    level = str(level).lower()

    if "high" in level or "critical" in level:
        return "#ff777f"

    if "medium" in level:
        return "#ffca68"

    if "low" in level or "safe" in level:
        return "#60dbb0"

    return "#b9cce0"


def get_risk_emoji(level):
    level = str(level).lower()

    if "high" in level or "critical" in level:
        return "🚨"

    if "medium" in level:
        return "⚠️"

    if "low" in level or "safe" in level:
        return "🛡️"

    return "🔎"


def get_reason_text(reason):
    if isinstance(reason, dict):
        description = reason.get("description", "No description")
        details = reason.get("details")

        if details:
            return f"{description} — {details}"

        return str(description)

    return str(reason)


def display_reasons(reasons):
    if not reasons:
        st.info("No specific reasons were returned.")
    else:
        for reason in reasons:
            st.markdown(f"- {escape(get_reason_text(reason))}")


def count_risk(level):
    return sum(
        1
        for item in st.session_state.analysis_logs
        if str(item.get("risk_level", "")).lower() == level.lower()
    )


def get_sender_label(message_type):
    if message_type == "Email":
        return "Sender Email Address"

    return "Phone Number / Sender ID"


# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:15px 5px 25px 5px;">
        <div style="font-size:48px;">🛡️</div>
        <div style="font-size:23px;font-weight:900;color:#ffffff;">
            AI_MESTHREAT
        </div>
        <div style="font-size:11px;color:#69d7c7;letter-spacing:2px;">
            CYBER THREAT INTELLIGENCE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "MAIN NAVIGATION",
        [
            "Dashboard",
            "Message Analysis",
            "Threat Alerts",
            "Activity Logs",
            "User Support",
            "Domain Requests"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.markdown("""
    <div style="
        background:#122d35;
        border:1px solid #24665f;
        padding:12px;
        border-radius:10px;">
        <span style="color:#64e0bc;font-weight:800;">
            ● Application Running
        </span>
        <div style="color:#a9c4d2;font-size:11px;margin-top:5px;">
            Rule-based analysis engine
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    st.caption("AI_MESTHREAT | Prototype Version")


# =========================================================
# HEADER
# =========================================================
st.markdown(
    '<div class="section-header"><h2>AI_MESTHREAT</h2>'
    '<p>Cyber Threat Intelligence</p></div>',
    unsafe_allow_html=True
)


# =========================================================
# PAGE 1: DASHBOARD
# =========================================================
if page == "Dashboard":
    st.markdown(
        '<div class="section-header"><h3>Security Overview</h3></div>',
        unsafe_allow_html=True
    )

    logs = st.session_state.analysis_logs

    total = len(logs)
    high = count_risk("High")
    medium = count_risk("Medium")
    low = count_risk("Low")

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "TOTAL ANALYSES", total, "All analyzed messages"),
        (col2, "HIGH RISK", high, "High-risk results"),
        (col3, "MEDIUM RISK", medium, "Potential threats"),
        (col4, "LOW RISK", low, "Lower-risk results")
    ]

    for column, label, value, note in metrics:
        with column:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-note">{note}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("")

    left, right = st.columns([1.4, 1])

    with left:
        st.markdown("### Recent Activity")

        if logs:
            recent = []

            for item in reversed(logs[-5:]):
                recent.append({
                    "Time": item["date"],
                    "Type": item["message_type"],
                    "Sender": item["sender"],
                    "Risk": item["risk_level"]
                })

            st.dataframe(
                pd.DataFrame(recent),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No analysis activity yet. Start by analyzing a message.")

    with right:
        st.markdown("### Risk Distribution")

        if total > 0:
            risk_data = pd.DataFrame({
                "Risk Level": ["High", "Medium", "Low"],
                "Count": [high, medium, low]
            })

            st.bar_chart(
                risk_data,
                x="Risk Level",
                y="Count",
                color="#26b9a9"
            )
        else:
            st.info("Risk statistics will appear after the first analysis.")

    st.markdown("---")
    st.markdown("### Quick Access")

    quick1, quick2 = st.columns(2)

    with quick1:
        st.info(
            "Use Message Analysis to inspect suspicious SMS messages "
            "and emails."
        )

    with quick2:
        st.info(
            "Use User Support to report problems and request "
            "improvements."
        )


# =========================================================
# PAGE 2: MESSAGE ANALYSIS
# =========================================================
elif page == "Message Analysis":
    st.markdown("## Message Analysis")
    st.caption(
        "Analyze suspicious messages and inspect their security indicators."
    )

    with st.form("message_analysis_form"):
        col1, col2 = st.columns(2)

        with col1:
            message_type = st.selectbox(
                "Message Type",
                ["SMS", "Email"]
            )

        with col2:
            sender_value = st.text_input(
                get_sender_label(message_type),
                placeholder=(
                    "example@company.com"
                    if message_type == "Email"
                    else "+9665XXXXXXXX or Sender ID"
                )
            )

        claimed_institution = st.text_input(
            "Claimed Institution (Optional)",
            placeholder="Example: Ministry of Education"
        )

        message = st.text_area(
            "Message Content",
            height=220,
            placeholder=(
                "Paste the full SMS message or email content here..."
            )
        )

        analyze_button = st.form_submit_button(
            "ANALYZE MESSAGE",
            use_container_width=True
        )

    if analyze_button:
        if not message.strip():
            st.error("Please enter the message content.")

        elif not sender_value.strip():
            st.error("Please enter the sender information.")

        else:
            with st.spinner("Analyzing message and sender..."):
                try:
                    sender_type = message_type.lower()

                    sender_result = analyze_sender(
                        sender_type,
                        sender_value.strip(),
                        claimed_institution.strip() or None
                    )

                    message_result = analyze_message(message.strip())

                    final_result = assess_risk(
                        message_result,
                        sender_result
                    )

                    risk_score = final_result.get("risk_score", 0)
                    risk_level = final_result.get("risk_level", "Unknown")
                    recommendation = final_result.get(
                        "recommendation",
                        "Review the message carefully."
                    )

                    analysis_record = {
                        "sender": sender_value.strip(),
                        "message_type": message_type,
                        "risk_score": risk_score,
                        "risk_level": risk_level,
                        "recommendation": recommendation,
                        "sender_result": sender_result,
                        "message_result": message_result,
                        "date": datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    }

                    st.session_state.last_analysis = analysis_record
                    st.session_state.analysis_logs.append(analysis_record)
                    st.session_state.total_analyses += 1

                    st.success("Analysis completed successfully.")

                except Exception as error:
                    st.error("An error occurred during analysis.")

                    with st.expander("Technical Error Details"):
                        st.code(str(error))

    # Display the latest analysis
    result = st.session_state.last_analysis

    if result:
        st.divider()
        st.markdown("### Analysis Results")

        score = result.get("risk_score", 0)
        level = result.get("risk_level", "Unknown")
        color = get_risk_color(level)
        emoji = get_risk_emoji(level)

        result_col1, result_col2, result_col3 = st.columns(3)

        with result_col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">RISK SCORE</div>
                <div class="metric-value">{escape(str(score))}</div>
                <div class="metric-note">Analysis score</div>
            </div>
            """, unsafe_allow_html=True)

        with result_col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">RISK LEVEL</div>
                <div class="metric-value" style="color:{color};">
                    {emoji} {escape(str(level))}
                </div>
                <div class="metric-note">Final risk classification</div>
            </div>
            """, unsafe_allow_html=True)

        with result_col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">MESSAGE TYPE</div>
                <div class="metric-value">
                    {escape(str(result["message_type"]))}
                </div>
                <div class="metric-note">Analyzed message</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("### Security Recommendation")

        st.markdown(
            f"""
            <div class="result-panel">
                {escape(str(result["recommendation"]))}
            </div>
            """,
            unsafe_allow_html=True
        )

        sender_tab, message_tab, links_tab = st.tabs([
            "Sender Analysis",
            "Message Indicators",
            "Extracted Links"
        ])

        with sender_tab:
            sender_data = result["sender_result"]

            st.markdown("#### Sender Information")

            st.write(
                "**Sender:**",
                safe_value(sender_data.get("sender"))
            )

            st.write(
                "**Sender Status:**",
                safe_value(sender_data.get("sender_status"))
            )

            st.write(
                "**Institution:**",
                safe_value(sender_data.get("institution"))
            )

            st.markdown("#### Sender Analysis Reasons")

            display_reasons(sender_data.get("reasons", []))

        with message_tab:
            message_data = result["message_result"]

            st.markdown("#### Message Analysis Reasons")

            display_reasons(message_data.get("reasons", []))

        with links_tab:
            links = result["message_result"].get("links", [])

            if links:
                for index, link in enumerate(links, start=1):
                    if isinstance(link, dict):
                        url = link.get("url", "Unknown URL")
                        link_result = link.get("result", {})

                        if isinstance(link_result, dict):
                            link_status = link_result.get(
                                "status", "Unknown"
                            )
                            institution = link_result.get(
                                "institution",
                                link_result.get("domain", "Unknown")
                            )
                        else:
                            link_status = str(link_result)
                            institution = "Not available"

                        st.markdown(f"**Link {index}**")
                        st.code(str(url))

                        st.write(
                            "Status:",
                            safe_value(link_status)
                        )

                        st.write(
                            "Institution / Domain:",
                            safe_value(institution)
                        )

                        st.divider()
                    else:
                        st.write(str(link))
            else:
                st.info("No links were extracted from this message.")


# =========================================================
# PAGE 3: THREAT ALERTS
# =========================================================
elif page == "Threat Alerts":
    st.markdown("## Threat Alerts")
    st.caption(
        "Review high-risk and potentially suspicious analysis results."
    )

    alerts = [
        item
        for item in st.session_state.analysis_logs
        if str(item.get("risk_level", "")).lower()
        in ["high", "critical", "medium"]
    ]

    if alerts:
        for alert in reversed(alerts):
            level = alert.get("risk_level", "Unknown")
            color = get_risk_color(level)

            st.markdown(f"""
            <div class="result-panel">
                <div style="display:flex;justify-content:space-between;">
                    <b style="color:#ffffff;">
                        {escape(str(alert["message_type"]))}
                    </b>
                    <b style="color:{color};">
                        {escape(str(level))}
                    </b>
                </div>
                <div style="color:#a8bfd4;margin-top:10px;">
                    Sender: {escape(str(alert["sender"]))}
                </div>
                <div style="color:#a8bfd4;">
                    Risk Score: {escape(str(alert["risk_score"]))}
                </div>
                <div style="color:#7189a3;font-size:12px;margin-top:10px;">
                    {escape(str(alert["date"]))}
                </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander("View Recommendation"):
                st.write(alert["recommendation"])
    else:
        st.success(
            "No medium or high-risk alerts have been recorded in this session."
        )

    st.warning(
        "Risk classifications are generated by the prototype's "
        "rule-based analysis. They should be reviewed before taking action."
    )


# =========================================================
# PAGE 4: ACTIVITY LOGS
# =========================================================
elif page == "Activity Logs":
    st.markdown("## Activity Logs")
    st.caption(
        "A record of message analyses performed during this application session."
    )

    logs = st.session_state.analysis_logs

    if logs:
        log_table = []

        for item in reversed(logs):
            log_table.append({
                "Date": item["date"],
                "Message Type": item["message_type"],
                "Sender": item["sender"],
                "Risk Score": item["risk_score"],
                "Risk Level": item["risk_level"]
            })

        dataframe = pd.DataFrame(log_table)

        st.dataframe(
            dataframe,
            use_container_width=True,
            hide_index=True
        )

        csv_data = dataframe.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "Download Activity Logs CSV",
            data=csv_data,
            file_name="ai_mesthreat_activity_logs.csv",
            mime="text/csv"
        )
    else:
        st.info("No activity has been recorded yet.")

    st.divider()
    st.markdown("### Response Actions")

    st.caption(
        "These are simulated prototype actions. "
        "They do not terminate real sessions or block real websites."
    )

    action1, action2 = st.columns(2)

    with action1:
        if st.button(
            "Mark Last Analysis as Reviewed",
            use_container_width=True
        ):
            if st.session_state.last_analysis:
                st.success(
                    "The last analysis was marked as reviewed in this session."
                )
            else:
                st.warning("There is no analysis to review.")

    with action2:
        if st.button(
            "Clear Session Activity",
            use_container_width=True
        ):
            st.session_state.analysis_logs = []
            st.session_state.last_analysis = None
            st.session_state.total_analyses = 0

            st.success("Session activity cleared.")
            st.rerun()


# =========================================================
# PAGE 5: USER SUPPORT
# =========================================================
elif page == "User Support":
    st.markdown("## User Support Center")

    st.caption(
        "Report technical problems and help us improve the platform."
    )

    report_tab, history_tab = st.tabs([
        "Submit a Report",
        "Report Statistics"
    ])

    with report_tab:
        st.markdown("### Report an Issue")

        with st.form("issue_report_form"):
            issue_type = st.selectbox(
                "Issue Category",
                options=[
                    "Technical",
                    "Analysis",
                    "Text Processing",
                    "Domain",
                    "UI",
                    "Other"
                ],
                format_func=lambda value: {
                    "Technical": "برمجي",
                    "Analysis": "خطأ في تحليل الرسالة",
                    "Text Processing": "معالجة النصوص",
                    "Domain": "التحقق من النطاقات",
                    "UI": "واجهة المستخدم",
                    "Other": "أخرى"
                }[value]
            )

            analysis_channel = None

            if issue_type == "Analysis":
                analysis_channel = st.radio(
                    "Where did the analysis error occur?",
                    options=["SMS", "Email"],
                    format_func=lambda value: {
                        "SMS": "رسالة نصية (SMS)",
                        "Email": "بريد إلكتروني (Email)"
                    }[value],
                    horizontal=True
                )

            description = st.text_area(
                "Problem Description",
                placeholder=(
                    "Describe the issue and explain what happened..."
                ),
                height=130
            )

            error_details = st.text_area(
                "Technical Error Details (Optional)",
                placeholder=(
                    "Paste the error message or technical details here..."
                ),
                height=90
            )

            has_downtime = st.checkbox(
                "Did this problem cause system downtime?"
            )

            downtime_minutes = None

            if has_downtime:
                downtime_minutes = st.number_input(
                    "Estimated Downtime (Minutes)",
                    min_value=0.0,
                    value=1.0,
                    step=1.0
                )

            report_submit = st.form_submit_button(
                "SUBMIT ISSUE REPORT",
                use_container_width=True
            )

            if report_submit:
                if not description.strip():
                    st.error(
                        "Please provide a description of the problem."
                    )
                else:
                    try:
                        report_id = submit_feedback(
                            issue_type=issue_type,
                            description=description,
                            error_details=error_details.strip() or None,
                            downtime_minutes=downtime_minutes,
                            analysis_channel=analysis_channel
                        )

                        st.success(
                            f"Report submitted successfully. "
                            f"Reference ID: {report_id}"
                        )
                    except Exception as error:
                        st.error("Unable to submit the report.")

                        with st.expander("Technical Details"):
                            st.code(str(error))

    with history_tab:
        st.markdown("### Submitted Issue Reports")

        try:
            reports = list_feedback()

            if reports:
                report_rows = []

                for report in reports:
                    report_rows.append({
                        "Report ID": report.get("report_id"),
                        "Category": report.get("issue_type"),
                        "Message Type": report.get("analysis_channel") or "-",
                        "Description": report.get("description"),
                        "Downtime (Minutes)": report.get("downtime_minutes"),
                        "Date": report.get("created_at"),
                        "Status": report.get("status")
                    })

                st.dataframe(
                    pd.DataFrame(report_rows),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Reports shown here are stored in the local database. "
                    "For a public deployment, restrict access to report details."
                )
            else:
                st.info("No issue reports have been submitted yet.")

        except Exception as error:
            st.error("Could not retrieve issue reports.")
            st.code(str(error))


# =========================================================
# PAGE 6: DOMAIN REQUESTS
# =========================================================
elif page == "Domain Requests":
    st.markdown("## Domain Request Center")

    st.caption(
        "Request a review of domains that are not currently listed "
        "in the official database."
    )

    request_tab, request_history_tab = st.tabs([
        "Submit a Request",
        "Request History"
    ])

    with request_tab:
        st.markdown("### Request Domain Verification")

        st.info(
            "Submitting a domain request does not automatically "
            "make the domain trusted. Every request must be reviewed "
            "against an official source."
        )

        with st.form("domain_request_form"):
            requested_domain = st.text_input(
                "Domain Name",
                placeholder="example.gov.sa"
            )

            institution_name = st.text_input(
                "Institution Name (Optional)",
                placeholder="Name of the institution"
            )

            reason = st.text_area(
                "Reason for Request",
                placeholder=(
                    "Explain why this domain should be reviewed..."
                ),
                height=100
            )

            occurrence_count = st.number_input(
                "Number of Messages Received",
                min_value=1,
                value=1,
                step=1
            )

            evidence = st.text_input(
                "Supporting Source URL (Optional)",
                placeholder="https://official-website.gov.sa"
            )

            request_submit = st.form_submit_button(
                "SUBMIT DOMAIN REQUEST",
                use_container_width=True
            )

            if request_submit:
                if not requested_domain.strip():
                    st.error("Please enter a domain name.")
                else:
                    try:
                        result = submit_domain_request(
                            domain=requested_domain,
                            institution_name=(
                                institution_name.strip() or None
                            ),
                            reason=reason.strip() or None,
                            occurrence_count=int(occurrence_count),
                            evidence=evidence.strip() or None
                        )

                        if result.get("success"):
                            st.success(
                                "Request submitted successfully. "
                                f"Request ID: {result.get('request_id')}"
                            )
                        elif result.get("message") == "Already Exists":
                            st.warning(
                                "This domain already exists in the "
                                "official database."
                            )
                        else:
                            st.warning(
                                result.get(
                                    "message",
                                    "Request was not submitted."
                                )
                            )

                    except ValueError as error:
                        st.error(str(error))

                    except Exception as error:
                        st.error("Unable to submit domain request.")

                        with st.expander("Technical Details"):
                            st.code(str(error))

    with request_history_tab:
        st.markdown("### Domain Request Records")

        try:
            requests = list_domain_requests()

            if requests:
                request_rows = []

                for request in requests:
                    request_rows.append({
                        "Request ID": request.get("request_id"),
                        "Domain": request.get("domain"),
                        "Institution": request.get("institution_name"),
                        "Occurrences": request.get("occurrence_count"),
                        "Status": request.get("status"),
                        "Date": request.get("created_at")
                    })

                st.dataframe(
                    pd.DataFrame(request_rows),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No domain requests have been submitted.")

        except Exception as error:
            st.error("Could not retrieve domain requests.")
            st.code(str(error))


# =========================================================
# FOOTER
# =========================================================
st.markdown("---")
st.caption("AI_MESTHREAT | Cyber Threat Intelligence | Prototype Version")
