import { useQuery, useQueryClient } from "@tanstack/react-query"
import { useParams } from "@tanstack/react-router"
import {
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Edit3,
  Plus,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Trash2,
  Upload,
  Zap,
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

export function RequirementStudio() {
  const { projectId } = useParams({ strict: false })
  const { projects, org } = useWorkspace()
  const currentProject = projects.find((p) => p.id === projectId)
  const canManage =
    org.is_admin || currentProject?.roles.some((r) => r === "ba" || r === "pm")
  const canApprove = org.is_admin || currentProject?.roles.includes("ba")

  const queryClient = useQueryClient()
  const [selectedDocId, setSelectedDocId] = useState<string>("")
  const [filter, setFilter] = useState<string>("all")
  const [editingCriterion, setEditingCriterion] = useState<any | null>(null)
  const [showAddModal, setShowAddModal] = useState(false)
  const [showApproveModal, setShowApproveModal] = useState(false)
  const [showConsentModal, setShowConsentModal] = useState(false)
  const [busy, setBusy] = useState(false)
  const [extractionMode, setExtractionMode] = useState<string>("heuristic")
  const [selectedProvider, setSelectedProvider] = useState<string>("cloudflare")
  const [providerError, setProviderError] = useState<string | null>(null)
  const [extractionMeta, setExtractionMeta] = useState<{
    provider?: string
    model?: string
    mode?: string
    cached?: boolean
    neurons?: string
    chunks?: string
  } | null>(null)

  // Fetch AI Quota & Provider status
  const aiQuotaQuery = useQuery({
    queryKey: ["aiQuota", projectId],
    queryFn: () => api.getAiQuota(projectId!),
    enabled: !!projectId,
  })

  // Fetch documents
  const docsQuery = useQuery({
    queryKey: ["documents", projectId],
    queryFn: async () => {
      const data = await api.listDocuments(projectId!)
      if (data.length > 0 && !selectedDocId) {
        setSelectedDocId(data[0].id)
      }
      return data
    },
    enabled: !!projectId,
  })

  // Selected doc
  const activeDocId = selectedDocId || docsQuery.data?.[0]?.id || ""

  const docQuery = useQuery({
    queryKey: ["document", projectId, activeDocId],
    queryFn: () => api.getDocument(projectId!, activeDocId),
    enabled: !!projectId && !!activeDocId,
  })

  // Criteria
  const criteriaQuery = useQuery({
    queryKey: ["criteria", projectId, activeDocId],
    queryFn: () => api.listCriteria(projectId!, activeDocId),
    enabled: !!projectId && !!activeDocId,
  })

  // Coverage
  const coverageQuery = useQuery({
    queryKey: ["coverage", projectId, activeDocId],
    queryFn: () => api.getCoverage(projectId!, activeDocId),
    enabled: !!projectId && !!activeDocId,
  })

  // File upload handler
  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return
    setBusy(true)
    try {
      const doc = await api.uploadDocument(projectId!, file)
      toast.success("Document uploaded and parsed")
      await queryClient.invalidateQueries({
        queryKey: ["documents", projectId],
      })
      setSelectedDocId(doc.id)
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
      e.target.value = ""
    }
  }

  // Trigger AI extraction
  async function handleExtract(mode: string = "heuristic", provider?: string) {
    if (!activeDocId) return
    setBusy(true)
    setProviderError(null)
    setExtractionMode(mode)
    const effectiveProvider =
      provider || (mode === "live" ? selectedProvider : undefined)
    try {
      const res = await api.extractCriteria(
        projectId!,
        activeDocId,
        mode,
        effectiveProvider,
        true,
      )
      setExtractionMeta({
        provider: res.provider,
        model: res.model,
        mode: res.mode,
        cached: res.cached,
        neurons: res.neurons,
        chunks: res.chunks,
      })
      const isCloudflare = res.provider === "cloudflare"
      const label =
        mode === "live"
          ? `Criteria extracted via ${isCloudflare ? "Cloudflare Workers AI (" + res.model + ")" : "llama.cpp (" + res.model + ")"}`
          : "Criteria extracted via Deterministic Heuristic Parser"
      toast.success(res.cached ? `${label} (Loaded from Cache)` : label)
      await queryClient.invalidateQueries({
        queryKey: ["criteria", projectId, activeDocId],
      })
      await queryClient.invalidateQueries({
        queryKey: ["coverage", projectId, activeDocId],
      })
      await aiQuotaQuery.refetch()
    } catch (err) {
      const msg = errorMessage(err)
      setProviderError(msg)
      toast.error(msg)
    } finally {
      setBusy(false)
    }
  }

  // Toggle external AI authorization
  async function handleToggleAuthorizeAi(auth: boolean) {
    if (!projectId) return
    setBusy(true)
    try {
      await api.authorizeAi(projectId, auth)
      toast.success(
        auth
          ? "External AI inference authorized for this project"
          : "External AI inference revoked",
      )
      await aiQuotaQuery.refetch()
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  // Update criterion review
  async function handleSaveCriterion(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!editingCriterion) return
    const form = new FormData(e.currentTarget)
    const updateData = {
      title: String(form.get("title")),
      criterion_text: String(form.get("criterion_text")),
      is_mandatory: form.get("is_mandatory") === "on",
      ambiguity: String(form.get("ambiguity")),
      missing_details: String(form.get("missing_details")),
      status: String(form.get("status")),
    }
    if (updateData.status === "approved" && updateData.ambiguity !== "clear") {
      toast.error(
        "Cannot approve criterion with unresolved ambiguity. Please resolve ambiguity or change rating to 'clear' first.",
      )
      return
    }
    setBusy(true)
    try {
      await api.updateCriterion(projectId!, editingCriterion.id, updateData)
      toast.success("Criterion updated")
      setEditingCriterion(null)
      await queryClient.invalidateQueries({
        queryKey: ["criteria", projectId, activeDocId],
      })
      await queryClient.invalidateQueries({
        queryKey: ["coverage", projectId, activeDocId],
      })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  // Delete criterion
  async function handleDeleteCriterion(critId: string) {
    if (!window.confirm("Are you sure you want to delete this criterion?"))
      return
    setBusy(true)
    try {
      await api.deleteCriterion(projectId!, critId)
      toast.success("Criterion removed")
      await queryClient.invalidateQueries({
        queryKey: ["criteria", projectId, activeDocId],
      })
      await queryClient.invalidateQueries({
        queryKey: ["coverage", projectId, activeDocId],
      })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  // Create manual criterion
  async function handleCreateCriterion(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!activeDocId) return
    setBusy(true)
    const form = new FormData(e.currentTarget)
    const payload = {
      key: String(form.get("key")),
      title: String(form.get("title")),
      criterion_text: String(form.get("criterion_text")),
      source_location: String(form.get("source_location") || "Manual entry"),
      is_mandatory: form.get("is_mandatory") === "on",
      ambiguity: String(form.get("ambiguity") || "clear"),
    }
    try {
      await api.createCriterion(projectId!, activeDocId, payload)
      toast.success("Criterion added")
      setShowAddModal(false)
      await queryClient.invalidateQueries({
        queryKey: ["criteria", projectId, activeDocId],
      })
      await queryClient.invalidateQueries({
        queryKey: ["coverage", projectId, activeDocId],
      })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  // Approve document version
  async function handleApproveVersion() {
    if (!activeDocId) return
    setBusy(true)
    try {
      const version = await api.approveDocument(projectId!, activeDocId)
      toast.success(
        `Document version ${version.version_number} approved and locked`,
      )
      setShowApproveModal(false)
      await queryClient.invalidateQueries({
        queryKey: ["document", projectId, activeDocId],
      })
      await queryClient.invalidateQueries({
        queryKey: ["coverage", projectId, activeDocId],
      })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  const doc = docQuery.data
  const criteria = criteriaQuery.data || []
  const coverage = coverageQuery.data

  const filteredCriteria = criteria.filter((c: any) => {
    if (filter === "all") return true
    if (filter === "mandatory") return c.is_mandatory
    if (filter === "approved") return c.status === "approved"
    if (filter === "ambiguous") return c.ambiguity !== "clear"
    return true
  })

  return (
    <div className="requirement-studio">
      <div className="page-heading">
        <div>
          <a className="eyebrow" href={`/app/projects/${projectId}`}>
            Projects / {currentProject?.key} / Requirements
          </a>
          <h1>Requirement Studio</h1>
          <p>
            Extract, review, and baseline business requirements for verifiable
            UAT.
          </p>
        </div>
        <div className="header-actions">
          {canManage && (
            <label className="button secondary">
              <Upload size={16} /> Upload BRD
              <input
                type="file"
                accept=".pdf,.docx,.txt,.md"
                style={{ display: "none" }}
                onChange={handleFileUpload}
                disabled={busy}
              />
            </label>
          )}
          {canApprove &&
            coverage?.is_ready_for_cycle &&
            doc?.status !== "approved" && (
              <button
                type="button"
                className="button"
                onClick={() => setShowApproveModal(true)}
              >
                <CheckCircle2 size={16} /> Approve Version
              </button>
            )}
        </div>
      </div>

      {docsQuery.data && docsQuery.data.length > 0 ? (
        <>
          {/* Document switcher and Metadata */}
          <div className="panel doc-metadata-panel">
            <div className="doc-select-bar">
              <label>
                Document:
                <select
                  value={activeDocId}
                  onChange={(e) => setSelectedDocId(e.target.value)}
                >
                  {docsQuery.data.map((d: any) => (
                    <option key={d.id} value={d.id}>
                      {d.filename} ({d.parser_version})
                    </option>
                  ))}
                </select>
              </label>
              <div className="doc-tags">
                <span
                  className={`badge ${doc?.status === "approved" ? "positive" : "neutral"}`}
                >
                  Status: {doc?.status}
                </span>
                <span className="mono">SHA: {doc?.sha256?.slice(0, 12)}…</span>
                <span>
                  {doc?.page_count} {doc?.page_count === 1 ? "page" : "pages"}
                </span>
              </div>
            </div>

            {doc?.security_flags && doc.security_flags.length > 0 && (
              <div className="notice warning" style={{ marginTop: "1rem" }}>
                <ShieldAlert size={18} />
                <div>
                  <b>Security Notice:</b> Untrusted embedded instructions
                  detected and flagged:
                  <ul>
                    {doc.security_flags.map((f: string, i: number) => (
                      <li key={i}>{f}</li>
                    ))}
                  </ul>
                </div>
              </div>
            )}
          </div>

          {/* Coverage Summary */}
          {coverage && (
            <div className="coverage-hero panel">
              <div className="coverage-metrics">
                <div>
                  <b>
                    {coverage.approved_count}
                    <span>/{coverage.total_criteria}</span>
                  </b>
                  <small>Approved Criteria</small>
                </div>
                <div>
                  <b>{coverage.mandatory_count}</b>
                  <small>Mandatory</small>
                </div>
                <div>
                  <b>
                    {coverage.ambiguous_count + coverage.contradictory_count}
                  </b>
                  <small>Ambiguities Flagged</small>
                </div>
                <div>
                  <b>{coverage.mandatory_approved_percentage.toFixed(0)}%</b>
                  <small>Mandatory Readiness</small>
                </div>
              </div>

              <div className="coverage-status">
                {coverage.is_ready_for_cycle ? (
                  <span className="badge positive">
                    <CheckCircle2 size={14} /> Ready for UAT Cycle
                  </span>
                ) : (
                  <span className="badge warning">
                    <AlertTriangle size={14} /> Review Required Before Approval
                  </span>
                )}
                {/* AI Extraction & Governance Controls */}
                {canManage && (
                  <div
                    style={{
                      marginTop: "1rem",
                      paddingTop: "0.75rem",
                      borderTop: "1px solid var(--border)",
                      display: "flex",
                      flexDirection: "column",
                      gap: "0.6rem",
                    }}
                  >
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                        flexWrap: "wrap",
                        gap: "0.5rem",
                      }}
                    >
                      <div
                        style={{
                          display: "flex",
                          alignItems: "center",
                          gap: "0.5rem",
                          flexWrap: "wrap",
                        }}
                      >
                        <span
                          className="text-xs font-semibold"
                          style={{
                            textTransform: "uppercase",
                            letterSpacing: "0.05em",
                            color: "var(--muted-foreground)",
                          }}
                        >
                          Inference Engine:
                        </span>
                        <button
                          type="button"
                          className={`button compact ${extractionMode === "heuristic" ? "" : "secondary"}`}
                          onClick={() => handleExtract("fixture")}
                          disabled={busy || doc?.status === "approved"}
                          title={
                            doc?.status === "approved"
                              ? "Baseline is approved and locked"
                              : "Deterministic source-grounded extraction with zero cloud or API cost"
                          }
                        >
                          <Sparkles size={14} /> Deterministic Heuristic
                        </button>
                        <button
                          type="button"
                          className={`button compact ${extractionMode === "live" && selectedProvider === "cloudflare" ? "" : "secondary"}`}
                          onClick={() => {
                            setSelectedProvider("cloudflare")
                            handleExtract("live", "cloudflare")
                          }}
                          disabled={busy || doc?.status === "approved"}
                          title={
                            doc?.status === "approved"
                              ? "Baseline is approved and locked"
                              : "Cloudflare Workers AI Free Tier (@cf/google/gemma-4-26b-a4b-it)"
                          }
                        >
                          <Cpu size={14} /> Cloudflare Workers AI
                        </button>
                        <button
                          type="button"
                          className={`button compact ${extractionMode === "live" && selectedProvider === "llamacpp" ? "" : "secondary"}`}
                          onClick={() => {
                            setSelectedProvider("llamacpp")
                            handleExtract("live", "llamacpp")
                          }}
                          disabled={busy || doc?.status === "approved"}
                          title={
                            doc?.status === "approved"
                              ? "Baseline is approved and locked"
                              : "Self-Hosted llama.cpp ARM64 Instance (Qwen3-4B)"
                          }
                        >
                          <Zap size={14} /> llama.cpp (ARM64)
                        </button>
                      </div>

                      {/* Project AI Authorization Toggle */}
                      <div
                        style={{
                          display: "flex",
                          alignItems: "center",
                          gap: "0.5rem",
                        }}
                      >
                        {aiQuotaQuery.data?.project_ai_authorized ? (
                          <span
                            className="badge positive text-xs"
                            style={{
                              display: "inline-flex",
                              alignItems: "center",
                              gap: "4px",
                            }}
                          >
                            <ShieldCheck size={12} /> External AI Authorized
                            <button
                              type="button"
                              onClick={() => handleToggleAuthorizeAi(false)}
                              disabled={busy}
                              style={{
                                background: "none",
                                border: "none",
                                cursor: "pointer",
                                marginLeft: "4px",
                                padding: 0,
                                color: "inherit",
                                textDecoration: "underline",
                                fontSize: "0.75rem",
                              }}
                            >
                              Revoke
                            </button>
                          </span>
                        ) : (
                          <span
                            className="badge neutral text-xs"
                            style={{
                              display: "inline-flex",
                              alignItems: "center",
                              gap: "4px",
                            }}
                          >
                            <Shield size={12} /> AI Unapproved
                            <button
                              type="button"
                              onClick={() => setShowConsentModal(true)}
                              disabled={busy}
                              style={{
                                background: "none",
                                border: "none",
                                cursor: "pointer",
                                marginLeft: "4px",
                                padding: 0,
                                color: "var(--primary)",
                                textDecoration: "underline",
                                fontSize: "0.75rem",
                                fontWeight: 600,
                              }}
                            >
                              Authorize
                            </button>
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Telemetry and Quota Pills */}
                    <div
                      style={{
                        display: "flex",
                        gap: "0.5rem",
                        flexWrap: "wrap",
                        alignItems: "center",
                        fontSize: "0.75rem",
                      }}
                    >
                      {aiQuotaQuery.data && (
                        <>
                          <span
                            className="badge neutral mono text-xs"
                            title="Daily Cloudflare free neuron quota consumed by this organization"
                          >
                            Org Quota:{" "}
                            {aiQuotaQuery.data.organization?.neurons_consumed ||
                              0}
                            /
                            {aiQuotaQuery.data.organization?.neurons_limit ||
                              2500}{" "}
                            Neurons (
                            {aiQuotaQuery.data.organization
                              ?.requests_completed || 0}
                            /
                            {aiQuotaQuery.data.organization?.requests_limit ||
                              50}{" "}
                            reqs)
                          </span>
                          <span
                            className="badge neutral mono text-xs"
                            title="Global Cloudflare Free Tier daily limit (Strict fail-closed)"
                          >
                            Global Free Pool:{" "}
                            {aiQuotaQuery.data.global?.neurons_consumed || 0}/
                            {aiQuotaQuery.data.global?.neurons_limit || 10000}{" "}
                            Neurons
                          </span>
                          <span
                            className={`badge ${aiQuotaQuery.data.primary_provider?.configured ? "positive" : "neutral"} mono text-xs`}
                          >
                            Cloudflare:{" "}
                            {aiQuotaQuery.data.primary_provider?.configured
                              ? "Configured (@cf/google/gemma-4-26b-a4b-it)"
                              : "Not configured"}
                          </span>
                        </>
                      )}
                      {extractionMeta && (
                        <>
                          <span className="badge neutral mono text-xs">
                            Active Model: {extractionMeta.model}
                          </span>
                          {extractionMeta.cached && (
                            <span className="badge positive mono text-xs">
                              ⚡ Cached
                            </span>
                          )}
                          {extractionMeta.neurons && (
                            <span className="badge neutral mono text-xs">
                              Neurons: {extractionMeta.neurons}
                            </span>
                          )}
                          {extractionMeta.chunks && (
                            <span className="badge neutral mono text-xs">
                              Chunks: {extractionMeta.chunks}
                            </span>
                          )}
                        </>
                      )}
                    </div>
                  </div>
                )}
              </div>
              {providerError && (
                <div
                  className="panel"
                  style={{
                    marginTop: "1rem",
                    borderColor: "var(--danger)",
                    background: "rgba(239, 68, 68, 0.08)",
                    padding: "0.75rem 1rem",
                    width: "100%",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      gap: "0.5rem",
                      alignItems: "flex-start",
                      color: "var(--danger)",
                    }}
                  >
                    <AlertTriangle
                      size={18}
                      style={{ flexShrink: 0, marginTop: "2px" }}
                    />
                    <div>
                      <strong style={{ display: "block", fontSize: "0.85rem" }}>
                        Live AI Provider Offline / Configuration Failure
                      </strong>
                      <p
                        style={{
                          margin: "0.25rem 0 0 0",
                          fontSize: "0.8rem",
                          color: "inherit",
                        }}
                      >
                        {providerError}
                      </p>
                      <small
                        style={{
                          display: "block",
                          marginTop: "0.35rem",
                          opacity: 0.85,
                        }}
                      >
                        Platform fail-closed policy: Live mode strictly refuses
                        to fabricate criteria. You may use deterministic
                        heuristic extraction.
                      </small>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Criteria Management */}
          <section className="panel criteria-section">
            <div className="section-title">
              <div className="filter-tabs">
                <button
                  type="button"
                  className={filter === "all" ? "active" : ""}
                  onClick={() => setFilter("all")}
                >
                  All ({criteria.length})
                </button>
                <button
                  type="button"
                  className={filter === "mandatory" ? "active" : ""}
                  onClick={() => setFilter("mandatory")}
                >
                  Mandatory
                </button>
                <button
                  type="button"
                  className={filter === "approved" ? "active" : ""}
                  onClick={() => setFilter("approved")}
                >
                  Approved
                </button>
                <button
                  type="button"
                  className={filter === "ambiguous" ? "active" : ""}
                  onClick={() => setFilter("ambiguous")}
                >
                  Ambiguous
                </button>
              </div>
              {doc?.status === "approved" ? (
                <span
                  className="badge positive"
                  style={{ fontSize: "0.8rem", padding: "0.3rem 0.6rem" }}
                >
                  <ShieldCheck size={14} /> Baseline Locked
                </span>
              ) : (
                canManage && (
                  <button
                    type="button"
                    className="button secondary compact"
                    onClick={() => setShowAddModal(true)}
                  >
                    <Plus size={14} /> Add Criterion
                  </button>
                )
              )}
            </div>

            {doc?.status === "approved" && (
              <div
                className="notice positive"
                style={{ margin: "0.75rem 0 1rem 0" }}
              >
                <ShieldCheck size={18} />
                <div>
                  <b>Requirements Baseline Approved & Locked</b>
                  <p style={{ margin: "0.2rem 0 0 0", fontSize: "0.8rem" }}>
                    This specification is locked for audit integrity. Criteria
                    cannot be modified, deleted, or re-extracted while linked to
                    active releases.
                  </p>
                </div>
              </div>
            )}

            {filteredCriteria.length === 0 ? (
              <Empty title="No criteria match filter">
                <p>Extract criteria from the document or add them manually.</p>
              </Empty>
            ) : (
              <div className="criteria-list">
                {filteredCriteria.map((c: any) => (
                  <div className="criterion-card" key={c.id}>
                    <div className="criterion-header">
                      <div className="criterion-title-area">
                        <span className="mono badge neutral">{c.key}</span>
                        <h3>{c.title}</h3>
                      </div>
                      <div className="criterion-badges">
                        {c.is_mandatory && (
                          <span className="badge warning">Mandatory</span>
                        )}
                        {c.ambiguity !== "clear" && (
                          <span className="badge danger">
                            <AlertTriangle size={12} /> {c.ambiguity}
                          </span>
                        )}
                        <span
                          className={`badge ${c.status === "approved" ? "positive" : c.status === "reviewed" ? "neutral" : "warning"}`}
                        >
                          {c.status}
                        </span>
                        {canManage && doc?.status !== "approved" && (
                          <div style={{ display: "flex", gap: "0.25rem" }}>
                            <button
                              type="button"
                              className="icon-button"
                              onClick={() => setEditingCriterion(c)}
                              aria-label="Review criterion"
                            >
                              <Edit3 size={15} />
                            </button>
                            <button
                              type="button"
                              className="icon-button danger"
                              onClick={() => handleDeleteCriterion(c.id)}
                              aria-label="Delete criterion"
                            >
                              <Trash2 size={15} />
                            </button>
                          </div>
                        )}
                        {doc?.status === "approved" && (
                          <span
                            className="badge neutral"
                            style={{ fontSize: "0.7rem" }}
                          >
                            Immutable
                          </span>
                        )}
                      </div>
                    </div>
                    <p className="criterion-text">{c.criterion_text}</p>
                    <div className="criterion-source">
                      <small>
                        <strong>Source:</strong> {c.source_location}
                      </small>
                      <blockquote className="excerpt">
                        "{c.source_excerpt}"
                      </blockquote>
                    </div>
                    {c.missing_details && (
                      <div
                        className="notice warning"
                        style={{ marginTop: "0.5rem" }}
                      >
                        <small>
                          <b>Ambiguity Note:</b> {c.missing_details}
                        </small>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </section>
        </>
      ) : (
        <Empty title="No requirements documents yet">
          <p>
            Upload a BRD in PDF, DOCX, TXT, or Markdown to parse criteria and
            establish traceability.
          </p>
          {canManage && (
            <label className="button">
              <Upload size={16} /> Upload First BRD
              <input
                type="file"
                accept=".pdf,.docx,.txt,.md"
                style={{ display: "none" }}
                onChange={handleFileUpload}
                disabled={busy}
              />
            </label>
          )}
        </Empty>
      )}

      {/* Review Dialog */}
      <Dialog
        open={!!editingCriterion}
        onOpenChange={(open) => !open && setEditingCriterion(null)}
      >
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>
              Review Criterion · {editingCriterion?.key}
            </DialogTitle>
            <DialogDescription>
              Verify wording, business requirement traceability, and ambiguity.
            </DialogDescription>
          </DialogHeader>
          {editingCriterion && (
            <form onSubmit={handleSaveCriterion} className="form-grid">
              <label>
                Title
                <input
                  name="title"
                  defaultValue={editingCriterion.title}
                  required
                />
              </label>
              <label className="full-width">
                Criterion Statement
                <textarea
                  name="criterion_text"
                  defaultValue={editingCriterion.criterion_text}
                  rows={4}
                  required
                />
              </label>
              <label>
                Ambiguity Rating
                <select
                  name="ambiguity"
                  defaultValue={editingCriterion.ambiguity}
                >
                  <option value="clear">Clear</option>
                  <option value="ambiguous">Ambiguous</option>
                  <option value="contradictory">Contradictory</option>
                </select>
              </label>
              <label>
                Review Status
                <select name="status" defaultValue={editingCriterion.status}>
                  <option value="draft">Draft</option>
                  <option value="reviewed">Reviewed</option>
                  <option value="approved">Approved</option>
                  <option value="rejected">Rejected</option>
                </select>
              </label>
              <label className="full-width">
                Missing Details / Clarification Note
                <textarea
                  name="missing_details"
                  defaultValue={editingCriterion.missing_details || ""}
                  rows={2}
                />
              </label>
              <label
                style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}
              >
                <input
                  type="checkbox"
                  name="is_mandatory"
                  defaultChecked={editingCriterion.is_mandatory}
                />
                Mandatory for Release Approval
              </label>
              <DialogFooter>
                <button
                  type="button"
                  className="button secondary"
                  onClick={() => setEditingCriterion(null)}
                >
                  Cancel
                </button>
                <button type="submit" className="button" disabled={busy}>
                  Save Review
                </button>
              </DialogFooter>
            </form>
          )}
        </DialogContent>
      </Dialog>

      {/* Approve Version Dialog */}
      <Dialog open={showApproveModal} onOpenChange={setShowApproveModal}>
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Approve & Baseline Requirement Version</DialogTitle>
            <DialogDescription>
              Freezes this requirement version for future UAT deployment cycles.
              All {coverage?.mandatory_count} mandatory criteria will be locked
              as the authoritative acceptance standard.
            </DialogDescription>
          </DialogHeader>
          <p>
            Document: <b>{doc?.filename}</b>
          </p>
          <p>
            SHA-256 Digest: <span className="mono">{doc?.sha256}</span>
          </p>
          <DialogFooter>
            <button
              type="button"
              className="button secondary"
              onClick={() => setShowApproveModal(false)}
            >
              Cancel
            </button>
            <button
              type="button"
              className="button"
              onClick={handleApproveVersion}
              disabled={busy}
            >
              {busy ? "Freezing…" : "Confirm Approval"}
            </button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Add Criterion Dialog */}
      <Dialog open={showAddModal} onOpenChange={setShowAddModal}>
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Add Acceptance Criterion</DialogTitle>
            <DialogDescription>
              Add a new business requirement criterion to this document.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleCreateCriterion} className="form-grid">
            <label>
              Key
              <input
                name="key"
                placeholder="AC-14"
                required
                minLength={2}
                maxLength={50}
              />
            </label>
            <label>
              Title
              <input
                name="title"
                placeholder="Customer Support Chat"
                required
                minLength={2}
                maxLength={255}
              />
            </label>
            <label className="full-width">
              Criterion Statement
              <textarea
                name="criterion_text"
                rows={3}
                required
                minLength={5}
                placeholder="Describe the expected business outcome..."
              />
            </label>
            <label>
              Source Location
              <input name="source_location" defaultValue="Manual entry" />
            </label>
            <label>
              Ambiguity Rating
              <select name="ambiguity" defaultValue="clear">
                <option value="clear">Clear</option>
                <option value="ambiguous">Ambiguous</option>
                <option value="contradictory">Contradictory</option>
              </select>
            </label>
            <label
              style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}
            >
              <input type="checkbox" name="is_mandatory" defaultChecked />
              Mandatory for Release Approval
            </label>
            <DialogFooter>
              <button
                type="button"
                className="button secondary"
                onClick={() => setShowAddModal(false)}
              >
                Cancel
              </button>
              <button type="submit" className="button" disabled={busy}>
                Add Criterion
              </button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Informed AI Consent Dialog */}
      <Dialog open={showConsentModal} onOpenChange={setShowConsentModal}>
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Informed AI Inference Authorization</DialogTitle>
            <DialogDescription>
              Review privacy, data transmission, and zero-cost terms before
              authorizing external AI inference for this project.
            </DialogDescription>
          </DialogHeader>
          <div
            className="space-y-3"
            style={{ fontSize: "0.85rem", color: "var(--foreground)" }}
          >
            <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border">
              <h4 style={{ fontWeight: 600, margin: "0 0 0.25rem 0" }}>
                What data is transmitted:
              </h4>
              <p style={{ margin: 0, color: "var(--muted-foreground)" }}>
                Sanitized requirements document text (uploaded BRD content) is
                transmitted strictly for acceptance criteria extraction and
                ambiguity detection.
              </p>
            </div>
            <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border">
              <h4 style={{ fontWeight: 600, margin: "0 0 0.25rem 0" }}>
                Provider & Infrastructure:
              </h4>
              <p style={{ margin: 0, color: "var(--muted-foreground)" }}>
                Cloudflare Workers AI Free Tier running open-weights model{" "}
                <code>@cf/google/gemma-4-26b-a4b-it</code> in secure serverless
                sandboxes.
              </p>
            </div>
            <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border">
              <h4 style={{ fontWeight: 600, margin: "0 0 0.25rem 0" }}>
                Strict Privacy & Zero-Cost Guarantees:
              </h4>
              <ul
                style={{
                  margin: "0.25rem 0 0 1rem",
                  padding: 0,
                  color: "var(--muted-foreground)",
                }}
              >
                <li>
                  No customer credentials, database secrets, payment tokens, or
                  user passwords are ever transmitted.
                </li>
                <li>
                  Strict daily quota limits (10,000 neurons global / 2,500 org)
                  prevent any accidental paid usage.
                </li>
                <li>
                  Fail-closed architecture: If the free tier quota is exhausted,
                  the system refuses inference rather than incurring billable
                  charges.
                </li>
              </ul>
            </div>
          </div>
          <DialogFooter>
            <button
              type="button"
              className="button secondary"
              onClick={() => setShowConsentModal(false)}
            >
              Cancel
            </button>
            <button
              type="button"
              className="button"
              disabled={busy}
              onClick={async () => {
                setShowConsentModal(false)
                await handleToggleAuthorizeAi(true)
              }}
            >
              Confirm & Authorize
            </button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
