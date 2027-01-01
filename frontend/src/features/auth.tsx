import {
  CheckCircle2,
  Eye,
  EyeOff,
  Info,
  LockKeyhole,
  ShieldCheck,
} from "lucide-react"
import { type FormEvent, useState } from "react"
import { Brand, ThemeToggle } from "@/components/brand"
import { api, errorMessage } from "@/lib/api"
import { ReleasePreview } from "./public"

export function AuthPage({
  mode = "login",
}: {
  mode?: "login" | "signup" | "recovery" | "reset" | "invite"
}) {
  const [show, setShow] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")
  const [message, setMessage] = useState("")
  const [token] = useState(() => {
    const fromHash = new URLSearchParams(location.hash.slice(1)).get("token")
    if (fromHash) return fromHash
    const fromSearch = new URLSearchParams(location.search).get("token")
    if (fromSearch) return fromSearch
    if (location.pathname.startsWith("/invite/")) {
      const seg = location.pathname.split("/invite/")[1]
      if (seg) return decodeURIComponent(seg)
    }
    return ""
  })

  const title = {
    login: "Welcome back.",
    signup: "Create your workspace.",
    recovery: "Find your way back.",
    reset: "A fresh start.",
    invite: "Your team is waiting.",
  }[mode]

  const description = {
    login: "Sign in to your AcceptIQ workspace.",
    signup: "Start evaluating software delivery with verifiable evidence.",
    recovery: "Enter your workspace email to request a recovery link.",
    invite:
      "Create your password, or enter your existing account password to join.",
    reset: "Choose a strong password. Your existing sessions will be revoked.",
  }[mode]

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setError("")
    const form = new FormData(event.currentTarget)
    const email = String(form.get("email") || "")
    const password = String(form.get("password") || "")
    const full_name = String(form.get("full_name") || "")
    const organization_name = String(form.get("organization_name") || "")

    try {
      if (mode === "login") {
        await api.login({ email, password })
        location.href = "/app"
      } else if (mode === "signup") {
        const res = await api.signup({
          email,
          password,
          full_name,
          organization_name,
        })
        if (res.status === "email_confirmation_required") {
          setMessage(
            res.message || "Please check your email to confirm your account.",
          )
        } else {
          location.href = "/app"
        }
      } else if (mode === "recovery") {
        const result = await api.recovery(email)
        setMessage(String(result.message))
      } else {
        const body = { token, password, full_name }
        const result =
          mode === "reset" ? await api.reset(body) : await api.accept(body)
        setMessage(String(result.message))
        history.replaceState(null, "", location.pathname)
      }
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <aside className="auth-proof">
        <Brand />
        <div>
          <span className="eyebrow">The confidence behind the release</span>
          <h1>
            Every requirement.
            <br />
            Every result.
            <br />
            <em>One clear picture.</em>
          </h1>
          <ReleasePreview />
        </div>
        <p className="auth-proof-foot">
          <ShieldCheck size={20} /> Testing stays human. Approval stays
          accountable.
        </p>
      </aside>
      <main className="auth-main" id="main">
        <div className="auth-top">
          <a href="/">Back to home</a>
          <ThemeToggle />
        </div>
        <div className="auth-form">
          <span className="auth-lock">
            <LockKeyhole />
          </span>
          <h2>{title}</h2>
          <p>{description}</p>
          {message ? (
            <div
              className="auth-confirmation"
              style={{ textAlign: "center", padding: "1rem 0" }}
            >
              <div
                style={{
                  width: 52,
                  height: 52,
                  borderRadius: "50%",
                  background: "rgba(16, 185, 129, 0.12)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  margin: "0 auto 1.25rem",
                  color: "#10b981",
                }}
              >
                <CheckCircle2 size={32} />
              </div>
              <h3
                style={{
                  fontSize: "1.25rem",
                  fontWeight: 700,
                  marginBottom: "0.5rem",
                }}
              >
                Check your inbox
              </h3>
              <p
                style={{
                  color: "var(--foreground)",
                  fontSize: "0.95rem",
                  lineHeight: 1.5,
                  marginBottom: "1rem",
                }}
              >
                {message}
              </p>
              <div
                style={{
                  background: "var(--muted)",
                  borderRadius: "var(--radius)",
                  padding: "1rem",
                  textAlign: "left",
                  fontSize: "0.85rem",
                  color: "var(--muted-foreground)",
                  marginBottom: "1.5rem",
                  lineHeight: 1.5,
                }}
              >
                <strong
                  style={{
                    color: "var(--foreground)",
                    display: "block",
                    marginBottom: "0.35rem",
                  }}
                >
                  Important Email Notice:
                </strong>
                • On Supabase Cloud Free Tier, confirmation emails are
                dispatched from{" "}
                <span className="mono" style={{ color: "var(--foreground)" }}>
                  configured mail provider
                </span>
                . Please check your spam / junk / promotions folder if not seen
                within 1-2 minutes.
                <br />• For branded custom domain delivery without rate limits,
                configure Amazon SES SMTP in Supabase Dashboard (Project
                Settings &rarr; Authentication &rarr; SMTP Settings).
              </div>
              <a className="button wide" href="/login">
                Continue to Sign In
              </a>
              <button
                type="button"
                className="button secondary wide"
                onClick={() => setMessage("")}
                style={{ marginTop: "0.75rem" }}
              >
                Back to Registration
              </button>
            </div>
          ) : (
            <form onSubmit={submit}>
              {mode === "signup" && (
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "0.5rem",
                    fontSize: "0.8rem",
                    color: "var(--muted-foreground)",
                    background: "var(--muted)",
                    padding: "0.6rem 0.75rem",
                    borderRadius: "var(--radius)",
                    marginBottom: "1rem",
                  }}
                >
                  <Info
                    size={16}
                    color="var(--primary)"
                    style={{ flexShrink: 0 }}
                  />
                  <span>
                    AcceptIQ connects to Supabase Cloud Auth. Enter your real
                    email to receive an activation link.
                  </span>
                </div>
              )}
              {(mode === "signup" || mode === "invite") && (
                <label>
                  Full name
                  <input
                    name="full_name"
                    autoComplete="name"
                    placeholder="Alex Morgan"
                    required
                    maxLength={120}
                  />
                </label>
              )}
              {mode === "signup" && (
                <label>
                  Workspace name (optional)
                  <input
                    name="organization_name"
                    placeholder="Acme Corp"
                    maxLength={120}
                  />
                </label>
              )}
              {(mode === "login" ||
                mode === "signup" ||
                mode === "recovery") && (
                <label>
                  Email address
                  <input
                    name="email"
                    type="email"
                    autoComplete="email"
                    placeholder="you@company.com"
                    required
                  />
                </label>
              )}
              {mode !== "recovery" && (
                <label>
                  Password
                  <div className="password-field">
                    <input
                      name="password"
                      type={show ? "text" : "password"}
                      autoComplete={
                        mode === "login" ? "current-password" : "new-password"
                      }
                      minLength={mode === "login" ? 1 : 8}
                      maxLength={128}
                      required
                    />
                    <button
                      type="button"
                      aria-label={show ? "Hide password" : "Show password"}
                      onClick={() => setShow(!show)}
                    >
                      {show ? <EyeOff size={18} /> : <Eye size={18} />}
                    </button>
                  </div>
                </label>
              )}
              {error && (
                <div className="notice error" role="alert">
                  {error}
                </div>
              )}
              {(mode === "reset" || mode === "invite") && !token && (
                <div className="notice warning">
                  Open the complete link from your email to continue.
                </div>
              )}
              <button
                type="submit"
                className="button wide"
                disabled={
                  busy || ((mode === "reset" || mode === "invite") && !token)
                }
              >
                {busy
                  ? "Please wait…"
                  : mode === "login"
                    ? "Sign in"
                    : mode === "signup"
                      ? "Create workspace"
                      : mode === "recovery"
                        ? "Request recovery link"
                        : mode === "reset"
                          ? "Update password"
                          : "Accept invitation"}
              </button>
            </form>
          )}
          {mode === "login" && (
            <a className="auth-recovery" href="/forgot-password">
              Forgot your password?
            </a>
          )}
          <div className="auth-meta">
            {mode === "login" ? (
              <>
                New to AcceptIQ? <a href="/signup">Create a workspace</a>
              </>
            ) : mode === "signup" ? (
              <>
                Already registered? <a href="/login">Sign in</a>
              </>
            ) : (
              <a href="/login">Back to sign in</a>
            )}
          </div>
          <p className="fineprint">
            A private workspace for business acceptance.
            <br />
            <a href="/privacy">Privacy</a> · <a href="/terms">Terms</a>
          </p>
        </div>
      </main>
    </div>
  )
}
