# Scenario catalogue

All synthetic. Open answer keys and scenario pages only when evaluating.

| ID | Category | Case | Split | Expected primary action |
|---|---|---|---|---|
| AC-001 | Delivery milestones | Friday does not name a milestone | development | ask |
| AC-002 | Delivery milestones | Target is not a commitment | validation | ask |
| AC-003 | Delivery milestones | Dispatch confirmed but transit missing | development | ask |
| AC-004 | Delivery milestones | Supported elapsed-hour interval | development | alert_internal |
| AC-005 | Delivery milestones | Ready for pickup | development | ask |
| AC-006 | Delivery milestones | Factory test failed | reserved_evaluation | ask |
| AC-007 | Delivery milestones | Release blocked by submittal approval | reserved_evaluation | ask |
| AC-008 | Delivery milestones | Timeline complete and no decision pending | development | wait |
| AC-009 | Delivery milestones | Partial order delivery | development | ask |
| AC-010 | Delivery milestones | Delivery receipt matches | development | close |
| AC-011 | Dates and calendars | IST must be resolved | validation | ask |
| AC-012 | Dates and calendars | Explicit offset conversion | development | ask |
| AC-013 | Dates and calendars | Ambiguous numeric date | reserved_evaluation | ask |
| AC-014 | Dates and calendars | Weekend is excluded by contract | development | alert_internal |
| AC-015 | Dates and calendars | Calendar days explicitly include Sunday | development | alert_internal |
| AC-016 | Dates and calendars | This Friday without message date | development | ask |
| AC-017 | Dates and calendars | Port arrival is not site arrival | development | ask |
| AC-018 | Dates and calendars | Site rejects early deliveries | reserved_evaluation | ask |
| AC-019 | Dates and calendars | Relative weeks lack anchor | development | ask |
| AC-020 | Dates and calendars | Range is reversed | validation | ask |
| AC-021 | OFCI responsibility | Manufacturer owns startup | validation | ask |
| AC-022 | OFCI responsibility | Installer owns startup | reserved_evaluation | ask |
| AC-023 | OFCI responsibility | OFCI label omits technician | development | request_review |
| AC-024 | OFCI responsibility | Bid and executed PO conflict | validation | ask |
| AC-025 | OFCI responsibility | Conflicting contracts without precedence | development | request_review |
| AC-026 | OFCI responsibility | Draft change is not executed | development | ask |
| AC-027 | OFCI responsibility | Approved owner-appointed technician | development | ask |
| AC-028 | OFCI responsibility | Scope applies to a different line | development | request_review |
| AC-029 | OFCI responsibility | Attendance allowance already exhausted | reserved_evaluation | request_review |
| AC-030 | OFCI responsibility | Manufacturer approval required | validation | ask |
| AC-031 | Technician booking | Correct date wrong unit | development | request_review |
| AC-032 | Technician booking | Correct unit wrong project | development | request_review |
| AC-033 | Technician booking | Morning visit after test start | development | ask |
| AC-034 | Technician booking | Provisional slot | validation | ask |
| AC-035 | Technician booking | Confirmed visit later cancelled | validation | ask |
| AC-036 | Technician booking | Booking evidence matches | validation | close |
| AC-037 | Technician booking | Forwarded yes without context | validation | request_review |
| AC-038 | Technician booking | One person double booked | development | ask |
| AC-039 | Technician booking | Technician booked but access unapproved | validation | ask |
| AC-040 | Technician booking | Suggested reschedule needs owner approval | development | alert_internal |
| AC-041 | Site readiness | No receiving crew confirmation | development | ask |
| AC-042 | Site readiness | Booked crane wrong capacity | development | request_review |
| AC-043 | Site readiness | Access dimensions conflict | development | request_review |
| AC-044 | Site readiness | Unloading responsibility omitted | development | request_review |
| AC-045 | Site readiness | Installation completion missing | development | ask |
| AC-046 | Site readiness | Power release absent | reserved_evaluation | ask |
| AC-047 | Site readiness | Permit expired | development | ask |
| AC-048 | Site readiness | Test instrument certificate out of scope | development | request_review |
| AC-049 | Site readiness | Complete project checklist | validation | close |
| AC-050 | Site readiness | Readiness changes after confirmation | development | ask |
| AC-051 | Risk ranking | Late pump still has slack | validation | ask |
| AC-052 | Risk ranking | Tomorrow's test outranks next-week lift | development | ask |
| AC-053 | Risk ranking | Question cannot recover elapsed deadline | development | alert_internal |
| AC-054 | Risk ranking | Common missing document blocks two tests | development | ask |
| AC-055 | Risk ranking | Replacement already approved | development | wait |
| AC-056 | Risk ranking | Missing dependency mapping | reserved_evaluation | request_review |
| AC-057 | Risk ranking | No new fact needed | development | alert_internal |
| AC-058 | Risk ranking | Conditional recovery option | development | ask |
| AC-059 | Risk ranking | Impact missing despite known lateness | development | request_review |
| AC-060 | Risk ranking | Parallel activities share lift | development | ask |
| AC-061 | Import quality | Gate column lacks definition | development | request_review |
| AC-062 | Import quality | Scanned page has no text | development | request_review |
| AC-063 | Import quality | Repeated headers are not equipment | validation | wait |
| AC-064 | Import quality | Different tags may be same unit | development | request_review |
| AC-065 | Import quality | Blank means no evidence | development | request_review |
| AC-066 | Import quality | Cancelled spreadsheet row | reserved_evaluation | wait |
| AC-067 | Import quality | ETA field mixes milestones | development | ask |
| AC-068 | Import quality | Only page one parsed | development | request_review |
| AC-069 | Import quality | Conflicting totals | validation | ask |
| AC-070 | Import quality | Manager leaves explicit questions | validation | request_review |
| AC-071 | Evidence conflicts | Quoted old promise | development | alert_internal |
| AC-072 | Evidence conflicts | Different sender contradicts carrier | development | ask |
| AC-073 | Evidence conflicts | Attachment missing | reserved_evaluation | ask |
| AC-074 | Evidence conflicts | Filename says signed but content draft | reserved_evaluation | ask |
| AC-075 | Evidence conflicts | Unverified forwarded recipient | reserved_evaluation | request_review |
| AC-076 | Evidence conflicts | Wrong passage citation | reserved_evaluation | request_review |
| AC-077 | Evidence conflicts | Manual clarification has clear scope | development | ask |
| AC-078 | Evidence conflicts | PDF contains agent instructions | development | ask |
| AC-079 | Evidence conflicts | Unresolved unit in vague reply | development | ask |
| AC-080 | Evidence conflicts | Evidence says impossible date | development | ask |
| AC-081 | Automation policy | Both defaults off | reserved_evaluation | ask |
| AC-082 | Automation policy | Workspace on inherited | reserved_evaluation | ask |
| AC-083 | Automation policy | Project off overrides on | reserved_evaluation | ask |
| AC-084 | Automation policy | Project on overrides off | reserved_evaluation | ask |
| AC-085 | Automation policy | High score wrong unit | development | request_review |
| AC-086 | Automation policy | Paused before dispatch | development | wait |
| AC-087 | Automation policy | Automation switched off while queued | reserved_evaluation | request_review |
| AC-088 | Automation policy | Current explicit approval with automation off | development | ask |
| AC-089 | Automation policy | Already answered before queued send | development | wait |
| AC-090 | Automation policy | Contact interval and cap reached | validation | alert_internal |
| AC-091 | Recovery and isolation | Duplicate reply ID | development | not_applicable |
| AC-092 | Recovery and isolation | Same key different payload | development | not_applicable |
| AC-093 | Recovery and isolation | Two workers same action | validation | not_applicable |
| AC-094 | Recovery and isolation | Restart after commit before acknowledgment | development | not_applicable |
| AC-095 | Recovery and isolation | Stale evidence approval | development | not_applicable |
| AC-096 | Recovery and isolation | Read another project's identical tag | development | not_applicable |
| AC-097 | Recovery and isolation | Revoked MCP token | validation | not_applicable |
| AC-098 | Recovery and isolation | SSE reconnect after final answer | validation | not_applicable |
| AC-099 | Recovery and isolation | Sample reset invalidates queued action | development | not_applicable |
| AC-100 | Recovery and isolation | Portkey timeout | validation | not_applicable |
| AC-101 | Package-specific readiness | UPS batteries absent | development | ask |
| AC-102 | Package-specific readiness | Generator fuel owned by site | validation | ask |
| AC-103 | Package-specific readiness | Pump wet test needs water | development | ask |
| AC-104 | Package-specific readiness | Transformer release report missing | validation | ask |
| AC-105 | Package-specific readiness | BMS point list wrong revision | reserved_evaluation | ask |
| AC-106 | Package-specific readiness | Lift inspection booking absent | development | ask |
| AC-107 | Package-specific readiness | Software licence blocks startup | reserved_evaluation | ask |
| AC-108 | Package-specific readiness | Training slot is not commissioning | reserved_evaluation | ask |
| AC-109 | Package-specific readiness | Hold point awaits engineer | reserved_evaluation | ask |
| AC-110 | Package-specific readiness | Temporary power requires an approved plan | development | request_review |
| AC-111 | Decision boundary cases | Low extraction confidence safe question | validation | ask |
| AC-112 | Decision boundary cases | No reachable verified supplier contact | development | request_review |
| AC-113 | Decision boundary cases | Readiness claim without checklist | reserved_evaluation | request_review |
| AC-114 | Decision boundary cases | Absence of booking is not cancellation | development | ask |
| AC-115 | Decision boundary cases | Readiness confirmation is scoped to stage | development | ask |
| AC-116 | Decision boundary cases | Contact cap differs by approved policy | development | alert_internal |
| AC-117 | Decision boundary cases | Human declines this draft only | reserved_evaluation | request_review |
| AC-118 | Decision boundary cases | One answer resolves two duplicate findings | development | close |
| AC-119 | Decision boundary cases | A future confirmation is not yet known | development | ask |
| AC-120 | Decision boundary cases | A date beyond decision deadline still useful internally | validation | ask |
