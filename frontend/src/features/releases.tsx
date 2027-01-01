import { useQuery, useQueryClient } from "@tanstack/react-query"
import { useParams } from "@tanstack/react-router"
import {
  AlertTriangle,
  ArrowRight,
  Ban,
  CheckCircle2,
  CheckSquare,
  GitBranch,
  Play,
  ShieldCheck,
  XCircle,
} from "lucide-react"
import { useState } from "react"
import { toast } from "sonner"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { api, errorMessage } from "@/lib/api"
import { Empty, useWorkspace } from "./workspace"

export function ReleaseCommandCenter() {
  const { releaseId } = useParams({ strict: false })
  const { projects, org } = useWorkspace()
  const queryClient = useQueryClient()

  const [showAssignModal, setShowAssignModal] = useState(false)
  const [selectedItem, setSelectedItem] = useState<any | null>(null)
  const [selectedTester, setSelectedTester] = useState<string>("")
  const [reviewingRuleItem, setReviewingRuleItem] = useState<any | null>(null)
  const [reassigningAssignment, setReassigningAssignment] = useState<
    any | null
  >(null)
  const [reassignTesterId, setReassignTesterId] = useState<string>("")
  const [busy, setBusy] = useState(false)

  const releaseQuery = useQuery({
    queryKey: ["release", releaseId],
    queryFn: () => api.getRelease(releaseId!),
    enabled: !!releaseId,
  })

  const checklistQuery = useQuery({
    queryKey: ["checklist", releaseId],
    queryFn: () => api.getReleaseChecklist(releaseId!),
    enabled: !!releaseId,
  })

  const assignmentsQuery = useQuery({
    queryKey: ["assignments", releaseId],
    queryFn: () => api.listAssignments(releaseId!),
    enabled: !!releaseId,
  })

  const metricsQuery = useQuery({
    queryKey: ["metrics", releaseId],
    queryFn: () => api.getReleaseMetrics(releaseId!),
    enabled: !!releaseId,
    refetchInterval: 5000,
  })

  const cycle = releaseQuery.data
  const checklist = checklistQuery.data
  const assignments = assignmentsQuery.data || []
  const metrics = metricsQuery.data
  const currentProject = projects.find((p) => p.id === cycle?.project_id)

  const projectTestersQuery = useQuery({
    queryKey: ["project-testers", cycle?.project_id],
    queryFn: () => api.getProjectTesters(cycle!.project_id),
    enabled: !!cycle?.project_id,
  })

  const teamQuery = useQuery({
    queryKey: ["team", org.id],
    queryFn: () => api.team(org.id),
  })

  const projectTesters = projectTestersQuery.data || []

  const canPublish = org.is_admin || currentProject?.roles.includes("ba")
  const canAssign =
    org.is_admin || currentProject?.roles.some((r) => r === "pm" || r === "ba")

  async function handlePublishChecklist() {
    setBusy(true)
    try {
      await api.publishChecklist(releaseId!)
      toast.success("Checklist published and release activated")
      await queryClient.invalidateQueries({ queryKey: ["release", releaseId] })
      await queryClient.invalidateQueries({
        queryKey: ["checklist", releaseId],
      })
      await queryClient.invalidateQueries({ queryKey: ["metrics", releaseId] })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function handleAssignTester(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!selectedItem || !selectedTester) return
    setBusy(true)
    try {
      await api.assignTester(releaseId!, {
        item_id: selectedItem.id,
        tester_id: selectedTester,
        is_required: true,
      })
      toast.success("Tester assigned to scenario")
      setShowAssignModal(false)
      setSelectedItem(null)
      setSelectedTester("")
      await queryClient.invalidateQueries({
        queryKey: ["assignments", releaseId],
      })
      await queryClient.invalidateQueries({ queryKey: ["metrics", releaseId] })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function handleUnassignTester(assignmentId: string) {
    if (!window.confirm("Remove this tester assignment?")) return
    setBusy(true)
    try {
      await api.deleteAssignment(releaseId!, assignmentId)
      toast.success("Assignment removed")
      await queryClient.invalidateQueries({
        queryKey: ["assignments", releaseId],
      })
      await queryClient.invalidateQueries({ queryKey: ["metrics", releaseId] })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function handleReassign(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!reassigningAssignment || !reassignTesterId) return
    setBusy(true)
    try {
      await api.reassignTester(
        releaseId!,
        reassigningAssignment.id,
        reassignTesterId,
      )
      toast.success("Tester reassigned")
      setReassigningAssignment(null)
      setReassignTesterId("")
      await queryClient.invalidateQueries({
        queryKey: ["assignments", releaseId],
      })
      await queryClient.invalidateQueries({ queryKey: ["metrics", releaseId] })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  async function handleActivateRule(itemId: string) {
    setBusy(true)
    try {
      await api.activateChecklistRule(releaseId!, itemId)
      toast.success("Verification rule reviewed and approved by BA")
      setReviewingRuleItem(null)
      await queryClient.invalidateQueries({
        queryKey: ["checklist", releaseId],
      })
      await queryClient.invalidateQueries({ queryKey: ["metrics", releaseId] })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  const items = checklist?.items || []

  return (
    <div className="release-command-center">
      <div className="page-heading">
        <div>
          <a className="eyebrow" href={`/app/projects/${currentProject?.id}`}>
            Projects / {currentProject?.key} / Releases
          </a>
          <h1>Release Command Center · {cycle?.build_id}</h1>
          <p>
            Environment: <b>{cycle?.environment}</b> · Source: {cycle?.source}
          </p>
        </div>
        <div className="header-actions">
          {canPublish &&
            checklist?.version &&
            !checklist.version.is_published && (
              <button
                type="button"
                className="button"
                onClick={handlePublishChecklist}
                disabled={busy}
              >
                <CheckCircle2 size={16} /> Publish Checklist
              </button>
            )}
          <a
            className="button secondary"
            href={`/app/projects/${currentProject?.id}/requirements`}
          >
            Requirement Studio
          </a>
        </div>
      </div>

      {/* Signature Readiness Hero */}
      {metrics && (
        <section
          className={`panel readiness-hero ${metrics.is_ready_for_approval ? "ready" : "blocked"}`}
        >
          <div className="readiness-header">
            <div>
              <span className="eyebrow">Release Readiness Gate</span>
              <h2>
                {metrics.is_ready_for_approval
                  ? "Ready for Human Sign-Off"
                  : "Release Blocked"}
              </h2>
            </div>
            <span
              className={`badge ${metrics.is_ready_for_approval ? "positive" : "danger"}`}
            >
              {metrics.is_ready_for_approval ? (
                <CheckCircle2 size={16} />
              ) : (
                <AlertTriangle size={16} />
              )}
              {metrics.is_ready_for_approval
                ? "All Criteria Satisfied"
                : "Blocking Issues Pending"}
            </span>
          </div>

          {metrics.blocking_reasons && metrics.blocking_reasons.length > 0 && (
            <div className="blocking-causes">
              <b>Blocking Conditions:</b>
              <ul>
                {metrics.blocking_reasons.map((r: string, idx: number) => (
                  <li key={idx}>
                    <AlertTriangle size={14} /> {r}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* 4 Primary Metrics with Numerators and Denominators */}
          <div className="command-metrics-grid">
            <div className="metric-card">
              <span className="metric-num">
                {metrics.criteria_coverage.covered}
                <span>/{metrics.criteria_coverage.total_mandatory}</span>
              </span>
              <span className="metric-label">Requirement Coverage</span>
              <small>Mandatory criteria mapped</small>
            </div>
            <div className="metric-card">
              <span className="metric-num">
                {metrics.tester_completion.passed}
                <span>/{metrics.tester_completion.total_required}</span>
              </span>
              <span className="metric-label">Tester Confirmation</span>
              <small>
                {metrics.tester_completion.pass_percentage.toFixed(0)}% required
                passed
              </small>
            </div>
            <div className="metric-card">
              <span className="metric-num">
                {
                  items.filter((i: any) => i.min_assurance_level === "L4")
                    .length
                }
              </span>
              <span className="metric-label">L4 Outcome Rules</span>
              <small>Backed by backend events</small>
            </div>
            <div className="metric-card">
              <span
                className={`metric-num ${metrics.unresolved_issues_count > 0 ? "text-danger" : ""}`}
              >
                {metrics.unresolved_issues_count}
              </span>
              <span className="metric-label">Unresolved Defects</span>
              <small>Failed test reports</small>
            </div>
          </div>
        </section>
      )}

      {/* Lifecycle strip */}
      <div className="lifecycle-strip panel">
        <span className="step done">
          <CheckCircle2 size={15} /> BRD Approved
        </span>
        <ArrowRight size={14} />
        <span className="step done">
          <GitBranch size={15} /> Build Deployed ({cycle?.build_id})
        </span>
        <ArrowRight size={14} />
        <span
          className={`step ${checklist?.version?.is_published ? "done" : "current"}`}
        >
          <CheckSquare size={15} /> Checklist{" "}
          {checklist?.version?.is_published ? "Published" : "Draft"}
        </span>
        <ArrowRight size={14} />
        <span
          className={`step ${metrics?.tester_completion?.passed === metrics?.tester_completion?.total_required && metrics?.tester_completion?.total_required > 0 ? "done" : "pending"}`}
        >
          <Play size={15} /> Human Testing
        </span>
        <ArrowRight size={14} />
        <span
          className={`step ${metrics?.is_ready_for_approval ? "ready" : "pending"}`}
        >
          <ShieldCheck size={15} /> Owner Sign-Off
        </span>
      </div>

      {/* Checklist and Assignments Table */}
      <section className="panel checklist-section">
        <div className="section-title">
          <h2>Test Checklist & Scenarios ({items.length})</h2>
          <span className="badge neutral">
            {checklist?.version?.is_published
              ? "Published v" + checklist.version.version_number
              : "Draft Review"}
          </span>
        </div>

        {items.length === 0 ? (
          <Empty title="No checklist items generated">
            <p>
              Approve a requirements document in Requirement Studio to generate
              traceable scenarios.
            </p>
          </Empty>
        ) : (
          <div className="checklist-table-wrapper">
            <table className="checklist-table">
              <thead>
                <tr>
                  <th>Key</th>
                  <th>Scenario & Purpose</th>
                  <th>Mandatory</th>
                  <th>Policy</th>
                  <th>Assigned Testers</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item: any) => {
                  const itemAssignments = assignments.filter(
                    (a: any) => a.item_id === item.id,
                  )
                  return (
                    <tr key={item.id}>
                      <td className="mono font-bold">{item.criterion_key}</td>
                      <td>
                        <strong>{item.title}</strong>
                        <p className="scenario-purpose">{item.purpose}</p>
                      </td>
                      <td>
                        {item.is_mandatory ? (
                          <span className="badge warning">Mandatory</span>
                        ) : (
                          <span className="badge neutral">Optional</span>
                        )}
                      </td>
                      <td>
                        <div
                          style={{
                            display: "flex",
                            flexDirection: "column",
                            gap: "0.25rem",
                            alignItems: "flex-start",
                          }}
                        >
                          <span
                            className={`badge ${item.min_assurance_level === "L4" ? "positive" : "neutral"}`}
                          >
                            {item.min_assurance_level}
                          </span>
                          {item.verification_rule?.is_heuristic_rule && (
                            <span
                              className={`badge ${item.verification_rule?.activated ? "positive" : "warning"}`}
                              style={{ fontSize: "0.68rem" }}
                            >
                              {item.verification_rule?.activated
                                ? "✓ BA Approved Rule"
                                : "⏳ Pending BA Review"}
                            </span>
                          )}
                        </div>
                      </td>
                      <td>
                        {itemAssignments.length === 0 ? (
                          <span className="text-muted">Unassigned</span>
                        ) : (
                          <div className="assignment-pills">
                            {itemAssignments.map((a: any) => {
                              const member = teamQuery.data?.find(
                                (m: any) => m.id === a.tester_id,
                              )
                              return (
                                <span
                                  key={a.id}
                                  className={`badge ${a.status === "passed" ? "positive" : a.status === "failed" ? "danger" : "neutral"}`}
                                  style={{
                                    display: "inline-flex",
                                    alignItems: "center",
                                    gap: "0.25rem",
                                  }}
                                >
                                  <span>
                                    {member?.full_name ||
                                      member?.email ||
                                      "Tester"}{" "}
                                    : {a.status}
                                  </span>
                                  {canAssign && (
                                    <span
                                      style={{
                                        display: "inline-flex",
                                        gap: "2px",
                                        marginLeft: "4px",
                                      }}
                                    >
                                      <button
                                        type="button"
                                        title="Reassign tester"
                                        onClick={() => {
                                          setReassigningAssignment(a)
                                          setReassignTesterId(a.tester_id)
                                        }}
                                        style={{
                                          background: "none",
                                          border: "none",
                                          cursor: "pointer",
                                          padding: "0 2px",
                                          color: "inherit",
                                          opacity: 0.8,
                                        }}
                                      >
                                        ⇄
                                      </button>
                                      <button
                                        type="button"
                                        title="Unassign tester"
                                        onClick={() =>
                                          handleUnassignTester(a.id)
                                        }
                                        style={{
                                          background: "none",
                                          border: "none",
                                          cursor: "pointer",
                                          padding: "0 2px",
                                          color: "inherit",
                                          opacity: 0.8,
                                        }}
                                      >
                                        ×
                                      </button>
                                    </span>
                                  )}
                                </span>
                              )
                            })}
                          </div>
                        )}
                      </td>
                      <td>
                        <div
                          style={{
                            display: "flex",
                            gap: "0.35rem",
                            flexWrap: "wrap",
                          }}
                        >
                          {item.verification_rule?.is_heuristic_rule &&
                            !item.verification_rule?.activated &&
                            canPublish && (
                              <button
                                type="button"
                                className="button compact"
                                style={{
                                  fontSize: "0.75rem",
                                  padding: "0.2rem 0.5rem",
                                }}
                                onClick={() => setReviewingRuleItem(item)}
                                disabled={busy}
                              >
                                Review Rule
                              </button>
                            )}
                          {canAssign && (
                            <button
                              type="button"
                              className="button secondary compact"
                              onClick={() => {
                                setSelectedItem(item)
                                setShowAssignModal(true)
                              }}
                            >
                              Assign
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Assign Tester Dialog */}
      <Dialog open={showAssignModal} onOpenChange={setShowAssignModal}>
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>
              Assign Tester · {selectedItem?.criterion_key}
            </DialogTitle>
            <DialogDescription>
              Assign a qualified project tester to manually execute this
              scenario on the staging environment.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleAssignTester} className="form-grid">
            <label className="full-width">
              Scenario
              <input
                value={
                  selectedItem
                    ? `${selectedItem.criterion_key} · ${selectedItem.title}`
                    : ""
                }
                readOnly
              />
            </label>
            <label className="full-width">
              Project Tester
              <select
                value={selectedTester}
                onChange={(e) => setSelectedTester(e.target.value)}
                required
              >
                <option value="">Select an authorized project tester</option>
                {projectTesters.map((m: any) => (
                  <option key={m.id} value={m.id}>
                    {m.full_name || m.email} (Tester)
                  </option>
                ))}
              </select>
            </label>
            {projectTesters.length === 0 && (
              <div
                className="notice warning full-width"
                style={{ fontSize: "0.8rem" }}
              >
                No members have been assigned the <b>Tester</b> role in this
                project. Assign the Tester role in Settings → Team or Project
                Access.
              </div>
            )}
            <DialogFooter>
              <button
                type="button"
                className="button secondary"
                onClick={() => setShowAssignModal(false)}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="button"
                disabled={busy || !selectedTester}
              >
                Confirm Assignment
              </button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Reassign Tester Dialog (UI-068) */}
      <Dialog
        open={!!reassigningAssignment}
        onOpenChange={(open) => !open && setReassigningAssignment(null)}
      >
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Reassign Tester</DialogTitle>
            <DialogDescription>
              Select a different project tester to take ownership of this
              scenario.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleReassign} className="form-grid">
            <label className="full-width">
              Select New Project Tester
              <select
                value={reassignTesterId}
                onChange={(e) => setReassignTesterId(e.target.value)}
                required
              >
                <option value="">Choose a tester</option>
                {projectTesters.map((m: any) => (
                  <option key={m.id} value={m.id}>
                    {m.full_name || m.email} (Tester)
                  </option>
                ))}
              </select>
            </label>
            <DialogFooter>
              <button
                type="button"
                className="button secondary"
                onClick={() => setReassigningAssignment(null)}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="button"
                disabled={busy || !reassignTesterId}
              >
                Confirm Reassignment
              </button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Verification Rule Review Modal (FUNC-006, UI-060, UI-061) */}
      <Dialog
        open={!!reviewingRuleItem}
        onOpenChange={(open) => !open && setReviewingRuleItem(null)}
      >
        <DialogContent className="app-dialog" style={{ maxWidth: "600px" }}>
          <DialogHeader>
            <DialogTitle>
              Verification Rule Review · {reviewingRuleItem?.criterion_key}
            </DialogTitle>
            <DialogDescription>
              Inspect and approve this verification rule before publishing the
              checklist. Heuristic rules must be validated by a Business
              Analyst.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-3" style={{ fontSize: "0.85rem" }}>
            <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border">
              <strong>Scenario Title:</strong> {reviewingRuleItem?.title}
              <p className="muted" style={{ margin: "0.25rem 0 0 0" }}>
                {reviewingRuleItem?.purpose}
              </p>
            </div>
            <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border">
              <strong>Expected Business Outcome:</strong>
              <p style={{ margin: "0.25rem 0 0 0" }}>
                {reviewingRuleItem?.expected_outcome}
              </p>
            </div>
            <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border">
              <strong>Assurance Tier & Rule Specification:</strong>
              <div
                style={{
                  marginTop: "0.25rem",
                  display: "flex",
                  gap: "0.5rem",
                  alignItems: "center",
                }}
              >
                <span className="badge neutral font-mono">
                  {reviewingRuleItem?.min_assurance_level || "L3"}
                </span>
                <span className="mono text-xs">
                  {reviewingRuleItem?.verification_rule?.rule_id || "rule-auto"}
                </span>
              </div>
              <p className="text-xs muted" style={{ marginTop: "0.5rem" }}>
                Rule Predicates: Verifies execution steps and confirms matching
                outcome on the staging environment.
              </p>
            </div>
            <div className="notice warning">
              <small>
                <b>BA Governance Acknowledgment:</b> Approving this rule
                certifies that it represents the authoritative acceptance
                standard from the approved BRD.
              </small>
            </div>
          </div>
          <DialogFooter>
            <button
              type="button"
              className="button secondary"
              onClick={() => setReviewingRuleItem(null)}
            >
              Cancel
            </button>
            <button
              type="button"
              className="button"
              disabled={busy}
              onClick={() => handleActivateRule(reviewingRuleItem.id)}
            >
              Approve & Activate Rule
            </button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}

export function TesterWorkspace() {
  const queryClient = useQueryClient()
  const { org } = useWorkspace()
  const [activeItem, setActiveItem] = useState<any | null>(null)
  const [blockedItem, setBlockedItem] = useState<any | null>(null)
  const [blockedReason, setBlockedReason] = useState("")
  const [defectNotes, setDefectNotes] = useState("")
  const [checkedSteps, setCheckedSteps] = useState<
    Record<string, Record<number, boolean>>
  >({})
  const [busy, setBusy] = useState(false)

  const myTestsQuery = useQuery({
    queryKey: ["my-tests", org?.id],
    queryFn: () => api.getMyTests(org?.id),
    refetchInterval: 5000,
    enabled: !!org,
  })

  async function updateStatus(
    assignmentId: string,
    status: string,
    notes?: string,
  ) {
    setBusy(true)
    try {
      await api.updateAssignmentStatus(assignmentId, status, notes)
      toast.success(`Scenario marked as ${status}`)
      setActiveItem(null)
      setBlockedItem(null)
      setDefectNotes("")
      setBlockedReason("")
      await queryClient.invalidateQueries({ queryKey: ["my-tests"] })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  function toggleStep(assignmentId: string, stepIdx: number) {
    setCheckedSteps((prev) => ({
      ...prev,
      [assignmentId]: {
        ...(prev[assignmentId] || {}),
        [stepIdx]: !prev[assignmentId]?.[stepIdx],
      },
    }))
  }

  const tests = myTestsQuery.data || []

  return (
    <div className="tester-workspace">
      <div className="page-heading">
        <div>
          <span className="eyebrow">Workspace / Tester Queue</span>
          <h1>My Assigned Tests</h1>
          <p>
            Execute your assigned scenarios on the staging application and
            confirm business outcomes.
          </p>
        </div>
      </div>

      {tests.length === 0 ? (
        <Empty title="No tests assigned to you">
          <p>
            When project managers assign you scenarios for an active release,
            they will appear here.
          </p>
        </Empty>
      ) : (
        <div className="tester-grid">
          {tests.map(
            ({ assignment, item, release, project, organization }: any) => {
              const stepsMap = checkedSteps[assignment.id] || {}
              return (
                <div className="test-card panel" key={assignment.id}>
                  <div className="test-card-top">
                    <span className="mono badge neutral">
                      {item.criterion_key}
                    </span>
                    <span className="badge neutral">
                      {project?.name} ({release?.build_id})
                    </span>
                    {organization?.name && organization.id !== org?.id && (
                      <span className="badge warning">{organization.name}</span>
                    )}
                    <span
                      className={`badge ${assignment.status === "passed" ? "positive" : assignment.status === "failed" ? "danger" : assignment.status === "blocked" ? "warning" : "neutral"}`}
                    >
                      {assignment.status}
                    </span>
                  </div>

                  <h3>{item.title}</h3>
                  <p className="scenario-purpose">{item.purpose}</p>

                  <div className="test-instructions">
                    <b>Execution Checklist:</b>
                    <div
                      style={{
                        display: "flex",
                        flexDirection: "column",
                        gap: "0.4rem",
                        marginTop: "0.35rem",
                      }}
                    >
                      {item.steps?.map((step: string, sIdx: number) => (
                        <label
                          key={sIdx}
                          style={{
                            display: "flex",
                            alignItems: "flex-start",
                            gap: "0.5rem",
                            fontSize: "0.85rem",
                            cursor: "pointer",
                          }}
                        >
                          <input
                            type="checkbox"
                            checked={!!stepsMap[sIdx]}
                            onChange={() => toggleStep(assignment.id, sIdx)}
                            style={{ marginTop: "3px" }}
                          />
                          <span
                            style={{
                              textDecoration: stepsMap[sIdx]
                                ? "line-through"
                                : "none",
                              opacity: stepsMap[sIdx] ? 0.7 : 1,
                            }}
                          >
                            {step}
                          </span>
                        </label>
                      ))}
                    </div>
                  </div>

                  <div className="expected-box">
                    <b>Expected Business Outcome:</b>
                    <p>{item.expected_outcome}</p>
                  </div>

                  <div
                    className="notice neutral"
                    style={{ margin: "0.5rem 0", fontSize: "0.78rem" }}
                  >
                    <small>
                      <b>
                        Assurance Guidance ({item.min_assurance_level || "L3"}):
                      </b>{" "}
                      Open staging in browser, follow execution steps, and
                      confirm outcome.
                    </small>
                  </div>

                  <div className="test-actions">
                    <a
                      className="button secondary compact"
                      href={project?.staging_origin || "http://localhost:4173"}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      <Play size={13} /> Open Staging
                    </a>

                    {assignment.status !== "passed" && (
                      <button
                        type="button"
                        className="button compact positive"
                        onClick={() => updateStatus(assignment.id, "passed")}
                        disabled={busy}
                      >
                        <CheckCircle2 size={14} /> Confirm Pass
                      </button>
                    )}

                    {assignment.status !== "failed" && (
                      <button
                        type="button"
                        className="button compact danger"
                        onClick={() => setActiveItem(assignment)}
                        disabled={busy}
                      >
                        <XCircle size={14} /> Report Failure
                      </button>
                    )}

                    {assignment.status === "blocked" ? (
                      <button
                        type="button"
                        className="button secondary compact positive"
                        onClick={() =>
                          updateStatus(
                            assignment.id,
                            "in_progress",
                            "Unblocked for re-execution",
                          )
                        }
                        disabled={busy}
                      >
                        Unblock & Retest
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="button secondary compact"
                        onClick={() => setBlockedItem(assignment)}
                        disabled={busy}
                      >
                        <Ban size={14} /> Blocked
                      </button>
                    )}
                  </div>

                  {assignment.notes && (
                    <div
                      className="notice warning"
                      style={{ marginTop: "0.75rem" }}
                    >
                      <small>
                        <b>Notes:</b> {assignment.notes}
                      </small>
                    </div>
                  )}
                </div>
              )
            },
          )}
        </div>
      )}

      {/* Report Failure Dialog */}
      <Dialog
        open={!!activeItem}
        onOpenChange={(open) => !open && setActiveItem(null)}
      >
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Report Defect / Failure</DialogTitle>
            <DialogDescription>
              Describe the discrepancy between expected and observed behavior.
            </DialogDescription>
          </DialogHeader>
          <div className="form-grid">
            <label className="full-width">
              Observed Defect Notes
              <textarea
                value={defectNotes}
                onChange={(e) => setDefectNotes(e.target.value)}
                rows={3}
                placeholder="Observed unexpected delivery fee of INR 80 on order above INR 1,000..."
                required
              />
            </label>
            <DialogFooter>
              <button
                type="button"
                className="button secondary"
                onClick={() => setActiveItem(null)}
              >
                Cancel
              </button>
              <button
                type="button"
                className="button danger"
                onClick={() =>
                  updateStatus(activeItem.id, "failed", defectNotes)
                }
                disabled={busy || !defectNotes.trim()}
              >
                Submit Failure
              </button>
            </DialogFooter>
          </div>
        </DialogContent>
      </Dialog>

      {/* Report Blocked Dialog (UI-074, UI-075) */}
      <Dialog
        open={!!blockedItem}
        onOpenChange={(open) => !open && setBlockedItem(null)}
      >
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Report Scenario Blocked</DialogTitle>
            <DialogDescription>
              Specify why this scenario cannot currently be executed on staging.
            </DialogDescription>
          </DialogHeader>
          <div className="form-grid">
            <label className="full-width">
              Blocker Details & Environment State
              <textarea
                value={blockedReason}
                onChange={(e) => setBlockedReason(e.target.value)}
                rows={3}
                placeholder="Payment gateway sandbox 502 Bad Gateway / staging credentials expired..."
                required
              />
            </label>
            <DialogFooter>
              <button
                type="button"
                className="button secondary"
                onClick={() => setBlockedItem(null)}
              >
                Cancel
              </button>
              <button
                type="button"
                className="button warning"
                onClick={() =>
                  updateStatus(
                    blockedItem.id,
                    "blocked",
                    blockedReason || "Blocked by environment",
                  )
                }
                disabled={busy || !blockedReason.trim()}
              >
                Mark Scenario Blocked
              </button>
            </DialogFooter>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  )
}
