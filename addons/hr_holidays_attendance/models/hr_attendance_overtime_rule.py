
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from collections import defaultdict

from pytz import timezone, utc

from odoo import fields, models
from odoo.tools.intervals import Intervals


class HrAttendanceOvertimeRule(models.Model):
    _name = 'hr.attendance.overtime.rule'
    _inherit = 'hr.attendance.overtime.rule'

    compensable_as_leave = fields.Boolean("Give back as time off", default=False)

    def _get_timing_type_selection(self):
        return [
            *super()._get_timing_type_selection(),
            ('leave', "When employee is off"),
        ]

    def _get_rules_intervals_by_timing_type(self, min_check_in, max_check_out, employees, schedules_intervals_by_employee):
        intervals_by_timing_type = super()._get_rules_intervals_by_timing_type(min_check_in, max_check_out, employees, schedules_intervals_by_employee)
        intervals_by_timing_type.update({'leave': schedules_intervals_by_employee['leave']})
        return intervals_by_timing_type

    def _get1_timing_overtime_intervals(self, attendances, version_map):
        overtime_intervals = super()._get1_timing_overtime_intervals(attendances, version_map)

        if self.timing_type == 'leave':
            employee = attendances.employee_id
            # Just use last version for now
            last_version = version_map[employee][max(attendances.mapped('date'))]
            leave_intervals = last_version.resource_calendar_id._leave_intervals_batch(
                utc.localize(min(attendances.mapped('check_in'))),
                utc.localize(max(attendances.mapped('check_out'))),
                employee.resource_id,
                tz=timezone(last_version._get_tz()),
            )[employee.resource_id.id]

            attendance_intervals = Intervals([(att.check_in, att.check_out, att) for att in attendances], keep_distinct=True)
            overtime_intervals = self._postprocess_overtime_intervals(attendance_intervals & leave_intervals)
        return overtime_intervals

    def _get_all_overtime_intervals_for_timing_rule(self, min_check_in, max_check_out, attendances, schedules_intervals_by_employee):
        overtime_by_employee_by_attendance = super()._get_all_overtime_intervals_for_timing_rule(min_check_in, max_check_out, attendances, schedules_intervals_by_employee)

        if rules := self.filtered(lambda r: r.timing_type == 'leave'):
            employees = attendances.employee_id
            leave_intervals = self._get_rules_intervals_by_timing_type(
                min_check_in,
                max_check_out,
                employees,
                schedules_intervals_by_employee
            )['leave']

            attendances_intervals_by_employee = defaultdict(Intervals)
            attendances_by_employee = attendances.grouped('employee_id')
            for employee, emp_attendance in attendances_by_employee.items():
                attendances_intervals_by_employee[employee] = Intervals([
                    (*attendance._get_localized_times(), attendance)
                for attendance in emp_attendance], keep_distinct=True)

            rules._fill_overtime_for_timing_rules(employees, leave_intervals, attendances_intervals_by_employee, overtime_by_employee_by_attendance)

        return overtime_by_employee_by_attendance

    def _extra_overtime_vals(self):
        if not self:
            return {
                **super()._extra_overtime_vals(),
                'compensable_as_leave': False,
            }

        res = super()._extra_overtime_vals()
        res['compensable_as_leave'] = any(self.mapped('compensable_as_leave'))
        if self.ruleset_id.rate_combination_mode == 'sum' and any(self.mapped('paid')):
            combined_rate = 1.0
            combined_rate += sum(r.amount_rate - 1.0 for r in self.filtered(
                lambda r: r.paid and not r.compensable_as_leave
            ))
            combined_rate += sum(r.amount_rate for r in self.filtered(
                lambda r: r.paid and r.compensable_as_leave
            ))
            res['amount_rate'] = combined_rate
        return res
