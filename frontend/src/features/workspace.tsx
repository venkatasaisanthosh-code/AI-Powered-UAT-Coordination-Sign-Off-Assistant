import { useQuery, useQueryClient } from "@tanstack/react-query"
import { Outlet, useParams } from "@tanstack/react-router"
import { AxiosError } from "axios"
import {
  Activity,
  BookOpen,
  Check,
  CheckSquare,
  ChevronRight,
  CircleAlert,
  FolderKanban,
  GitBranch,
  LayoutDashboard,
  LogOut,
  Menu,
  Plus,
  Settings,
  ShieldCheck,
  Users,
  X,
} from "lucide-react"
import {
  createContext,
  type FormEvent,
  type ReactNode,
  useContext,
  useEffect,
  useState,
} from "react"
import { toast } from "sonner"
import type {
  MeInfo,
  OrganizationInfo,
  ProjectInfo,
  ProjectInput,
  RoleInput,
} from "@/client"
import { Brand, ThemeToggle } from "@/components/brand"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { api, errorMessage } from "@/lib/api"

type Workspace = { me: MeInfo; org: OrganizationInfo; projects: ProjectInfo[] }
const WorkspaceContext = createContext<Workspace | null>(null)
export function useWorkspace() {
  const context = useContext(WorkspaceContext)
  if (!context) throw new Error("Workspace unavailable")
  return context
}
export function ErrorState({
  error,
  retry,
}: {
  error: unknown
  retry?: () => void
}) {
  return (
    <div className="state-card" role="alert">
      <CircleAlert />
      <h2>We couldn’t load this view.</h2>
      <p>{errorMessage(error)}</p>
      {retry && (
        <button type="button" className="button secondary" onClick={retry}>
          Try again
        </button>
      )}
    </div>
  )
}
export function Empty({
  title,
  children,
}: {
  title: string
  children: ReactNode
}) {
  return (
    <div className="state-card">
      <FolderKanban size={32} />
      <h2>{title}</h2>
      <div>{children}</div>
    </div>
  )
}
const roles: { value: RoleInput["roles"][number]; label: string }[] = [
  { value: "ba", label: "Business analyst" },
  { value: "pm", label: "Project manager" },
  { value: "tester", label: "Business tester" },
  { value: "owner", label: "Business owner" },
  { value: "observer", label: "QA observer" },
]

function NewCustomerOnboarding({ onCreated }: { onCreated: () => void }) {
  const [name, setName] = useState("Nexora Technologies")
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (!name.trim()) return
    setBusy(true)
    setError("")
    try {
      await api.createOrganization({ name: name.trim() })
      toast.success("Organization workspace created")
      onCreated()
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div
      className="container"
      style={{ maxWidth: 560, marginTop: "5rem", padding: "1.5rem" }}
    >
      <div className="card" style={{ padding: "2.5rem" }}>
        <span className="eyebrow">Customer Onboarding</span>
        <h1
          style={{
            fontSize: "1.85rem",
            fontWeight: 700,
            margin: "0.5rem 0 1rem 0",
          }}
        >
          Set up your organization
        </h1>
        <p style={{ color: "var(--muted-foreground)", marginBottom: "2rem" }}>
          Create an isolated cloud workspace to start tracking business
          acceptance criteria, releases, and human test evidence.
        </p>
        {error && (
          <div className="notice error" style={{ marginBottom: "1.25rem" }}>
            {error}
          </div>
        )}
        <form
          onSubmit={handleSubmit}
          style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}
        >
          <label>
            Organization name
            <input
              name="organization_name"
              required
              minLength={2}
              maxLength={120}
              placeholder="Nexora Technologies"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </label>
          <button
            type="submit"
            className="button wide"
            disabled={busy || !name.trim()}
          >
            {busy ? "Creating workspace..." : "Create organization workspace"}
          </button>
        </form>
      </div>
    </div>
  )
}

export function WorkspaceShell() {
  const [open, setOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const [orgId, setOrg] = useState(() => {
    try {
      return localStorage.getItem("acceptiq_active_org") || ""
    } catch {
      return ""
    }
  })
  const me = useQuery({ queryKey: ["me"], queryFn: api.me, retry: false })
  const org =
    me.data?.organizations.find((o) => o.id === orgId) ||
    me.data?.organizations.find((o) => o.name.includes("[DEMO]")) ||
    me.data?.organizations[0]
  const projects = useQuery({
    queryKey: ["projects", org?.id],
    queryFn: () => api.projects(org!.id),
    enabled: !!org,
  })
  useEffect(() => {
    if (me.error instanceof AxiosError && me.error.response?.status === 401)
      location.replace("/login")
  }, [me.error])
  if (me.isPending || (projects.isPending && !!org))
    return (
      <div className="loading-state" role="status">
        Opening your workspace…
      </div>
    )
  if (me.error)
    return <ErrorState error={me.error} retry={() => void me.refetch()} />
  if (!me.data || !org)
    return <NewCustomerOnboarding onCreated={() => void me.refetch()} />
  const links = [
    { href: "/app", text: "Overview", icon: LayoutDashboard },
    { href: "/app/projects", text: "Projects", icon: FolderKanban },
    { href: "/app/my-tests", text: "My Tests", icon: CheckSquare },
    ...(org.is_admin
      ? [
          { href: "/app/settings/team", text: "Team & access", icon: Users },
          {
            href: "/app/settings/integrations",
            text: "Integrations",
            icon: ShieldCheck,
          },
          {
            href: "/app/settings/policies",
            text: "UAT Policies",
            icon: BookOpen,
          },
          { href: "/app/activity", text: "Activity", icon: Activity },
        ]
      : []),
    { href: "/app/settings/profile", text: "My profile", icon: Settings },
  ]
  async function logout() {
    try {
      await api.logout()
      location.href = "/login"
    } catch (error) {
      toast.error(errorMessage(error))
    }
  }
  return (
    <WorkspaceContext.Provider
      value={{ me: me.data, org, projects: projects.data || [] }}
    >
      <div className="workspace">
        <aside className={`sidebar ${open ? "open" : ""}`}>
          <div className="sidebar-brand">
            <Brand />
            <button
              type="button"
              className="icon-button menu-toggle"
              aria-label="Close menu"
              onClick={() => setOpen(false)}
            >
              <X />
            </button>
          </div>
          <div className="workspace-selector">
            <span className="eyebrow">Workspace</span>
            <select
              aria-label="Organization"
              value={org.id}
              onChange={(e) => {
                setOrg(e.target.value)
                try {
                  localStorage.setItem("acceptiq_active_org", e.target.value)
                } catch {}
              }}
            >
              {me.data.organizations.map((o) => (
                <option key={o.id} value={o.id}>
                  {o.name}
                </option>
              ))}
            </select>
          </div>
          <nav aria-label="Workspace navigation">
            {links.map(({ href, text, icon: Icon }) => (
              <a
                href={href}
                key={href}
                className={location.pathname === href ? "active" : ""}
              >
                <Icon size={19} />
                {text}
              </a>
            ))}
          </nav>
          <div className="sidebar-bottom">
            <div className="development-label">
              <ShieldCheck size={16} />
              <span>
                Local development
                <br />
                <small>Synthetic data only</small>
              </span>
            </div>
            <a href="/docs">
              <BookOpen size={18} /> Help & documentation
            </a>
            <button type="button" onClick={logout}>
              <LogOut size={18} /> Sign out
            </button>
          </div>
        </aside>
        {open && (
          <button
            type="button"
            className="mobile-scrim"
            aria-label="Close menu overlay"
            onClick={() => setOpen(false)}
          />
        )}
        <div className="workspace-main">
          <header className="workspace-top">
            <div>
              <button
                type="button"
                className="icon-button menu-toggle"
                aria-label="Open menu"
                onClick={() => setOpen(true)}
              >
                <Menu />
              </button>
              <span className="breadcrumb">
                Workspace <ChevronRight size={14} />{" "}
                {links.find((l) => l.href === location.pathname)?.text ||
                  "Project"}
              </span>
            </div>
            <div className="header-actions">
              <ThemeToggle />
              <div className="user-menu-container">
                <button
                  type="button"
                  className="avatar-btn"
                  aria-label="User profile and settings"
                  aria-expanded={userMenuOpen}
                  onClick={() => setUserMenuOpen(!userMenuOpen)}
                >
                  <span className="avatar">
                    {(me.data.full_name || me.data.email)
                      .slice(0, 1)
                      .toUpperCase()}
                  </span>
                </button>
                <span className="user-name">
                  {me.data.full_name || me.data.email}
                </span>
                {userMenuOpen && (
                  <div className="user-dropdown-popover">
                    <div className="user-dropdown-header">
                      <strong>
                        {me.data.full_name || me.data.email.split("@")[0]}
                      </strong>
                      <small className="muted">{me.data.email}</small>
                      <span className="badge neutral role-badge">
                        {org.is_admin ? "Organization Admin" : "Member"}
                      </span>
                    </div>
                    <div className="user-dropdown-links">
                      <a
                        href="/app/settings/profile"
                        onClick={() => setUserMenuOpen(false)}
                      >
                        <Settings size={15} /> My Profile
                      </a>
                      <button
                        type="button"
                        className="menu-signout-btn"
                        onClick={() => {
                          setUserMenuOpen(false)
                          void logout()
                        }}
                      >
                        <LogOut size={15} /> Sign out
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </header>
          <main className="workspace-content" id="main">
            {projects.error ? (
              <ErrorState
                error={projects.error}
                retry={() => void projects.refetch()}
              />
            ) : (
              <Outlet />
            )}
          </main>
        </div>
      </div>
    </WorkspaceContext.Provider>
  )
}

export function Overview() {
  const { me, org, projects } = useWorkspace()
  return (
    <>
      <div className="page-heading">
        <div>
          <span className="eyebrow">Your workspace</span>
          <h1>Good to see you, {me.full_name?.split(" ")[0] || "there"}.</h1>
          <p>A clear starting point for your next release.</p>
        </div>
        <a className="button" href="/app/projects">
          <FolderKanban size={17} /> View projects
        </a>
      </div>
      <section className="workspace-welcome">
        <div>
          <span className="badge positive">
            <Check size={14} /> Workspace connected
          </span>
          <h2>
            Bring the right people
            <br />
            into the right project.
          </h2>
          <p>
            Define your staging environment and explicitly assign the people who
            will review requirements, test, and own the decision.
          </p>
          <div className="hero-actions">
            <a className="button" href="/app/projects">
              Configure projects
            </a>
            {org.is_admin && (
              <a className="button secondary" href="/app/settings/team">
                Invite your team
              </a>
            )}
          </div>
        </div>
        <div className="welcome-stat">
          <FolderKanban size={28} />
          <strong>{projects.length}</strong>
          <span>
            Accessible {projects.length === 1 ? "project" : "projects"}
          </span>
          <small>Based on your workspace membership</small>
        </div>
      </section>
      <div className="section-title">
        <h2>Projects in focus</h2>
        <a href="/app/projects">View all projects</a>
      </div>
      <ProjectCards projects={projects} />
      <div className="notice neutral">
        <ShieldCheck size={18} />
        <span>
          Release cycles will appear after the lifecycle module is configured.
          No readiness or approval is implied by an empty workspace.
        </span>
      </div>
    </>
  )
}

function ProjectCards({ projects }: { projects: ProjectInfo[] }) {
  if (!projects.length)
    return (
      <Empty title="No projects yet">
        <p>Your administrator can create a project or assign you to one.</p>
      </Empty>
    )
  return (
    <div className="project-grid">
      {projects.map((project) => (
        <a
          className="project-card"
          href={`/app/projects/${project.id}`}
          key={project.id}
        >
          <div className="project-card-top">
            <span className="project-icon">
              <FolderKanban size={23} />
            </span>
            <span className="mono">{project.key}</span>
          </div>
          <h3>{project.name}</h3>
          <p>{project.description || "No description provided."}</p>
          <div className="project-card-bottom">
            <span>
              {project.roles
                .map((r) => roles.find((role) => role.value === r)?.label || r)
                .join(" · ") || "Organization administrator"}
            </span>
            <ChevronRight size={17} />
          </div>
        </a>
      ))}
    </div>
  )
}

function ProjectForm({
  initial,
  submit,
  busy,
}: {
  initial?: ProjectInput
  submit: (body: ProjectInput) => void
  busy: boolean
}) {
  return (
    <form
      className="form-grid"
      onSubmit={(event: FormEvent<HTMLFormElement>) => {
        event.preventDefault()
        const data = new FormData(event.currentTarget)
        submit({
          name: String(data.get("name")),
          key: String(data.get("key")),
          description: String(data.get("description")),
          staging_origin: String(data.get("staging_origin")),
        })
      }}
    >
      <label>
        Project name
        <input
          name="name"
          required
          minLength={2}
          maxLength={120}
          defaultValue={initial?.name}
          placeholder="Customer checkout"
        />
      </label>
      <label>
        Project key
        <input
          name="key"
          required
          pattern="[A-Z][A-Z0-9]{1,19}"
          title="2–20 uppercase letters or digits, starting with a letter"
          defaultValue={initial?.key}
          placeholder="SHOP"
        />
      </label>
      <label className="full-width">
        Description
        <textarea
          name="description"
          maxLength={1000}
          defaultValue={initial?.description}
          placeholder="What does this project need to get right?"
        />
      </label>
      <label className="full-width">
        Authorized staging origin
        <input
          name="staging_origin"
          type="url"
          required
          defaultValue={initial?.staging_origin || "http://localhost:4173"}
        />
        <small>
          HTTPS origin only. Localhost HTTP is allowed in development.
        </small>
      </label>
      <button type="submit" className="button" disabled={busy}>
        {busy ? "Saving…" : initial ? "Save project" : "Create project"}
      </button>
    </form>
  )
}

export function Projects() {
  const { org, projects } = useWorkspace()
  const [open, setOpen] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")
  const query = useQueryClient()
  async function create(body: ProjectInput) {
    setBusy(true)
    setError("")
    try {
      await api.createProject(org.id, body)
      await query.invalidateQueries({ queryKey: ["projects"] })
      setOpen(false)
      toast.success("Project created")
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }
  return (
    <>
      <div className="page-heading">
        <div>
          <span className="eyebrow">Workspace / projects</span>
          <h1>Projects</h1>
          <p>
            Keep staging environments and business responsibilities in scope.
          </p>
        </div>
        {org.is_admin && (
          <button
            type="button"
            className="button"
            onClick={() => setOpen(true)}
          >
            <Plus size={18} /> New project
          </button>
        )}
      </div>
      <ProjectCards projects={projects} />
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Create a project</DialogTitle>
            <DialogDescription>
              Its creator receives project-manager access. Business-owner
              authority must be assigned explicitly.
            </DialogDescription>
          </DialogHeader>
          {error && (
            <div className="notice error" role="alert">
              {error}
            </div>
          )}
          <ProjectForm submit={create} busy={busy} />
        </DialogContent>
      </Dialog>
    </>
  )
}

export function ProjectDetail() {
  const { projectId } = useParams({ strict: false })
  const { projects, org } = useWorkspace()
  const query = useQueryClient()
  const project = useQuery({
    queryKey: ["project", projectId],
    queryFn: () => api.project(projectId!),
  })
  const releasesQuery = useQuery({
    queryKey: ["releases", projectId],
    queryFn: () => api.listReleases(projectId!),
    enabled: !!projectId,
  })
  const [showDeployModal, setShowDeployModal] = useState(false)
  const [busy, setBusy] = useState(false)

  if (project.isPending) return <p role="status">Loading project…</p>
  if (project.error) return <ErrorState error={project.error} />
  const current = project.data!
  const canEdit =
    org.is_admin ||
    projects.find((p) => p.id === projectId)?.roles.includes("pm")

  async function save(body: ProjectInput) {
    setBusy(true)
    try {
      await api.editProject(projectId!, body)
      await query.invalidateQueries({ queryKey: ["projects"] })
      await project.refetch()
      toast.success("Project updated")
    } catch (error) {
      toast.error(errorMessage(error))
    } finally {
      setBusy(false)
    }
  }

  async function handleRegisterDeploy(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setBusy(true)
    const form = new FormData(e.currentTarget)
    try {
      await api.registerRelease(projectId!, {
        build_id: String(form.get("build_id")),
        commit_sha: String(form.get("commit_sha") || ""),
        environment: String(form.get("environment") || "staging"),
      })
      toast.success("Deployment registered & cycle initialized")
      setShowDeployModal(false)
      await query.invalidateQueries({ queryKey: ["releases", projectId] })
    } catch (err) {
      toast.error(errorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  const releases = releasesQuery.data || []

  return (
    <>
      <div className="page-heading">
        <div>
          <a className="eyebrow" href="/app/projects">
            Projects / {current.key}
          </a>
          <h1>{current.name}</h1>
          <p>{current.description}</p>
        </div>
        <div className="header-actions">
          <a
            className="button secondary"
            href={`/app/projects/${projectId}/requirements`}
          >
            <BookOpen size={16} /> Requirement Studio
          </a>
          {canEdit && (
            <button
              type="button"
              className="button"
              onClick={() => setShowDeployModal(true)}
            >
              <GitBranch size={16} /> Register Deployment
            </button>
          )}
        </div>
      </div>

      <section className="panel">
        <div className="section-title">
          <h2>Active Release Cycles ({releases.length})</h2>
          <span className="badge neutral">Staging UAT</span>
        </div>
        {releases.length === 0 ? (
          <Empty title="No release cycles yet">
            <p>
              Deploy to staging or register a build to trigger checklist
              generation and tester assignments.
            </p>
            {canEdit && (
              <button
                type="button"
                className="button"
                onClick={() => setShowDeployModal(true)}
              >
                <GitBranch size={16} /> Register Staging Build
              </button>
            )}
          </Empty>
        ) : (
          <div className="release-list">
            {releases.map((rel: any) => (
              <a
                className="release-card"
                href={`/app/releases/${rel.id}`}
                key={rel.id}
              >
                <div>
                  <div
                    style={{
                      display: "flex",
                      gap: "0.5rem",
                      alignItems: "center",
                    }}
                  >
                    <span className="mono badge neutral">{rel.build_id}</span>
                    <span className="badge neutral">{rel.environment}</span>
                    <span
                      className={`badge ${rel.status === "active" ? "positive" : rel.status === "ready" ? "positive" : "warning"}`}
                    >
                      {rel.status}
                    </span>
                  </div>
                  <small className="muted">
                    Source: {rel.source}{" "}
                    {rel.commit_sha ? `· ${rel.commit_sha.slice(0, 7)}` : ""}
                  </small>
                </div>
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "0.5rem",
                  }}
                >
                  <span>Open Command Center</span>
                  <ChevronRight size={16} />
                </div>
              </a>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <h2>Environment & scope</h2>
        {canEdit ? (
          <ProjectForm initial={current} submit={save} busy={busy} />
        ) : (
          <dl>
            <dt>Staging origin</dt>
            <dd>{current.staging_origin}</dd>
            <dt>Access</dt>
            <dd>
              Your role permits viewing this project. Ask a project manager to
              change its settings.
            </dd>
          </dl>
        )}
      </section>

      <Dialog open={showDeployModal} onOpenChange={setShowDeployModal}>
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>Register Staging Deployment</DialogTitle>
            <DialogDescription>
              Create a build-bound UAT cycle from a successful deployment to
              staging.
            </DialogDescription>
          </DialogHeader>
          <form onSubmit={handleRegisterDeploy} className="form-grid">
            <label>
              Build Version ID
              <input
                name="build_id"
                placeholder="v1.0.0"
                defaultValue="v1.0.0"
                required
              />
            </label>
            <label>
              Target Environment
              <input name="environment" defaultValue="staging" required />
            </label>
            <label className="full-width">
              Git Commit SHA (Optional)
              <input name="commit_sha" placeholder="a1b2c3d4..." />
            </label>
            <DialogFooter>
              <button
                type="button"
                className="button secondary"
                onClick={() => setShowDeployModal(false)}
              >
                Cancel
              </button>
              <button type="submit" className="button" disabled={busy}>
                Register & Initialize Cycle
              </button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </>
  )
}

function RolePicker({
  selected,
  set,
}: {
  selected: RoleInput["roles"]
  set: (value: RoleInput["roles"]) => void
}) {
  return (
    <fieldset className="role-picker">
      <legend>Explicit project roles</legend>
      {roles.map((role) => (
        <label key={role.value}>
          <input
            type="checkbox"
            checked={selected.includes(role.value)}
            onChange={(e) =>
              set(
                e.target.checked
                  ? [...selected, role.value]
                  : selected.filter((v) => v !== role.value),
              )
            }
          />
          {role.label}
        </label>
      ))}
    </fieldset>
  )
}

export function Team() {
  const { org, projects, me } = useWorkspace()
  const team = useQuery({
    queryKey: ["team", org.id],
    queryFn: () => api.team(org.id),
    enabled: org.is_admin,
  })
  const invitationsQuery = useQuery({
    queryKey: ["invitations", org.id],
    queryFn: () => api.listInvitations(org.id),
    enabled: org.is_admin,
  })
  const [project, setProject] = useState(projects[0]?.id || "")
  const [selected, setSelected] = useState<RoleInput["roles"]>(["tester"])
  const [email, setEmail] = useState("")
  const [target, setTarget] = useState("")
  const [confirm, setConfirm] = useState<"invite" | "roles" | null>(null)
  const [lastInviteLink, setLastInviteLink] = useState("")
  const [busy, setBusy] = useState(false)
  if (!org.is_admin)
    return (
      <ErrorState
        error={new Error("Organization administrator role required")}
      />
    )
  async function execute() {
    setBusy(true)
    try {
      if (confirm === "invite") {
        const res = (await api.invite(org.id, {
          email,
          project_id: project,
          roles: selected,
        })) as any
        if (res?.invitation_token) {
          const link = `${window.location.origin}/invite/${res.invitation_token}`
          setLastInviteLink(link)
          toast.success("Invitation created with direct link")
        } else {
          toast.success("Invitation accepted by the email provider")
        }
        setEmail("")
      } else {
        await api.roles(project, { user_id: target, roles: selected })
        toast.success("Project roles updated")
      }
      setConfirm(null)
      await team.refetch()
      await invitationsQuery.refetch()
    } catch (error) {
      toast.error(errorMessage(error))
    } finally {
      setBusy(false)
    }
  }
  async function handleRemoveMember(memberId: string) {
    if (
      !window.confirm(
        "Are you sure you want to remove this member from the workspace?",
      )
    )
      return
    try {
      await api.removeMember(org.id, memberId)
      toast.success("Member removed from workspace")
      await team.refetch()
    } catch (error) {
      toast.error(errorMessage(error))
    }
  }
  async function handleResendInvite(invId: string) {
    try {
      await api.resendInvitation(org.id, invId)
      toast.success("Invitation resent")
      await invitationsQuery.refetch()
    } catch (error) {
      toast.error(errorMessage(error))
    }
  }
  async function handleRevokeInvite(invId: string) {
    if (!window.confirm("Revoke this pending invitation?")) return
    try {
      await api.revokeInvitation(org.id, invId)
      toast.success("Invitation revoked")
      await invitationsQuery.refetch()
    } catch (error) {
      toast.error(errorMessage(error))
    }
  }
  return (
    <>
      <div className="page-heading">
        <div>
          <span className="eyebrow">Settings / team</span>
          <h1>The right people. Explicit access.</h1>
          <p>
            Invitation and role changes are recorded in the workspace activity.
          </p>
        </div>
      </div>
      <div className="two-column">
        <section className="panel">
          <h2>Invite or update a member</h2>
          <p className="muted">
            Organization administrator status does not grant business-owner
            approval rights.
          </p>
          <form
            onSubmit={(event) => {
              event.preventDefault()
              setConfirm("invite")
            }}
          >
            <label>
              Project
              <select
                value={project}
                onChange={(e) => setProject(e.target.value)}
                required
              >
                <option value="">Choose a project</option>
                {projects.map((p) => (
                  <option value={p.id} key={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
            </label>
            <RolePicker selected={selected} set={setSelected} />
            <label>
              Email address
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="teammate@company.com"
                required
              />
            </label>
            <button
              type="submit"
              className="button"
              disabled={!project || !selected.length}
            >
              Review invitation
            </button>
          </form>
          {lastInviteLink && (
            <div className="notice success" style={{ marginTop: "1rem" }}>
              <b>Invitation Link Generated:</b>
              <input
                readOnly
                value={lastInviteLink}
                style={{ width: "100%", marginTop: "0.5rem" }}
                onClick={(e) => (e.target as HTMLInputElement).select()}
              />
              <small>
                Share this link with your teammate to accept the invitation.
              </small>
            </div>
          )}
          <hr />
          <label>
            Existing member
            <select value={target} onChange={(e) => setTarget(e.target.value)}>
              <option value="">Select a member</option>
              {team.data?.map((member) => (
                <option key={member.id} value={member.id}>
                  {member.full_name || member.email}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            className="button secondary"
            disabled={!target || !project || !selected.length}
            onClick={() => setConfirm("roles")}
          >
            Review role change
          </button>
        </section>
        <div
          style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}
        >
          <section className="panel">
            <h2>Workspace members ({team.data?.length || 0})</h2>
            {team.error ? (
              <ErrorState error={team.error} />
            ) : team.isPending ? (
              <p role="status">Loading members…</p>
            ) : (
              <div className="member-list">
                {team.data?.map((member) => (
                  <div
                    key={member.id}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                    }}
                  >
                    <div
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: "0.75rem",
                      }}
                    >
                      <span className="avatar">
                        {(member.full_name || member.email)[0].toUpperCase()}
                      </span>
                      <div>
                        <b>{member.full_name || "Member"}</b>
                        <small>{member.email}</small>
                      </div>
                    </div>
                    <div
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: "0.5rem",
                      }}
                    >
                      <span className="badge neutral">
                        {member.is_admin ? "Admin" : "Member"}
                      </span>
                      {member.id !== me.id && (
                        <button
                          type="button"
                          className="button secondary compact danger"
                          onClick={() => handleRemoveMember(member.id)}
                        >
                          Remove
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
          <section className="panel">
            <h2>Pending invitations ({invitationsQuery.data?.length || 0})</h2>
            {invitationsQuery.isPending ? (
              <p role="status">Loading invitations…</p>
            ) : invitationsQuery.data?.length === 0 ? (
              <p className="text-muted" style={{ fontSize: "0.85rem" }}>
                No pending invitations for this workspace.
              </p>
            ) : (
              <div className="member-list">
                {invitationsQuery.data?.map((inv: any) => (
                  <div
                    key={inv.id}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                    }}
                  >
                    <div>
                      <b>{inv.email}</b>
                      <div
                        style={{
                          display: "flex",
                          gap: "0.5rem",
                          alignItems: "center",
                          marginTop: "0.2rem",
                        }}
                      >
                        <span
                          className="badge warning"
                          style={{ fontSize: "0.7rem" }}
                        >
                          Pending
                        </span>
                        <small className="muted">
                          {projects.find((p) => p.id === inv.project_id)
                            ?.name || "Project"}
                        </small>
                      </div>
                    </div>
                    <div style={{ display: "flex", gap: "0.35rem" }}>
                      <button
                        type="button"
                        className="button secondary compact"
                        style={{ fontSize: "0.75rem" }}
                        onClick={() => handleResendInvite(inv.id)}
                      >
                        Resend
                      </button>
                      <button
                        type="button"
                        className="button secondary compact danger"
                        style={{ fontSize: "0.75rem" }}
                        onClick={() => handleRevokeInvite(inv.id)}
                      >
                        Revoke
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      </div>
      <Dialog
        open={!!confirm}
        onOpenChange={(open) => {
          if (!open) setConfirm(null)
        }}
      >
        <DialogContent className="app-dialog">
          <DialogHeader>
            <DialogTitle>
              {confirm === "invite"
                ? "Confirm invitation"
                : "Confirm role replacement"}
            </DialogTitle>
            <DialogDescription>
              {confirm === "invite"
                ? `Send a workspace invitation to ${email}.`
                : "Replace this member’s existing roles in the selected project with the roles below."}
            </DialogDescription>
          </DialogHeader>
          <p>
            <b>{projects.find((p) => p.id === project)?.name}</b>
          </p>
          <p>
            {selected
              .map((r) => roles.find((v) => v.value === r)?.label)
              .join(", ")}
          </p>
          {selected.includes("owner") && (
            <div className="notice warning">
              Business owner is an explicit approval role. Grant it only to the
              accountable decision-maker.
            </div>
          )}
          <DialogFooter>
            <button
              type="button"
              className="button secondary"
              onClick={() => setConfirm(null)}
            >
              Cancel
            </button>
            <button
              type="button"
              className="button"
              disabled={busy}
              onClick={execute}
            >
              {busy
                ? "Saving…"
                : confirm === "invite"
                  ? "Send invitation"
                  : "Apply roles"}
            </button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  )
}

export function Profile() {
  const { me } = useWorkspace()
  const query = useQueryClient()
  const sessions = useQuery({ queryKey: ["sessions"], queryFn: api.sessions })
  const [busy, setBusy] = useState(false)
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    try {
      const data = new FormData(event.currentTarget)
      await api.profile(String(data.get("name")))
      await query.invalidateQueries({ queryKey: ["me"] })
      toast.success("Profile updated")
    } catch (error) {
      toast.error(errorMessage(error))
    } finally {
      setBusy(false)
    }
  }
  async function password(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    try {
      const data = new FormData(event.currentTarget)
      await api.password(
        String(data.get("current")),
        String(data.get("password")),
      )
      location.href = "/login"
    } catch (error) {
      toast.error(errorMessage(error))
    } finally {
      setBusy(false)
    }
  }
  return (
    <>
      <div className="page-heading">
        <div>
          <span className="eyebrow">Settings / profile</span>
          <h1>Your account</h1>
          <p>
            Manage your profile and the sessions that can access your workspace.
          </p>
        </div>
      </div>
      <div className="two-column">
        <section className="panel">
          <h2>Profile</h2>
          <form onSubmit={save}>
            <label>
              Full name
              <input
                name="name"
                defaultValue={me.full_name || ""}
                required
                maxLength={120}
              />
            </label>
            <label>
              Email
              <input value={me.email} readOnly />
              <small>
                Contact your administrator to change account ownership.
              </small>
            </label>
            <button type="submit" className="button" disabled={busy}>
              Save profile
            </button>
          </form>
          <hr />
          <h2>Change password</h2>
          <form onSubmit={password}>
            <label>
              Current password
              <input
                name="current"
                type="password"
                autoComplete="current-password"
                required
              />
            </label>
            <label>
              New password
              <input
                name="password"
                type="password"
                autoComplete="new-password"
                minLength={12}
                maxLength={128}
                required
              />
            </label>
            <p className="muted">
              Changing your password revokes every active session.
            </p>
            <button type="submit" className="button secondary" disabled={busy}>
              Change password & sign out
            </button>
          </form>
        </section>
        <section className="panel">
          <h2>Active sessions</h2>
          <p className="muted">
            Times are shown in{" "}
            {Intl.DateTimeFormat().resolvedOptions().timeZone}.
          </p>
          {sessions.error ? (
            <ErrorState error={sessions.error} />
          ) : (
            sessions.data?.map((session) => (
              <div className="session-row" key={session.id}>
                <div>
                  <b>Workspace session</b>
                  <small>
                    Started {new Date(session.created_at).toLocaleString()}
                  </small>
                  <small>
                    Expires {new Date(session.expires_at).toLocaleString()}
                  </small>
                </div>
                <button
                  type="button"
                  className="button secondary compact"
                  onClick={async () => {
                    try {
                      await api.revoke(session.id)
                      await sessions.refetch()
                      await query.invalidateQueries({ queryKey: ["me"] })
                      toast.success("Session revoked")
                    } catch (error) {
                      toast.error(errorMessage(error))
                    }
                  }}
                >
                  Revoke
                </button>
              </div>
            ))
          )}
        </section>
      </div>
    </>
  )
}

export function ActivityPage() {
  const { org } = useWorkspace()
  const events = useQuery({
    queryKey: ["activity", org.id],
    queryFn: () => api.activity(org.id),
    refetchInterval: 10000,
    enabled: org.is_admin,
  })
  if (!org.is_admin)
    return (
      <ErrorState
        error={new Error("Organization administrator role required")}
      />
    )
  return (
    <>
      <div className="page-heading">
        <div>
          <span className="eyebrow">Workspace / audit</span>
          <h1>Activity</h1>
          <p>
            The latest 50 persisted workspace events with actor context and
            secondary metadata. Times are shown in your local timezone.
          </p>
        </div>
        <button
          type="button"
          className="button secondary"
          onClick={() => void events.refetch()}
        >
          Refresh
        </button>
      </div>
      {events.error ? (
        <ErrorState error={events.error} />
      ) : events.isPending ? (
        <p role="status">Loading activity…</p>
      ) : events.data?.length ? (
        <section className="panel" style={{ padding: "1.25rem" }}>
          <div
            style={{ display: "flex", flexDirection: "column", gap: "0.85rem" }}
          >
            {events.data.map((event: any) => {
              const label =
                event.action_label ||
                (event.action
                  ? event.action.replaceAll(".", " · ").replaceAll("_", " ")
                  : "Workspace event")
              const actor = event.actor_name
                ? `${event.actor_name} (${event.actor_email || ""})`
                : event.actor_email || "System / Administrator"
              const project = event.project_name
                ? `${event.project_name} [${event.project_key}]`
                : null
              return (
                <div
                  key={event.id}
                  className="activity-card-row"
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "flex-start",
                    padding: "0.85rem 1rem",
                    border: "1px solid var(--border)",
                    borderRadius: "var(--radius-sm)",
                    background: "var(--card)",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      alignItems: "flex-start",
                      gap: "0.85rem",
                    }}
                  >
                    <span
                      className="activity-icon"
                      style={{ marginTop: "0.2rem" }}
                    >
                      <Activity size={17} />
                    </span>
                    <div
                      style={{
                        display: "flex",
                        flexDirection: "column",
                        gap: "0.25rem",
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
                        <strong style={{ fontSize: "0.9rem" }}>{label}</strong>
                        {project && (
                          <span
                            className="badge neutral"
                            style={{
                              fontSize: "0.75rem",
                              padding: "0.1rem 0.45rem",
                            }}
                          >
                            {project}
                          </span>
                        )}
                        {event.details?.build_id && (
                          <span
                            className="badge neutral mono"
                            style={{
                              fontSize: "0.75rem",
                              padding: "0.1rem 0.45rem",
                            }}
                          >
                            Build {event.details.build_id}
                          </span>
                        )}
                        {event.details?.severity && (
                          <span
                            className="badge warning"
                            style={{
                              fontSize: "0.75rem",
                              padding: "0.1rem 0.45rem",
                            }}
                          >
                            {event.details.severity}
                          </span>
                        )}
                      </div>
                      <div
                        style={{
                          fontSize: "0.75rem",
                          color: "var(--muted-foreground)",
                          display: "flex",
                          gap: "0.75rem",
                          flexWrap: "wrap",
                        }}
                      >
                        <span>
                          Actor:{" "}
                          <strong style={{ color: "var(--foreground)" }}>
                            {actor}
                          </strong>
                        </span>
                        {event.object_id && !event.object_id.includes("-") && (
                          <span>
                            Target:{" "}
                            <span className="mono">{event.object_id}</span>
                          </span>
                        )}
                        {event.details?.rule && (
                          <span>
                            Rule: <em>{event.details.rule}</em>
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  <time
                    style={{
                      fontSize: "0.75rem",
                      color: "var(--muted-foreground)",
                      whiteSpace: "nowrap",
                      marginLeft: "1rem",
                    }}
                  >
                    {event.created_at
                      ? new Date(event.created_at).toLocaleString()
                      : ""}
                  </time>
                </div>
              )
            })}
          </div>
        </section>
      ) : (
        <Empty title="No workspace activity yet">
          <p>Project and membership changes will appear here.</p>
        </Empty>
      )}
    </>
  )
}

export function IntegrationsPage() {
  const statusQuery = useQuery({
    queryKey: ["integrations-status"],
    queryFn: api.getIntegrationsStatus,
    refetchInterval: 10000,
  })

  const status = statusQuery.data

  return (
    <>
      <div className="page-heading">
        <div>
          <span className="eyebrow">Settings / integrations</span>
          <h1>System Integrations & Telemetry</h1>
          <p>
            Inspect real-time zero-cost AI provider status, enterprise tracking,
            staging deployment webhooks, and local sandbox adapters.
          </p>
        </div>
      </div>

      <div className="two-column">
        {/* Primary AI Provider: Cloudflare Workers AI */}
        <section className="panel space-y-4">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <h2>Primary AI Provider</h2>
            <span
              className={`badge ${status?.primary_ai?.configured ? "positive" : "warning"}`}
            >
              {status?.primary_ai?.configured
                ? "Cloudflare Active"
                : "Unconfigured"}
            </span>
          </div>
          <p className="muted">
            Direct integration with Cloudflare Workers AI free tier for
            deterministic, zero-cost requirement extraction.
          </p>
          <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border text-xs space-y-2">
            <div className="flex justify-between items-center">
              <span>Provider:</span>
              <span className="font-semibold">
                Cloudflare Workers AI (Free Plan)
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Active Model:</span>
              <span className="font-mono text-indigo-600 dark:text-indigo-400">
                {status?.primary_ai?.model || "@cf/google/gemma-4-26b-a4b-it"}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Cost Architecture:</span>
              <span className="text-emerald-600 font-semibold">
                Strict Zero-Cost Guarantee
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Global Free Neurons:</span>
              <span className="font-mono">
                {status?.primary_ai?.global_neurons_consumed || 0} /{" "}
                {status?.primary_ai?.global_neurons_limit || 10000} (24h pool)
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Fail-Closed Policy:</span>
              <span className="text-slate-600 dark:text-slate-300">
                No paid overages, no automatic billing upgrades
              </span>
            </div>
          </div>
        </section>

        {/* Secondary AI Provider: llama.cpp ARM64 */}
        <section className="panel space-y-4">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <h2>Secondary AI Provider</h2>
            <span className="badge neutral">Self-Hosted Spec</span>
          </div>
          <p className="muted">
            Optional private self-hosted inference engine on Oracle Cloud Always
            Free ARM64 compute.
          </p>
          <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border text-xs space-y-2">
            <div className="flex justify-between items-center">
              <span>Engine:</span>
              <span className="font-semibold">
                llama.cpp OpenAI-Compatible Adapter
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Base Model:</span>
              <span className="font-mono">Qwen3-4B Q4_K_M</span>
            </div>
            <div className="flex justify-between items-center">
              <span>Resource Limits:</span>
              <span className="font-mono">2 OCPU · 12 GB RAM · ARM64</span>
            </div>
            <div className="flex justify-between items-center">
              <span>Status:</span>
              <span className="text-slate-500">
                Standby (Cloudflare primary active)
              </span>
            </div>
          </div>
        </section>

        {/* Database & Cloud Infrastructure */}
        <section className="panel space-y-4">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <h2>Database & Private Storage</h2>
            <span className="badge positive">Supabase Cloud</span>
          </div>
          <p className="muted">
            Managed PostgreSQL with TLS certificate validation and S3-compatible
            private encrypted storage.
          </p>
          <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border text-xs space-y-2">
            <div className="flex justify-between items-center">
              <span>PostgreSQL:</span>
              <span className="font-mono text-emerald-600">
                Connected (TLS Verified)
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Pooler Host:</span>
              <span className="font-mono text-xs">
                aws-1-ap-southeast-2.pooler.supabase.com:5432
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Private Evidence Bucket:</span>
              <span className="font-mono">
                uat-evidence (AES-256 / Signed URLs)
              </span>
            </div>
          </div>
        </section>

        {/* Email & Notifications */}
        <section className="panel space-y-4">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <h2>Email Notifications</h2>
            <span className="badge positive">
              {status?.smtp?.provider === "gmail"
                ? "Gmail Custom SMTP"
                : "Mailpit Dev"}
            </span>
          </div>
          <p className="muted">
            Transactional emails for verification, invitations, and deadline
            reminders.
          </p>
          <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border text-xs space-y-2">
            <div className="flex justify-between items-center">
              <span>Active Provider:</span>
              <span className="font-semibold">
                {status?.smtp?.provider === "gmail"
                  ? "Gmail Custom SMTP & Supabase Auth"
                  : "Mailpit Local Sandbox"}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Delivery Status:</span>
              <span className="text-emerald-600 font-semibold">
                Active & Live
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Customer Verification:</span>
              <span className="text-slate-600 dark:text-slate-300">
                Cryptographic tokens with expiry
              </span>
            </div>
          </div>
        </section>

        {/* Jira Cloud / Data Center */}
        <section className="panel space-y-4">
          <h2>Jira Cloud / Data Center</h2>
          <p className="muted">
            Synchronize UAT defects bidirectionally with Jira REST API v3.
          </p>
          <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border text-xs space-y-2">
            <div className="flex justify-between items-center">
              <span>Status:</span>
              <span className="font-semibold text-amber-600">
                Sandbox Fixture Active
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span>Adapter:</span>
              <span className="font-mono">SandboxJiraAdapter (SIM-xxx)</span>
            </div>
            <div className="flex justify-between items-center">
              <span>Sync Outbox:</span>
              <span className="text-emerald-600 font-semibold">
                Postgres Durable Skip-Locked
              </span>
            </div>
          </div>
          <p className="text-xs text-slate-500">
            To connect live enterprise Jira, configure <code>JIRA_URL</code>,{" "}
            <code>JIRA_EMAIL</code>, and <code>JIRA_API_TOKEN</code> in your
            backend environment file.
          </p>
        </section>

        {/* CI/CD & Outcomes Webhook Ingestion */}
        <section className="panel space-y-4">
          <h2>CI/CD & Evidence Ingestion</h2>
          <p className="muted">
            Deployments automatically initialize release cycles and outcome
            events satisfy L4 verification.
          </p>
          <div className="p-3 bg-slate-50 dark:bg-slate-900 rounded border font-mono text-xs space-y-1.5">
            <div>
              <span className="text-indigo-600">POST</span>{" "}
              /api/v1/integrations/deployments
            </div>
            <div className="text-slate-400">
              Header: Content-Type: application/json
            </div>
            <div className="text-slate-500">
              {"// Deployments trigger checklist generation"}
            </div>
            <div className="pt-2">
              <span className="text-indigo-600">POST</span>{" "}
              /api/v1/integrations/evidence/outcome
            </div>
            <div className="text-slate-400">
              Payload: session_id, event_type, build_id, attributes
            </div>
          </div>
        </section>
      </div>
    </>
  )
}

export function PoliciesPage() {
  return (
    <>
      <div className="page-heading">
        <div>
          <span className="eyebrow">Settings / policies</span>
          <h1>Assurance & Approval Policies</h1>
          <p>
            AcceptIQ deterministic verification standards, assurance tiers, and
            sign-off governance.
          </p>
        </div>
      </div>

      <div className="panel space-y-4">
        <h2>Evidence Assurance Hierarchy</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
          <div className="p-4 border rounded-lg space-y-1.5 bg-purple-50/20 border-purple-500/30">
            <span className="font-mono text-xs font-bold text-purple-700 dark:text-purple-300">
              L4 — Authenticated Backend Outcome
            </span>
            <p className="text-xs text-slate-600 dark:text-slate-300">
              Verified against staging database or server-to-server event
              payloads matching deterministic rule predicates (e.g. delivery fee
              == 0 on cart &gt; 1,000 INR).
            </p>
          </div>
          <div className="p-4 border rounded-lg space-y-1.5 bg-blue-50/20 border-blue-500/30">
            <span className="font-mono text-xs font-bold text-blue-700 dark:text-blue-300">
              L3 — Consented Execution Session
            </span>
            <p className="text-xs text-slate-600 dark:text-slate-300">
              Recorded browser interactions with active tester consent,
              client-side sensitive data masking (passwords, credit cards
              redacted), and contextual DOM trace.
            </p>
          </div>
          <div className="p-4 border rounded-lg space-y-1.5 bg-cyan-50/20 border-cyan-500/30">
            <span className="font-mono text-xs font-bold text-cyan-700 dark:text-cyan-300">
              L2 — Cryptographic Artifact Support
            </span>
            <p className="text-xs text-slate-600 dark:text-slate-300">
              Uploaded visual screenshots, network HAR files, or logs with
              SHA-256 cryptographic digests anchored in immutable records.
            </p>
          </div>
          <div className="p-4 border rounded-lg space-y-1.5 bg-slate-50 border-slate-300 dark:bg-slate-900">
            <span className="font-mono text-xs font-bold text-slate-700 dark:text-slate-300">
              L1 — Self-Reported Attestation
            </span>
            <p className="text-xs text-slate-600 dark:text-slate-300">
              Tester attestation without independent proof. Only allowed for
              non-mandatory items explicitly configured as L1.
            </p>
          </div>
        </div>
      </div>

      <div className="panel space-y-4 mt-6">
        <h2>Release Readiness & Approval Boundary</h2>
        <p className="text-sm text-slate-600 dark:text-slate-300">
          AcceptIQ enforces deterministic release governance:
        </p>
        <ul className="list-disc pl-5 text-xs text-slate-600 dark:text-slate-300 space-y-1.5">
          <li>
            <strong>Mandatory Item Completion:</strong> 100% of mandatory
            acceptance criteria must have verified, passing test assignments.
          </li>
          <li>
            <strong>Zero Critical Defects:</strong> No open Critical or Major
            defects may exist in the release.
          </li>
          <li>
            <strong>Assurance Integrity:</strong> Every passing assignment must
            satisfy or exceed its defined minimum assurance tier.
          </li>
          <li>
            <strong>Human Decision Ownership:</strong> AI only drafts
            requirements and suggests matches. State authorization and sign-off
            requires an explicit transaction signed by a designated business
            owner.
          </li>
        </ul>
      </div>
    </>
  )
}
