import type {
  Document,
  Equipment,
  Finding,
  FollowUp,
  Forecast,
  ImportDraft,
  Message,
  Order,
  Project,
  Recommendation,
  Review,
  SourceRef,
  Supplier,
} from "./types";

export const SAMPLE_DOC_URLS: Record<string, string> = {
  "order-17": "/sample-docs/alpha-order.pdf",
  "site-schedule": "/sample-docs/alpha-site-schedule.csv",
  "b-po": "/sample-docs/beta-order-and-update.pdf",
  "b-schedule": "/sample-docs/beta-site-schedule.csv",
};

export interface MockProjectState {
  project: Project;
  documents: Array<Document>;
  sources: Array<SourceRef>;
  suppliers: Array<Supplier>;
  orders: Array<Order>;
  equipment: Array<Equipment>;
  deliveries: Array<Forecast>;
  findings: Array<Finding>;
  recommendations: Array<Recommendation>;
  followUps: Array<FollowUp>;
  reviews: Array<Review>;
  messages: Array<Message>;
  imports: Record<string, ImportDraft>;
}

export function createInitialAlphaState(
  workspaceAutoFollowUps: boolean,
  projectId = "alpha"
): MockProjectState {
  const effective = workspaceAutoFollowUps;
  const project: Project = {
    id: projectId,
    name: "Project Alpha",
    timezone: "Asia/Kolkata",
    kind: "sample",
    status: "active",
    attention_count: 1,
    evidence_revision: 7,
    settings: {
      auto_follow_ups_mode: "inherit",
      effective_auto_follow_ups: effective,
      effective_source: "workspace",
      version: 1,
    },
    as_of: "2026-12-01T09:00:00+05:30",
  };

  const documents: Array<Document> = [
    {
      id: "order-17",
      filename: "alpha-order.pdf",
      media_type: "application/pdf",
    },
    {
      id: "site-schedule",
      filename: "alpha-site-schedule.csv",
      media_type: "text/csv",
    },
  ];

  const sources: Array<SourceRef> = [
    {
      id: "order-contact",
      project_id: projectId,
      locator: {
        kind: "pdf",
        document_id: "order-17",
        page: 1,
        excerpt: "CH-01: supplier follow-ups to Priya Shah at North Plant.",
      },
    },
    {
      id: "order-lines",
      project_id: projectId,
      locator: {
        kind: "pdf",
        document_id: "order-17",
        page: 1,
        excerpt: "PO-A17 covers chiller CH-01 and circulation pump P-02.",
      },
    },
    {
      id: "ofci",
      project_id: projectId,
      locator: {
        kind: "pdf",
        document_id: "order-17",
        page: 1,
        excerpt: "The owner buys CH-01. West MEP installs CH-01.",
      },
    },
    {
      id: "technician-clause",
      project_id: projectId,
      locator: {
        kind: "pdf",
        document_id: "order-17",
        page: 1,
        excerpt: "Supplier shall provide the startup technician.",
      },
    },
    {
      id: "mail-friday",
      project_id: projectId,
      locator: {
        kind: "message",
        message_id: "supplier-1",
        excerpt: "Targeting Friday, pending factory test.",
      },
    },
    {
      id: "crane-row",
      project_id: projectId,
      locator: {
        kind: "csv",
        document_id: "site-schedule",
        row: 2,
        column: "change_by",
        excerpt: "2026-12-02T12:00:00+05:30",
      },
    },
    {
      id: "crane-time",
      project_id: projectId,
      locator: {
        kind: "csv",
        document_id: "site-schedule",
        row: 2,
        column: "starts_at",
        excerpt: "2026-12-04T09:00:00+05:30",
      },
    },
    {
      id: "startup-time",
      project_id: projectId,
      locator: {
        kind: "csv",
        document_id: "site-schedule",
        row: 4,
        column: "starts_at",
        excerpt: "2026-12-11T09:00:00+05:30",
      },
    },
    {
      id: "pump-time",
      project_id: projectId,
      locator: {
        kind: "csv",
        document_id: "site-schedule",
        row: 3,
        column: "starts_at",
        excerpt: "2026-12-18T09:00:00+05:30",
      },
    },
    {
      id: "pump-update",
      project_id: projectId,
      locator: {
        kind: "message",
        message_id: "supplier-pump",
        excerpt:
          "P-02 site arrival is now targeted for 3 December, one day later than planned.",
      },
    },
  ];

  const suppliers: Array<Supplier> = [
    {
      id: "north-plant",
      name: "North Plant",
      contacts: [
        {
          id: "supplier-4",
          name: "Priya Shah",
          role: "Procurement contact",
          channel: "email",
        },
      ],
      source_ids: ["order-contact", "order-lines"],
    },
  ];

  const orders: Array<Order> = [
    {
      id: "PO-A17",
      supplier_id: "north-plant",
      equipment_ids: ["CH-01", "P-02"],
      source_ids: ["order-lines"],
    },
  ];

  const ch01Forecast: Forecast = {
    project_id: projectId,
    equipment_id: "CH-01",
    as_of: "2026-12-01T09:00:00+05:30",
    evidence_revision: 7,
    status: "insufficient_evidence",
    earliest: null,
    latest: null,
    assumptions: [],
    missing_inputs: ["Confirmed dispatch or arrival date"],
    source_ids: ["mail-friday", "crane-row", "order-contact"],
    confidence: 0.91,
    review_reason: null,
  };

  const p02Forecast: Forecast = {
    project_id: projectId,
    equipment_id: "P-02",
    as_of: "2026-12-01T09:00:00+05:30",
    evidence_revision: 7,
    status: "estimated",
    earliest: "2026-12-03T08:00:00+05:30",
    latest: "2026-12-03T18:00:00+05:30",
    assumptions: [
      "Supplier reported 1-day slip to 3 December remains targeted before 18 Dec installation.",
    ],
    missing_inputs: [],
    source_ids: ["pump-update", "pump-time"],
    confidence: 0.86,
    review_reason: null,
  };

  const equipment: Array<Equipment> = [
    {
      id: "CH-01",
      label: "Chiller",
      order_ids: ["PO-A17"],
      finding_ids: ["crane-issue"],
      claims: [
        {
          id: "claim-1",
          project_id: projectId,
          equipment_id: "CH-01",
          subject: "Delivery milestone",
          value: "Friday",
          qualifier: "targeted",
          condition: "Pending factory test",
          source_ids: ["mail-friday"],
          confidence: 0.91,
          review_reason: null,
        },
        {
          id: "cl-lift",
          project_id: projectId,
          equipment_id: "CH-01",
          subject: "Crane lift",
          value: "2026-12-04T09:00:00+05:30",
          qualifier: "confirmed",
          condition: null,
          source_ids: ["crane-time"],
          confidence: 1.0,
          review_reason: null,
        },
        {
          id: "cl-rebook",
          project_id: projectId,
          equipment_id: "CH-01",
          subject: "Crane rebooking deadline",
          value: "2026-12-02T12:00:00+05:30",
          qualifier: "confirmed",
          condition: null,
          source_ids: ["crane-row"],
          confidence: 1.0,
          review_reason: null,
        },
        {
          id: "cl-test",
          project_id: projectId,
          equipment_id: "CH-01",
          subject: "Startup test",
          value: "2026-12-11T09:00:00+05:30",
          qualifier: "confirmed",
          condition: null,
          source_ids: ["startup-time"],
          confidence: 1.0,
          review_reason: null,
        },
        {
          id: "cl-tech",
          project_id: projectId,
          equipment_id: "CH-01",
          subject: "Responsible for startup technician",
          value: "North Plant",
          qualifier: "confirmed",
          condition: null,
          source_ids: ["technician-clause", "order-lines"],
          confidence: 1.0,
          review_reason: null,
        },
        {
          id: "cl-install",
          project_id: projectId,
          equipment_id: "CH-01",
          subject: "Installer",
          value: "West MEP",
          qualifier: "confirmed",
          condition: null,
          source_ids: ["ofci"],
          confidence: 1.0,
          review_reason: null,
        },
        {
          id: "cl-owner",
          project_id: projectId,
          equipment_id: "CH-01",
          subject: "Purchaser",
          value: "Project owner",
          qualifier: "confirmed",
          condition: null,
          source_ids: ["ofci"],
          confidence: 1.0,
          review_reason: null,
        },
      ],
      forecast: ch01Forecast,
    },
    {
      id: "P-02",
      label: "Circulation pump",
      order_ids: ["PO-A17"],
      finding_ids: [],
      claims: [
        {
          id: "cl-pump",
          project_id: projectId,
          equipment_id: "P-02",
          subject: "Scheduled installation",
          value: "2026-12-18T09:00:00+05:30",
          qualifier: "confirmed",
          condition: null,
          source_ids: ["pump-time"],
          confidence: 1.0,
          review_reason: null,
        },
        {
          id: "cl-pump-delay",
          project_id: projectId,
          equipment_id: "P-02",
          subject: "Site arrival",
          value: "3 December 2026",
          qualifier: "targeted",
          condition: null,
          source_ids: ["pump-update"],
          confidence: 0.9,
          review_reason: null,
        },
      ],
      forecast: p02Forecast,
    },
  ];

  const findings: Array<Finding> = [
    {
      id: "crane-issue",
      project_id: projectId,
      equipment_id: "CH-01",
      activity: "Friday crane lift",
      decision_deadline: "2026-12-02T12:00:00+05:30",
      facts: ["The booking can be changed until Wednesday noon."],
      missing: ["Meaning of Friday"],
      reason: "The crane decision expires before delivery is confirmed.",
      rank: 1,
      source_ids: ["mail-friday", "crane-row", "order-contact", "crane-time"],
      evidence_revision: 7,
      confidence: 0.94,
      review_reason: null,
    },
  ];

  const recommendations: Array<Recommendation> = [
    {
      id: "rec-1",
      project_id: projectId,
      finding_id: "crane-issue",
      equipment_id: "CH-01",
      action: "ask",
      recipient_id: "supplier-4",
      draft:
        "Will CH-01 arrive before Friday’s lift or leave the factory on Friday?",
      decision_supported: "Reschedule or keep crane booking",
      decision_deadline: "2026-12-02T12:00:00+05:30",
      source_ids: ["mail-friday", "crane-row", "order-contact", "crane-time"],
      confidence: 0.91,
      confidence_reason:
        "The order and contact match; the delivery milestone is unclear.",
      evidence_revision: 7,
      review_reason: null,
    },
  ];

  const followUps: Array<FollowUp> = [
    {
      id: "fu-1",
      project_id: projectId,
      recommendation_id: "rec-1",
      status: effective ? "queued" : "awaiting_approval",
      approval_reason: effective ? null : "workspace_auto_follow_ups_off",
      version: 1,
      evidence_revision: 7,
    },
  ];

  const reviews: Array<Review> = [
    {
      id: "review-1",
      project_id: projectId,
      finding_id: "crane-issue",
      follow_up_id: "fu-1",
      prompt:
        "Confirm wording before sending to Priya Shah (North Plant) prior to Wednesday noon crane rebooking cutoff.",
      source_ids: ["mail-friday", "crane-row", "order-contact"],
      status: effective ? "superseded" : "open",
      allowed_decisions: ["approve", "edit_and_approve", "decline", "keep_open"],
      version: 1,
      evidence_revision: 7,
      resolution: null,
    },
  ];

  const messages: Array<Message> = [
    {
      id: "supplier-1",
      project_id: projectId,
      role: "supplier",
      text: "Re: CH-01 chiller. Targeting Friday, pending factory test.",
      created_at: "2026-12-01T08:45:00+05:30",
      run_id: null,
      source_ids: ["mail-friday"],
    },
    {
      id: "supplier-pump",
      project_id: projectId,
      role: "supplier",
      text: "P-02 site arrival is now targeted for 3 December, one day later than planned.",
      created_at: "2026-12-01T08:50:00+05:30",
      run_id: null,
      source_ids: ["pump-update"],
    },
  ];

  return {
    project,
    documents,
    sources,
    suppliers,
    orders,
    equipment,
    deliveries: [ch01Forecast, p02Forecast],
    findings,
    recommendations,
    followUps,
    reviews,
    messages,
    imports: {},
  };
}

export function createBetaDraftTemplate(
  projectId: string,
  importId: string,
  runId: string,
  filenames: Array<string>
): ImportDraft {
  const hasBetaNames = filenames.some((name) =>
    name.toLowerCase().includes("beta")
  );
  const pdfName =
    filenames.find((n) => n.toLowerCase().endsWith(".pdf")) ??
    "beta-order-and-update.pdf";
  const csvName =
    filenames.find((n) => n.toLowerCase().endsWith(".csv")) ??
    "beta-site-schedule.csv";

  return {
    id: importId,
    project_id: projectId,
    status: "draft_ready",
    version: 1,
    documents: [
      {
        id: "b-po",
        filename: hasBetaNames ? "beta-order-and-update.pdf" : pdfName,
        media_type: "application/pdf",
      },
      {
        id: "b-schedule",
        filename: hasBetaNames ? "beta-site-schedule.csv" : csvName,
        media_type: "text/csv",
      },
    ],
    sources: [
      {
        id: "b-item",
        project_id: projectId,
        locator: {
          kind: "pdf",
          document_id: "b-po",
          page: 1,
          excerpt: "PO-B204 covers one air handling unit AHU-07.",
        },
      },
      {
        id: "b-supplier",
        project_id: projectId,
        locator: {
          kind: "pdf",
          document_id: "b-po",
          page: 1,
          excerpt: "Supplier: Ventra Air Systems.",
        },
      },
      {
        id: "b-contact",
        project_id: projectId,
        locator: {
          kind: "pdf",
          document_id: "b-po",
          page: 1,
          excerpt: "Supplier contact for AHU-07: Leena Rao, by email.",
        },
      },
      {
        id: "b-installer",
        project_id: projectId,
        locator: {
          kind: "pdf",
          document_id: "b-po",
          page: 1,
          excerpt: "Eastline Mechanical will install AHU-07.",
        },
      },
      {
        id: "b-update",
        project_id: projectId,
        locator: {
          kind: "pdf",
          document_id: "b-po",
          page: 2,
          excerpt:
            "Targeting factory dispatch on 9 December, pending the fan test.",
        },
      },
      {
        id: "b-msg-unit",
        project_id: projectId,
        locator: {
          kind: "pdf",
          document_id: "b-po",
          page: 2,
          excerpt: "AHU-07 / dispatch update",
        },
      },
      {
        id: "b-tag2",
        project_id: projectId,
        locator: {
          kind: "csv",
          document_id: "b-schedule",
          row: 2,
          column: "Plant tag",
          excerpt: "AHU-07",
        },
      },
      {
        id: "b-tag3",
        project_id: projectId,
        locator: {
          kind: "csv",
          document_id: "b-schedule",
          row: 3,
          column: "Plant tag",
          excerpt: "AHU-07",
        },
      },
      {
        id: "b-lift",
        project_id: projectId,
        locator: {
          kind: "csv",
          document_id: "b-schedule",
          row: 2,
          column: "Site task",
          excerpt: "Roof lift",
        },
      },
      {
        id: "b-lift-at",
        project_id: projectId,
        locator: {
          kind: "csv",
          document_id: "b-schedule",
          row: 2,
          column: "Starts (IST)",
          excerpt: "2026-12-12T09:00:00+05:30",
        },
      },
      {
        id: "b-gate",
        project_id: projectId,
        locator: {
          kind: "csv",
          document_id: "b-schedule",
          row: 2,
          column: "Gate (IST)",
          excerpt: "2026-12-10T12:00:00+05:30",
        },
      },
      {
        id: "b-test",
        project_id: projectId,
        locator: {
          kind: "csv",
          document_id: "b-schedule",
          row: 3,
          column: "Site task",
          excerpt: "Startup test",
        },
      },
      {
        id: "b-test-at",
        project_id: projectId,
        locator: {
          kind: "csv",
          document_id: "b-schedule",
          row: 3,
          column: "Starts (IST)",
          excerpt: "2026-12-16T10:00:00+05:30",
        },
      },
    ],
    records: [
      {
        id: "AHU-07",
        kind: "equipment",
        subject: "AHU-07",
        relation: "description",
        value: "Air handling unit",
        target_id: null,
        source_ids: ["b-item"],
        review_reason: null,
      },
      {
        id: "b-order",
        kind: "order",
        subject: "PO-B204",
        relation: "covers_equipment",
        value: "AHU-07",
        target_id: "AHU-07",
        source_ids: ["b-item"],
        review_reason: null,
      },
      {
        id: "b-vendor",
        kind: "supplier",
        subject: "PO-B204",
        relation: "supplier",
        value: "Ventra Air Systems",
        target_id: "b-order",
        source_ids: ["b-item", "b-supplier"],
        review_reason: null,
      },
      {
        id: "b-person",
        kind: "contact",
        subject: "Ventra Air Systems",
        relation: "procurement_contact",
        value: "Leena Rao",
        target_id: "b-vendor",
        source_ids: ["b-contact"],
        review_reason: null,
      },
      {
        id: "b-install",
        kind: "responsibility",
        subject: "AHU-07",
        relation: "installer",
        value: "Eastline Mechanical",
        target_id: "AHU-07",
        source_ids: ["b-installer"],
        review_reason: null,
      },
      {
        id: "b-dispatch",
        kind: "commitment",
        subject: "AHU-07",
        relation: "targeted_factory_dispatch",
        value: "9 December, pending the fan test",
        target_id: "AHU-07",
        source_ids: ["b-msg-unit", "b-update"],
        review_reason: null,
      },
      {
        id: "b-act-lift",
        kind: "activity",
        subject: "AHU-07",
        relation: "roof_lift_starts_at",
        value: "2026-12-12T09:00:00+05:30",
        target_id: "AHU-07",
        source_ids: ["b-tag2", "b-lift", "b-lift-at"],
        review_reason: null,
      },
      {
        id: "b-act-test",
        kind: "activity",
        subject: "AHU-07",
        relation: "startup_test_starts_at",
        value: "2026-12-16T10:00:00+05:30",
        target_id: "AHU-07",
        source_ids: ["b-tag3", "b-test", "b-test-at"],
        review_reason: null,
      },
      {
        id: "b-raw-gate",
        kind: "milestone",
        subject: "AHU-07 roof lift",
        relation: "unmapped_schedule_value",
        value: "2026-12-10T12:00:00+05:30",
        target_id: "b-act-lift",
        source_ids: ["b-tag2", "b-lift", "b-gate"],
        review_reason:
          "Gate could refer to site access or a decision deadline. Ask the project manager.",
      },
    ],
    mappings: [
      { document_id: "b-schedule", column: "Plant tag", field: "equipment_id" },
      { document_id: "b-schedule", column: "Site task", field: "activity" },
      { document_id: "b-schedule", column: "Starts (IST)", field: "starts_at" },
      { document_id: "b-schedule", column: "Gate (IST)", field: null },
    ],
    open_questions: [
      "What does the Gate (IST) column mean for the roof lift?",
      "Who is responsible for providing the AHU-07 startup technician?",
      "When will AHU-07 arrive on site?",
    ],
    run_id: runId,
  };
}
