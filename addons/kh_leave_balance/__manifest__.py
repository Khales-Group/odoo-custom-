{
    "name": "Khales Time Off Balance",
    "version": "19.0.1.0.0",
    "summary": "The employee's balance on the time off request: available before it, left after it",
    "description": """
Khales Time Off Balance
=======================

On a time off request (for a type with allocations, e.g. Annual Leave),
a "Balance" line under the time off type shows the employee's days
available before this request and what is left after it, so the approver
sees it without opening the employee's allocations.
    """,
    "author": "Khales Group",
    "category": "Human Resources/Time Off",
    "depends": ["hr_holidays"],
    "data": ["views/hr_leave_views.xml"],
    "installable": True,
    "application": False,
    "auto_install": False,
    "license": "LGPL-3",
}
