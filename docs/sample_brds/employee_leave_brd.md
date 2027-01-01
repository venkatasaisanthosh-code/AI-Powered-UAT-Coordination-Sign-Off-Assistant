# Business Requirements Document: Nexora Enterprise Leave & Attendance Portal

## 1. Document Overview
- **Project**: People Operations Cloud System
- **Module**: Annual Leave Accrual, Carry-Over, and Manager Approval
- **Version**: 1.2.0
- **Author**: Human Resources Operations Manager

## 2. Business Objectives
Automate statutory and discretionary paid time off (PTO) accruals while ensuring departmental staffing minimums are continuously maintained.

## 3. Acceptance Criteria

### HR-01: Pro-Rated Annual Leave Accrual
- **Requirement**: Full-time employees accrue 1.75 days of paid annual leave per completed calendar month of active service.
- **Verification Rule**: IF `employee.status == 'active'` THEN `accrual.monthly_days == 1.75`.
- **Assurance Level**: L4 (Signed payroll ledger event).

### HR-02: Year-End Maximum Carry-Over Cap
- **Requirement**: Unused annual leave up to a maximum of 5 days rolls over into the subsequent calendar year; excess balances expire.
- **Verification Rule**: `leave.rollover_days == min(employee.unused_leave, 5)`.
- **Assurance Level**: L2 (Year-end balance statement artifact).

### HR-03: Team Minimum Coverage Gate
- **Requirement**: Leave requests that would reduce active team coverage below 60% must be flagged and require departmental VP override.
- **Verification Rule**: IF `team.projected_coverage < 0.60` THEN `request.requires_vp_override == true`.
- **Assurance Level**: L3 (Recorded manager review session).
