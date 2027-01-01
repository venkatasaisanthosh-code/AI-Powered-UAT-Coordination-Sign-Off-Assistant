import {
  createRootRoute,
  createRoute,
  createRouter,
  Outlet,
} from "@tanstack/react-router"
import { AuthPage } from "./features/auth"
import { EvidenceInspector } from "./features/evidence"
import { JiraIssueCenter } from "./features/issues"
import { Home, InformationPage } from "./features/public"
import { ReleaseCommandCenter, TesterWorkspace } from "./features/releases"
import { RequirementStudio } from "./features/requirements"
import { SignOffCenter } from "./features/signoff"
import {
  ActivityPage,
  IntegrationsPage,
  Overview,
  PoliciesPage,
  Profile,
  ProjectDetail,
  Projects,
  Team,
  WorkspaceShell,
} from "./features/workspace"

const root = createRootRoute({
  component: () => (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <Outlet />
    </>
  ),
  notFoundComponent: () => <InformationPage path="/not-found" />,
})
const home = createRoute({
  getParentRoute: () => root,
  path: "/",
  component: Home,
})
const info = [
  "product",
  "how-it-works",
  "security",
  "docs",
  "privacy",
  "terms",
  "contact",
  "get-started",
  "demo",
  "forbidden",
].map((path) =>
  createRoute({
    getParentRoute: () => root,
    path: `/${path}`,
    component: () => <InformationPage path={`/${path}`} />,
  }),
)
const login = createRoute({
  getParentRoute: () => root,
  path: "/login",
  component: () => <AuthPage mode="login" />,
})
const signup = createRoute({
  getParentRoute: () => root,
  path: "/signup",
  component: () => <AuthPage mode="signup" />,
})
const recovery = createRoute({
  getParentRoute: () => root,
  path: "/forgot-password",
  component: () => <AuthPage mode="recovery" />,
})
const reset = createRoute({
  getParentRoute: () => root,
  path: "/reset-password",
  component: () => <AuthPage mode="reset" />,
})
const invite = createRoute({
  getParentRoute: () => root,
  path: "/invite/$token",
  component: () => <AuthPage mode="invite" />,
})
const app = createRoute({
  getParentRoute: () => root,
  path: "/app",
  component: WorkspaceShell,
})
const overview = createRoute({
  getParentRoute: () => app,
  path: "/",
  component: Overview,
})
const projects = createRoute({
  getParentRoute: () => app,
  path: "/projects",
  component: Projects,
})
const project = createRoute({
  getParentRoute: () => app,
  path: "/projects/$projectId",
  component: ProjectDetail,
})
const projectRequirements = createRoute({
  getParentRoute: () => app,
  path: "/projects/$projectId/requirements",
  component: RequirementStudio,
})
const releaseCommand = createRoute({
  getParentRoute: () => app,
  path: "/releases/$releaseId",
  component: ReleaseCommandCenter,
})
const releaseIssues = createRoute({
  getParentRoute: () => app,
  path: "/releases/$releaseId/issues",
  component: JiraIssueCenter,
})
const releaseSignoff = createRoute({
  getParentRoute: () => app,
  path: "/releases/$releaseId/sign-off",
  component: SignOffCenter,
})
const myTests = createRoute({
  getParentRoute: () => app,
  path: "/my-tests",
  component: TesterWorkspace,
})
const evidenceSession = createRoute({
  getParentRoute: () => app,
  path: "/evidence/$sessionId",
  component: EvidenceInspector,
})
const team = createRoute({
  getParentRoute: () => app,
  path: "/settings/team",
  component: Team,
})
const integrations = createRoute({
  getParentRoute: () => app,
  path: "/settings/integrations",
  component: IntegrationsPage,
})
const policies = createRoute({
  getParentRoute: () => app,
  path: "/settings/policies",
  component: PoliciesPage,
})
const profile = createRoute({
  getParentRoute: () => app,
  path: "/settings/profile",
  component: Profile,
})
const activity = createRoute({
  getParentRoute: () => app,
  path: "/activity",
  component: ActivityPage,
})
export const router = createRouter({
  routeTree: root.addChildren([
    home,
    ...info,
    login,
    signup,
    recovery,
    reset,
    invite,
    app.addChildren([
      overview,
      projects,
      project,
      projectRequirements,
      releaseCommand,
      releaseIssues,
      releaseSignoff,
      myTests,
      evidenceSession,
      team,
      integrations,
      policies,
      profile,
      activity,
    ]),
  ]),
})
declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router
  }
}
