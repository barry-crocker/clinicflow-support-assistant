# ClinicFlow fictional module catalog

FICTIONAL — SYNTHETIC DEMO DATA — NO REAL CLINIC OR PATIENT DATA

Version 0.1. All behavior below is invented for this prototype.

## IAM — Access & Teams

Accounts, role permissions, team membership and site access.

Primary user: Clinic administrator.

Rule: Assigned roles apply after a new sign-in; only administrators change roles.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.

## SCH — Scheduling

Appointment templates, resource availability and location calendars.

Primary user: Scheduling coordinator.

Rule: Slots require matching site hours, resource hours and appointment duration.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.

## REG — Registration & Intake

Administrative intake forms and duplicate-record review using demo records.

Primary user: Front desk.

Rule: Published form versions apply only to newly started intake sessions.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.

## DOC — Documentation

Fictional administrative encounter templates, draft saving and document output.

Primary user: Clinic staff.

Rule: Drafts are editable; finalized documents require an authorized amendment.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.

## BIL — Billing & Payments

Demo invoice configuration, sandbox payment events and reconciliation.

Primary user: Billing specialist.

Rule: Only sandbox payments exist; retries reuse an idempotency key.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.

## COM — Communications

Reminder rules, delivery preferences and simulated message queues.

Primary user: Communications coordinator.

Rule: Reminders require enabled channel, eligible event and unsuppressed demo recipient.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.

## RPT — Reporting

Operational dashboards, filters, exports and refresh status.

Primary user: Operations analyst.

Rule: Dashboards refresh hourly; site and timezone filters affect totals.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.

## INT — Integrations & Jobs

Synthetic imports, sandbox webhooks and background job monitoring.

Primary user: Integration administrator.

Rule: Imports validate schema before commit; webhook events deduplicate by event ID.

Excluded: Clinical decision-making, real patient records, production transactions and live integrations.
