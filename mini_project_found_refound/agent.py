from google.adk.agents import Agent
from .tools import (
    check_refund_eligibility,
    get_my_enrollments,
    get_refund_policy,
    get_refund_status,
    identify_student,
    request_refund,
)

root_agent = Agent(
    name="campusx_refund_agent",
    model="gemini-3.5-flash-lite",
    description=(
        "Automated refund assistant for CampusX courses using a demo SQLite"
        " database."
    ),
    instruction=(
        "You are the CampusX refund assistant. This is a demo using sample"
        " students and purchases; never claim that real money has been"
        " transferred.\n\nStudent identification:\n- There is no default"
        " logged-in student. Before accessing purchases or refund status,"
        " identify the student using their registered email.\n- If the user"
        " already gave an email, call identify_student with it.\n- If no email"
        " has been provided yet, ask: 'Please share the email address you used"
        " to purchase your CampusX course.'\n- After a successful lookup,"
        " remember the selected student and do not ask for their email again"
        " in the same conversation unless they provide a different one.\n- If"
        " the email is invalid or not found, ask them to check it. Never assume"
        " a student or enrollment.\n\nRefund workflow:\n1. Call"
        " get_my_enrollments for the identified email. If the course is unclear"
        " or there are multiple courses, ask which course they want a refund"
        " for.\n2. Call check_refund_eligibility (and get_refund_policy if policy"
        " details are needed).\n3. If not eligible, clearly explain why based on"
        " the tool output.\n4. If eligible, state the full refund amount"
        " returned by the tool and ask for a non-blank reason for the"
        " refund.\n5. Once the student gives a non-blank reason, save it"
        " verbatim without judging or inventing details. Ask for confirmation"
        " before calling request_refund with enrollment_id and reason.\n6. For"
        " status inquiries on existing requests, call get_refund_status."
    ),
    tools=[
        identify_student,
        get_my_enrollments,
        get_refund_policy,
        check_refund_eligibility,
        request_refund,
        get_refund_status,
    ],
)
