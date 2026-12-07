from odoo import api, fields, models
from odoo.tools import float_round


class HrLeave(models.Model):
    _inherit = "hr.leave"

    kh_balance_show = fields.Boolean(compute="_compute_kh_balance")
    kh_balance_before = fields.Float(compute="_compute_kh_balance", string="Available Before This Request")
    kh_balance_after = fields.Float(compute="_compute_kh_balance", string="Left After This Request")
    kh_balance_unit = fields.Char(compute="_compute_kh_balance")

    @api.depends("employee_id", "holiday_status_id", "date_from", "number_of_days", "number_of_hours", "state")
    def _compute_kh_balance(self):
        """The employee's balance of the request's type at its start date,
        without this request (as Odoo counts it: allocations minus the
        approved and pending time off), and what this request leaves."""
        for leave in self:
            leave_type = leave.holiday_status_id
            employee = leave.employee_id
            if not (employee and leave_type and leave_type.requires_allocation):
                leave.update({"kh_balance_show": False, "kh_balance_before": 0, "kh_balance_after": 0, "kh_balance_unit": False})
                continue
            data = leave_type.sudo().with_context(ignored_leave_ids=leave._origin.ids).get_allocation_data(
                employee.sudo(), leave.date_from or fields.Date.today()
            )
            info = next((item[1] for item in data[employee.sudo()] if item[3] == leave_type.id), {})
            before = info.get("virtual_remaining_leaves", 0)
            hours = leave_type.request_unit == "hour"
            taken = leave.number_of_hours if hours else leave.number_of_days
            leave.update({
                "kh_balance_show": True,
                "kh_balance_before": float_round(before, precision_digits=2),
                "kh_balance_after": float_round(before - taken, precision_digits=2),
                "kh_balance_unit": "hours" if hours else "days",
            })
