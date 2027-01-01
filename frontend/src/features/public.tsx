import {
  ArrowRight,
  Building2,
  Check,
  CheckCheck,
  CircleAlert,
  FileText,
  Fingerprint,
  GitBranch,
  LockKeyhole,
  LogIn,
  Mail,
  Menu,
  Send,
  ShieldCheck,
  Users,
  X,
} from "lucide-react"
import { type FormEvent, useState } from "react"
import { Brand, ThemeToggle } from "@/components/brand"

export function PublicHeader() {
  const [open, setOpen] = useState(false)
  const close = () => setOpen(false)

  return (
    <header className="public-header">
      <div className="container header-inner">
        <Brand onClick={close} />
        <nav
          className={open ? "public-nav open" : "public-nav"}
          aria-label="Main navigation"
        >
          <a href="/product" onClick={close}>
            Product
          </a>
          <a href="/how-it-works" onClick={close}>
            How it works
          </a>
          <a href="/security" onClick={close}>
            Security
          </a>
          <a href="/docs" onClick={close}>
            Docs
          </a>
          <a href="/demo" onClick={close}>
            Demo
          </a>
          {open && (
            <div
              className="mobile-menu-actions"
              style={{
                display: "flex",
                flexDirection: "column",
                gap: "0.75rem",
                marginTop: "1rem",
              }}
            >
              <a className="button wide" href="/signup" onClick={close}>
                Create workspace
              </a>
              <a
                className="button secondary wide"
                href="/login"
                onClick={close}
              >
                Sign in
              </a>
            </div>
          )}
        </nav>
        <div className="header-actions">
          <ThemeToggle />
          <a className="sign-in-link" href="/login">
            Sign in
          </a>
          <a className="button compact" href="/signup">
            Get started
          </a>
          <button
            type="button"
            className="icon-button menu-toggle"
            aria-label={open ? "Close navigation" : "Open navigation"}
            aria-expanded={open}
            onClick={() => setOpen(!open)}
          >
            {open ? <X /> : <Menu />}
          </button>
        </div>
      </div>
    </header>
  )
}

export function Footer() {
  return (
    <footer className="footer container">
      <div>
        <Brand />
        <p>From requirements to release confidence.</p>
        <small>Built for accountable business acceptance.</small>
      </div>
      <div>
        <span className="eyebrow">Explore</span>
        <a href="/product">Product</a>
        <a href="/how-it-works">How it works</a>
        <a href="/demo">Demo</a>
        <a href="/docs">Documentation</a>
      </div>
      <div>
        <span className="eyebrow">Trust</span>
        <a href="/security">Security</a>
        <a href="/privacy">Privacy Policy</a>
        <a href="/terms">Terms of Service</a>
        <a href="/contact">Contact & Support</a>
      </div>
      <div className="footer-bottom">
        © {new Date().getFullYear()} AcceptIQ ·{" "}
        <span>Human testing. Human approval.</span>
      </div>
    </footer>
  )
}

export function ReleasePreview() {
  return (
    <div className="release-preview">
      <div className="preview-toolbar">
        <span className="preview-dot" />
        <strong>Release command center</strong>
        <span className="mono">SHOP / v2.0</span>
      </div>
      <div className="preview-body">
        <div className="preview-top">
          <div>
            <span className="eyebrow">Release readiness</span>
            <h3>
              A clear view.
              <br />A considered decision.
            </h3>
          </div>
          <span className="badge warning">
            <CircleAlert size={14} /> Blocked
          </span>
        </div>
        <p className="preview-note">
          Owner review begins when required work and evidence are complete.
        </p>
        <div className="preview-metrics">
          <div>
            <b>Review</b>
            <small>Criteria coverage</small>
          </div>
          <div>
            <b>Pending</b>
            <small>Required tests</small>
          </div>
          <div>
            <b>Open</b>
            <small>Business issues</small>
          </div>
        </div>
        <div className="preview-row">
          <span className="mini-icon">
            <FileText size={17} />
          </span>
          <div>
            <b>AC-05 · Free delivery threshold</b>
            <small>BRD §3.2 · Mandatory requirement</small>
          </div>
          <span className="badge neutral">Linked</span>
        </div>
        <div className="preview-row">
          <span className="mini-icon positive">
            <CheckCheck size={17} />
          </span>
          <div>
            <b>Checkout outcome received</b>
            <small>Example workflow status</small>
          </div>
          <span className="badge positive">L4</span>
        </div>
        <div className="preview-blocker">
          <CircleAlert size={18} />
          <div>
            <b>Tester confirmations outstanding</b>
            <small>Evidence and tester results are assessed separately.</small>
          </div>
        </div>
      </div>
      <div className="preview-caption">
        Illustrative workflow preview · Example statuses
      </div>
    </div>
  )
}

const stages = [
  {
    icon: FileText,
    title: "Start with the requirement.",
    text: "Give every scenario a business reason. Keep the original source close, from first draft to final review.",
  },
  {
    icon: Users,
    title: "Keep testing human.",
    text: "Business users exercise staging, record what happened, and raise issues in their own words.",
  },
  {
    icon: Fingerprint,
    title: "Understand the evidence.",
    text: "Separate an attestation from an artifact, recorded activity, and an authenticated business outcome.",
  },
  {
    icon: ShieldCheck,
    title: "Make approval accountable.",
    text: "An assigned business owner makes the decision against a specific release and its readiness criteria.",
  },
]

export function Home() {
  return (
    <>
      <PublicHeader />
      <main id="main">
        <section className="hero container">
          <div className="hero-copy">
            <div className="hero-label">
              <span /> BUSINESS ACCEPTANCE, WITH CONTEXT
            </div>
            <h1>
              Know what
              <br />
              was tested.
              <br />
              <span>Know what’s ready.</span>
            </h1>
            <p className="hero-lead">
              Turn business requirements into evidence-backed UAT and
              accountable human sign-off.
            </p>
            <div className="hero-actions">
              <a className="button" href="/signup">
                Create your workspace
              </a>
              <a className="button secondary" href="/demo">
                Explore live demo
              </a>
            </div>
            <div className="hero-foot">
              <Check size={16} /> Human-led testing <span>·</span>
              <Check size={16} /> Traceable decisions <span>·</span>
              <Check size={16} /> Configurable deployment
            </div>
          </div>
          <div className="hero-visual">
            <div className="visual-label">
              <GitBranch size={15} /> REQUIREMENT → EVIDENCE → DECISION
            </div>
            <ReleasePreview />
            <div className="visual-foot">
              <LockKeyhole size={15} />
              <span>Evidence informs. People approve.</span>
            </div>
          </div>
        </section>

        <section className="principle-band">
          <div className="container">
            <p>
              A release deserves more than
              <br />
              <strong>“It looked fine to me.”</strong>
            </p>
            <span>
              Connect the business expectation, the observed outcome,
              <br />
              and the person accountable for the decision.
            </span>
          </div>
        </section>

        <section className="section container" id="product">
          <div className="section-heading">
            <span className="eyebrow">One connected workflow</span>
            <h2>Clarity at every handoff.</h2>
            <p>
              Designed around the people who know whether a release works for
              the business.
            </p>
          </div>
          <div className="stages">
            {stages.map(({ icon: Icon, title, text }) => (
              <article key={title}>
                <span className="feature-icon">
                  <Icon size={24} />
                </span>
                <h3>{title}</h3>
                <p>{text}</p>
              </article>
            ))}
          </div>
        </section>

        <section className="assurance-section">
          <div className="container assurance-grid">
            <div>
              <span className="eyebrow">Evidence, with honest boundaries</span>
              <h2>
                Not all “passed”
                <br />
                means the same thing.
              </h2>
              <p>
                Show what supports a result, what is still missing, and where
                human judgment is required.
              </p>
              <a className="text-link" href="/security">
                Read our evidence and security boundaries{" "}
                <ArrowRight
                  size={14}
                  style={{ display: "inline", verticalAlign: "middle" }}
                />
              </a>
            </div>
            <div className="levels">
              {[
                ["L1", "Self-reported", "The tester’s own attestation."],
                [
                  "L2",
                  "Artifact-supported",
                  "A reviewed screenshot or document.",
                ],
                [
                  "L3",
                  "Session-supported",
                  "Consented, recorded browser activity.",
                ],
                [
                  "L4",
                  "Outcome-supported",
                  "A correlated, authenticated backend event.",
                ],
              ].map(([level, title, text]) => (
                <div className="level" key={level}>
                  <span className="mono">{level}</span>
                  <div>
                    <h3>{title}</h3>
                    <p>{text}</p>
                  </div>
                  <Check size={17} />
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="section container faq">
          <div>
            <span className="eyebrow">Before you begin</span>
            <h2>
              Clear expectations.
              <br />
              No black box.
            </h2>
          </div>
          <div>
            {[
              [
                "Does AcceptIQ perform UAT automatically?",
                "No. Human business testers operate the application. AcceptIQ coordinates their queue, records genuine evidence, evaluates deterministic rules, and requires business owner authorization.",
              ],
              [
                "Does a recording prove a business outcome?",
                "A browser recording shows user interaction. An objective backend outcome requires an authenticated signed event from your staging server and an approved verification rule.",
              ],
              [
                "How does multi-tenancy work?",
                "AcceptIQ is a multi-tenant cloud SaaS backed by Supabase. Every organization is strictly isolated by foreign key constraints, Row-Level Security, and tenant-scoped storage paths.",
              ],
              [
                "How do I get started?",
                "Any user can create an account and workspace at /signup. Alternatively, you can join an existing workspace when an organization administrator sends an invitation link.",
              ],
            ].map(([q, a]) => (
              <details key={q}>
                <summary>
                  {q}
                  <span>+</span>
                </summary>
                <p>{a}</p>
              </details>
            ))}
          </div>
        </section>

        <section className="cta container">
          <div>
            <span className="eyebrow">Make the next decision a clear one</span>
            <h2>
              From requirements
              <br />
              to release confidence.
            </h2>
          </div>
          <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
            <a className="button" href="/signup">
              Create your workspace
            </a>
            <a className="button secondary" href="/demo">
              Explore live demo
            </a>
          </div>
        </section>
      </main>
      <Footer />
    </>
  )
}

export function DemoPage() {
  return (
    <>
      <PublicHeader />
      <main className="container info-page" id="main">
        <span className="eyebrow">AcceptIQ / Demonstration</span>
        <h1>Acceptance Workflow Demonstration</h1>
        <p className="intro">
          Explore an illustrative acceptance workflow. A ShopFlow target can be
          linked when a deployment explicitly configures one.
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
            gap: "1.5rem",
            marginTop: "2rem",
          }}
        >
          <div
            className="card"
            style={{
              padding: "1.75rem",
              display: "flex",
              flexDirection: "column",
              gap: "1rem",
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <span
                className="badge positive"
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: "0.35rem",
                }}
              >
                <span
                  style={{
                    width: 8,
                    height: 8,
                    borderRadius: "50%",
                    background: "currentColor",
                  }}
                />{" "}
                Local target unavailable
              </span>
              <span
                className="mono"
                style={{ fontSize: "0.8rem", color: "var(--muted-foreground)" }}
              >
                Synthetic fixture
              </span>
            </div>
            <h3>ShopFlow E-Commerce Store</h3>
            <p
              style={{
                color: "var(--muted-foreground)",
                fontSize: "0.9rem",
                flexGrow: 1,
              }}
            >
              Example scenario for discussing requirement traceability, evidence
              review, and release decisions. No live target is connected in this
              deployment.
            </p>
            <div
              style={{
                display: "flex",
                gap: "0.75rem",
                flexWrap: "wrap",
                marginTop: "0.5rem",
              }}
            >
              <button
                className="button"
                type="button"
                disabled
                title="No demo target is configured"
              >
                ShopFlow target unavailable
              </button>
              <a className="button secondary" href="/signup">
                Create Workspace
              </a>
            </div>
          </div>

          <div
            className="card"
            style={{
              padding: "1.75rem",
              display: "flex",
              flexDirection: "column",
              gap: "1rem",
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <span className="badge warning">Defect Scenario AC-05</span>
              <span
                className="mono"
                style={{ fontSize: "0.8rem", color: "var(--muted-foreground)" }}
              >
                Build v1.0.0
              </span>
            </div>
            <h3>Free Delivery Threshold Defect</h3>
            <p
              style={{
                color: "var(--muted-foreground)",
                fontSize: "0.9rem",
                flexGrow: 1,
              }}
            >
              BRD requirement: Orders exceeding INR 1,000 must receive FREE
              delivery. Build v1.0.0 incorrectly charges INR 80. AcceptIQ
              detects the contradictory outcome and deterministically blocks
              release sign-off.
            </p>
            <div
              style={{
                display: "flex",
                gap: "0.75rem",
                flexWrap: "wrap",
                marginTop: "0.5rem",
              }}
            >
              <a className="button secondary" href="/how-it-works">
                See Acceptance Flow
              </a>
              <a className="button secondary" href="/login">
                Sign In to Review
              </a>
            </div>
          </div>
        </div>

        <div className="info-sections" style={{ marginTop: "3rem" }}>
          <section>
            <h2>Step-by-Step Demonstration Walkthrough</h2>
            <div
              style={{
                display: "flex",
                flexDirection: "column",
                gap: "1rem",
                marginTop: "1rem",
              }}
            >
              <div
                style={{
                  padding: "1rem",
                  background: "var(--muted)",
                  borderRadius: "var(--radius)",
                }}
              >
                <strong>1. Ingest Requirements:</strong> Upload the business
                requirements document (BRD) in the Requirements Studio. Extract
                and review acceptance criteria AC-01 through AC-13.
              </div>
              <div
                style={{
                  padding: "1rem",
                  background: "var(--muted)",
                  borderRadius: "var(--radius)",
                }}
              >
                <strong>2. Execute with Browser Recording:</strong> As a
                business tester, start a consented testing session. Browse
                ShopFlow, add items to cart, and observe the checkout fee.
              </div>
              <div
                style={{
                  padding: "1rem",
                  background: "var(--muted)",
                  borderRadius: "var(--radius)",
                }}
              >
                <strong>3. Automated Evidence Evaluation:</strong> AcceptIQ
                compares recorded browser mutations and signed backend outcomes
                against approved verification rules.
              </div>
              <div
                style={{
                  padding: "1rem",
                  background: "var(--muted)",
                  borderRadius: "var(--radius)",
                }}
              >
                <strong>4. Accountable Owner Sign-Off:</strong> When required
                criteria pass, the Business Owner can record a decision with an
                auditable report and digest.
              </div>
            </div>
          </section>
        </div>

        <div className="hero-actions" style={{ marginTop: "2.5rem" }}>
          <a className="button" href="/signup">
            Get Started Now
          </a>
          <a className="button secondary" href="/">
            Back to Home
          </a>
        </div>
      </main>
      <Footer />
    </>
  )
}

export function ContactPage() {
  const [submitted, setSubmitted] = useState(false)
  const [ticketNumber, setTicketNumber] = useState("")
  const [topic, setTopic] = useState("support")
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setBusy(true)
    setError(null)
    const formData = new FormData(e.currentTarget)
    const payload = {
      name: String(formData.get("name") || ""),
      email: String(formData.get("email") || ""),
      topic,
      message: String(formData.get("message") || ""),
    }

    try {
      const res = await fetch("/api/v1/support/inquiries", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(
          err.message || "Failed to submit inquiry. Please try again.",
        )
      }
      const data = await res.json()
      setTicketNumber(data.ticket_number)
      setSubmitted(true)
    } catch (err: any) {
      setError(err.message || "An unexpected error occurred.")
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PublicHeader />
      <main className="container info-page" id="main">
        <span className="eyebrow">AcceptIQ / Contact & Support</span>
        <h1>We’re Here to Help</h1>
        <p className="intro">
          Have a question about AcceptIQ, need technical support, or want to
          report an issue? Our engineering team is ready to assist.
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
            gap: "2.5rem",
            marginTop: "2rem",
          }}
        >
          <div className="card" style={{ padding: "2rem" }}>
            {submitted ? (
              <div
                style={{
                  display: "flex",
                  flexDirection: "column",
                  gap: "1rem",
                  alignItems: "center",
                  textAlign: "center",
                  padding: "1.5rem 0",
                }}
              >
                <div
                  style={{
                    width: 48,
                    height: 48,
                    borderRadius: "50%",
                    background: "rgba(16, 185, 129, 0.1)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    color: "#10b981",
                  }}
                >
                  <Check size={28} />
                </div>
                <h3>Message Received</h3>
                <p
                  style={{
                    color: "var(--muted-foreground)",
                    fontSize: "0.95rem",
                  }}
                >
                  Thank you for reaching out. We have logged and persisted your
                  request under reference{" "}
                  <strong className="mono" data-testid="ticket-number">
                    {ticketNumber}
                  </strong>
                  . Keep this reference for an administrator to locate your
                  inquiry.
                </p>
                <button
                  type="button"
                  className="button secondary"
                  onClick={() => {
                    setSubmitted(false)
                    setTicketNumber("")
                  }}
                  style={{ marginTop: "0.5rem" }}
                >
                  Send Another Message
                </button>
              </div>
            ) : (
              <form
                onSubmit={handleSubmit}
                style={{
                  display: "flex",
                  flexDirection: "column",
                  gap: "1.25rem",
                }}
              >
                {error && <div className="notice warning">{error}</div>}
                <label>
                  Your Name
                  <input
                    name="name"
                    required
                    placeholder="Alex Morgan"
                    maxLength={100}
                  />
                </label>
                <label>
                  Work Email
                  <input
                    name="email"
                    type="email"
                    required
                    placeholder="name@company.com"
                    maxLength={120}
                  />
                </label>
                <label>
                  Topic
                  <select
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    style={{
                      width: "100%",
                      padding: "0.6rem 0.75rem",
                      borderRadius: "var(--radius)",
                      border: "1px solid var(--border)",
                      background: "var(--background)",
                      color: "var(--foreground)",
                    }}
                  >
                    <option value="support">
                      Technical Support & Configuration
                    </option>
                    <option value="smtp">Email delivery & notifications</option>
                    <option value="bug">
                      Bug Report / Defect Investigation
                    </option>
                    <option value="security">
                      Security & Access Boundaries
                    </option>
                    <option value="general">General Enterprise Inquiry</option>
                  </select>
                </label>
                <label>
                  Message
                  <textarea
                    name="message"
                    required
                    rows={4}
                    placeholder="Describe your question or issue in detail..."
                    maxLength={2000}
                    style={{
                      width: "100%",
                      padding: "0.75rem",
                      borderRadius: "var(--radius)",
                      border: "1px solid var(--border)",
                      background: "var(--background)",
                      color: "var(--foreground)",
                      fontFamily: "inherit",
                    }}
                  />
                </label>
                <button
                  type="submit"
                  className="button wide"
                  disabled={busy}
                  style={{
                    display: "inline-flex",
                    justifyContent: "center",
                    alignItems: "center",
                    gap: "0.5rem",
                  }}
                >
                  <Send size={16} />{" "}
                  {busy ? "Submitting Inquiry..." : "Submit Inquiry"}
                </button>
              </form>
            )}
          </div>

          <div
            style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}
          >
            <div className="card" style={{ padding: "1.75rem" }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "0.75rem",
                  marginBottom: "0.5rem",
                }}
              >
                <Mail size={20} color="var(--primary)" />
                <h3 style={{ margin: 0 }}>Support inquiries</h3>
              </div>
              <p
                style={{ color: "var(--muted-foreground)", fontSize: "0.9rem" }}
              >
                Use the inquiry form on this page for product and configuration
                questions.
              </p>
              <span
                className="mono"
                style={{ color: "var(--muted-foreground)" }}
              >
                Private inquiry records
              </span>
            </div>

            <div className="card" style={{ padding: "1.75rem" }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "0.75rem",
                  marginBottom: "0.5rem",
                }}
              >
                <Building2 size={20} color="var(--primary)" />
                <h3 style={{ margin: 0 }}>Workspace Administration</h3>
              </div>
              <p
                style={{ color: "var(--muted-foreground)", fontSize: "0.9rem" }}
              >
                Questions regarding organization membership, tester role
                assignments, or project access keys are managed directly by your
                workspace administrator.
              </p>
            </div>

            <div className="card" style={{ padding: "1.75rem" }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "0.75rem",
                  marginBottom: "0.5rem",
                }}
              >
                <ShieldCheck size={20} color="var(--primary)" />
                <h3 style={{ margin: 0 }}>Documentation & Guides</h3>
              </div>
              <p
                style={{ color: "var(--muted-foreground)", fontSize: "0.9rem" }}
              >
                Read the repository setup, architecture, security, and testing
                notes.
              </p>
              <a
                href="/docs"
                className="text-link"
                style={{ marginTop: "0.5rem", display: "inline-block" }}
              >
                Open Documentation &rarr;
              </a>
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </>
  )
}

export function GetStartedPage() {
  return (
    <>
      <PublicHeader />
      <main className="container info-page" id="main">
        <span className="eyebrow">AcceptIQ / Onboarding</span>
        <h1>Get Started with AcceptIQ</h1>
        <p className="intro">
          Choose how you want to access AcceptIQ. Create a new organization
          workspace, sign in to an existing account, or accept an invitation.
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
            gap: "1.5rem",
            marginTop: "2rem",
          }}
        >
          <div
            className="card"
            style={{
              padding: "2rem",
              display: "flex",
              flexDirection: "column",
              gap: "1rem",
            }}
          >
            <div
              style={{
                width: 44,
                height: 44,
                borderRadius: "var(--radius)",
                background: "rgba(99, 102, 241, 0.1)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: "var(--primary)",
              }}
            >
              <Building2 size={24} />
            </div>
            <h3>Create a New Workspace</h3>
            <p
              style={{
                color: "var(--muted-foreground)",
                fontSize: "0.9rem",
                flexGrow: 1,
              }}
            >
              Register an organization, set up projects, and coordinate business
              acceptance testing. Available controls depend on deployment
              configuration.
            </p>
            <a className="button wide" href="/signup">
              Create Workspace
            </a>
          </div>

          <div
            className="card"
            style={{
              padding: "2rem",
              display: "flex",
              flexDirection: "column",
              gap: "1rem",
            }}
          >
            <div
              style={{
                width: 44,
                height: 44,
                borderRadius: "var(--radius)",
                background: "rgba(16, 185, 129, 0.1)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: "#10b981",
              }}
            >
              <LogIn size={24} />
            </div>
            <h3>Sign In to Your Workspace</h3>
            <p
              style={{
                color: "var(--muted-foreground)",
                fontSize: "0.9rem",
                flexGrow: 1,
              }}
            >
              Already registered or confirmed your email? Sign in with your work
              email and password to access your active releases, queue, and
              evidence.
            </p>
            <a className="button secondary wide" href="/login">
              Sign In
            </a>
          </div>

          <div
            className="card"
            style={{
              padding: "2rem",
              display: "flex",
              flexDirection: "column",
              gap: "1rem",
            }}
          >
            <div
              style={{
                width: 44,
                height: 44,
                borderRadius: "var(--radius)",
                background: "rgba(245, 158, 11, 0.1)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: "#f59e0b",
              }}
            >
              <Users size={24} />
            </div>
            <h3>Join via Team Invitation</h3>
            <p
              style={{
                color: "var(--muted-foreground)",
                fontSize: "0.9rem",
                flexGrow: 1,
              }}
            >
              If you received an invitation email from your administrator, open
              the link in your email to set your password and join your project
              team.
            </p>
            <a className="button secondary wide" href="/contact">
              Need Help Joining?
            </a>
          </div>
        </div>

        <div className="info-sections" style={{ marginTop: "3rem" }}>
          <section>
            <h2>AcceptIQ Architecture & Cloud Delivery</h2>
            <p>
              AcceptIQ can be deployed with PostgreSQL and an external identity
              provider. Review deployment notes and verify configured
              authentication, database, and storage controls before production
              use.
            </p>
          </section>
        </div>

        <div className="hero-actions" style={{ marginTop: "2rem" }}>
          <a className="button" href="/signup">
            Create Workspace
          </a>
          <a className="button secondary" href="/">
            Back to Home
          </a>
        </div>
      </main>
      <Footer />
    </>
  )
}

const content: Record<
  string,
  { title: string; intro: string; sections: [string, string][] }
> = {
  "/product": {
    title: "A Shared View of Business Acceptance",
    intro:
      "AcceptIQ connects business requirements, human testers, technical evidence, and the final release decision into one accountable workflow.",
    sections: [
      [
        "1. Requirement Intelligence & Traceability",
        "Ingest multi-format BRDs (PDF, DOCX, Markdown, Text). Extract clear acceptance criteria, eliminate ambiguity, and maintain full bidirectional traceability to every test scenario.",
      ],
      [
        "2. Human-Led Staging Verification",
        "Keep testing in human hands. Business users manually exercise staging environments, document observations in plain business terms, and capture genuine interaction sessions.",
      ],
      [
        "3. Multi-Level Evidence Engine",
        "Move beyond subjective attestations. AcceptIQ categorizes proof across four strict assurance levels: L1 (attestation), L2 (reviewed artifacts), L3 (consented rrweb session recordings), and L4 (HMAC-SHA256 signed backend events).",
      ],
      [
        "4. Accountable Business Owner Sign-Off",
        "The release gate evaluates verification rules, test completion, and open defects. Authorized business owners make explicit sign-off decisions with an auditable report and digest.",
      ],
    ],
  },
  "/how-it-works": {
    title: "A Deliberate Path to Release Approval",
    intro:
      "Every release represents an explicit business decision. The AcceptIQ workflow keeps business judgment front and center while technical proof remains transparent.",
    sections: [
      [
        "Step 1: Ingest & Review the Requirement",
        "Upload a BRD document. A Business Analyst reviews extracted criteria (e.g. AC-01 through AC-13) and locks an approved requirement version.",
      ],
      [
        "Step 2: Register Staging Build & Publish Checklist",
        "A signed deployment event or authorized manual registration binds a release cycle to a specific build hash and the approved requirement version.",
      ],
      [
        "Step 3: Test, Observe, and Capture Evidence",
        "Business testers receive assignments in their workspace. They launch the staging application (e.g. ShopFlow), grant recording consent, and execute test cases.",
      ],
      [
        "Step 4: Automated Verification & Defect Tracking",
        "AcceptIQ evaluates recorded browser mutations and signed backend outcomes against deterministic verification rules. Any discrepancies are logged as tracked issues in the built-in Jira-compatible tracker.",
      ],
      [
        "Step 5: Readiness Gate Evaluation & Owner Sign-Off",
        "The readiness gate automatically evaluates all criteria. If defects exist or criteria are unverified, release approval is strictly blocked. When all requirements pass, the Business Owner authorizes release with an audit certificate.",
      ],
    ],
  },
  "/security": {
    title: "Security, Trust, and Verification Boundaries",
    intro:
      "AcceptIQ includes application authorization and security controls that must be reviewed alongside each deployment's infrastructure configuration.",
    sections: [
      [
        "Authentication",
        "The application validates configured identity tokens and applies role checks. Operators must verify provider settings, cookie behavior, and deployment secrets in their environment.",
      ],
      [
        "Database Authorization",
        "Application routes enforce workspace and role authorization. Database row-level security and direct database API exposure depend on deployment configuration and require operator verification.",
      ],
      [
        "Object Storage",
        "Uploaded documents and evidence use configured storage. Operators must confirm private access, tenant scoping, lifecycle, and backup settings for their provider.",
      ],
      [
        "Evidence & Audit",
        "Configured backend outcome events may use HMAC-SHA256 verification. Reports include digests for integrity checks; a digest does not make the underlying database or report immutable.",
      ],
    ],
  },
  "/docs": {
    title: "AcceptIQ Documentation & Field Guide",
    intro:
      "Everything you need to configure your workspace, connect staging targets, and coordinate business acceptance testing.",
    sections: [
      [
        "Getting Started",
        "Create your workspace at /signup. As an Organization Administrator, configure your team, create your first project, and set authorized staging origins.",
      ],
      [
        "Connecting Staging Applications",
        "Configure your staging target (such as ShopFlow on port 4173) with an AcceptIQ Backend Signing Secret. Staging applications emit authenticated HMAC-SHA256 outcome events upon checkout or order completion.",
      ],
      [
        "Testing & Evidence Capture",
        "Business testers access their assigned queue at /app/my-tests. Consented rrweb recording captures DOM mutations with sensitive input masking (passwords and payment data redacted).",
      ],
      [
        "Readiness Gates & Sign-Off",
        "Configure required criteria and minimum assurance levels. Releases cannot be approved while unresolved defects or unverified criteria remain.",
      ],
      [
        "API Reference & Integration",
        "AcceptIQ provides a complete RESTful API. Inspect the OpenAPI schema directly at /api/v1/openapi.json.",
      ],
    ],
  },
  "/privacy": {
    title: "Privacy Policy",
    intro:
      "Draft notice: this project is not yet accompanied by a reviewed production privacy policy. Verify deployment practices and obtain legal review before collecting personal data.",
    sections: [
      [
        "Information We Collect",
        "We store account email addresses, hashed passwords, organization memberships, project settings, requirement documents, and user-consented session recordings.",
      ],
      [
        "Data Isolation & Multi-Tenancy",
        "The application applies workspace authorization checks. Isolation also depends on database, storage, and deployment configuration; independent security review is still needed.",
      ],
      [
        "Session Recording Privacy",
        "The AcceptIQ evidence recorder scrubs sensitive inputs: passwords, credit card numbers, and designated private fields are masked client-side before recording data is stored.",
      ],
      [
        "Data Retention & Deletion",
        "Retention, backups, and complete deletion workflows have not been established as a production service. Operators must document and implement these controls before launch.",
      ],
    ],
  },
  "/terms": {
    title: "Terms of Service",
    intro:
      "Draft terms only. Obtain legal review and publish service-specific terms before offering AcceptIQ to customers.",
    sections: [
      [
        "Permitted Use",
        "AcceptIQ is designed for software delivery coordination, user acceptance testing, and release governance. You agree to use the service in compliance with all applicable laws.",
      ],
      [
        "Human Responsibility & Decision-Making",
        "AcceptIQ provides technical evidence and deterministic readiness evaluation to assist business decision-makers. Final release authorization remains an accountable human judgment.",
      ],
      [
        "Service Availability",
        "Availability, support, backup, and service-level commitments depend on the operator and are not defined here.",
      ],
    ],
  },
  "/forbidden": {
    title: "Access Restricted",
    intro:
      "You do not have the required permissions to perform this workspace action.",
    sections: [
      [
        "Role-Based Access Control",
        "AcceptIQ enforces role boundaries: Organization Administrator, Project Manager, Business Analyst, Business Tester, Business Owner, and Observer.",
      ],
      [
        "Requesting Access",
        "Contact your workspace administrator to update your project role assignments.",
      ],
    ],
  },
}

export function InformationPage({ path }: { path: string }) {
  if (path === "/demo") return <DemoPage />
  if (path === "/contact") return <ContactPage />
  if (path === "/get-started") return <GetStartedPage />

  const page = content[path]
  return (
    <>
      <PublicHeader />
      <main className="container info-page" id="main">
        <span className="eyebrow">
          AcceptIQ / {path.slice(1).replaceAll("-", " ")}
        </span>
        <h1>{page?.title || "Page Not Found"}</h1>
        <p className="intro">
          {page?.intro ||
            "The requested page could not be found. Please return to the homepage."}
        </p>
        <div className="info-sections">
          {page?.sections.map(([title, text]) => (
            <section key={title}>
              <h2>{title}</h2>
              <p>{text}</p>
            </section>
          ))}
        </div>
        <div className="hero-actions" style={{ marginTop: "2rem" }}>
          <a className="button" href="/signup">
            Create Workspace
          </a>
          <a className="button secondary" href="/login">
            Sign In
          </a>
          <a className="button secondary" href="/">
            Back to Home
          </a>
          {path === "/docs" && (
            <a
              className="button secondary"
              href="/api/v1/openapi.json"
              target="_blank"
              rel="noopener noreferrer"
            >
              OpenAPI Schema
            </a>
          )}
        </div>
      </main>
      <Footer />
    </>
  )
}
