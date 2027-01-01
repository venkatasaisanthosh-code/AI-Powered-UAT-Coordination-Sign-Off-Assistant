import fs from "node:fs"
import path from "node:path"
import { test } from "@playwright/test"

const DEMO_PASSWORD =
  process.env.DEMO_USER_PASSWORD || process.env.TEST_PASSWORD
if (!DEMO_PASSWORD) {
  throw new Error(
    "DEMO_USER_PASSWORD or TEST_PASSWORD must be configured in environment",
  )
}

test.describe("AcceptIQ Comprehensive UI Visual Inspection Suite", () => {
  const baseURL = "http://127.0.0.1:8000"
  const shopflowURL = "http://127.0.0.1:4173"
  let projectId = ""
  let releaseV1Id = ""
  let releaseV2Id = ""
  let sessionId = ""

  const outputDir = path.resolve(process.cwd(), "docs/screenshots/audit")
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true })
  }

  test("captures complete visual inspection suite across desktop & mobile, dark & light", async ({
    browser,
  }) => {
    test.setTimeout(180000)

    const viewports = [
      { name: "desktop", width: 1440, height: 900 },
      { name: "mobile", width: 390, height: 844 },
    ]

    for (const vp of viewports) {
      console.log(
        `\n============================================================`,
      )
      console.log(
        `Inspecting Viewport: ${vp.name.toUpperCase()} (${vp.width}x${vp.height})`,
      )
      console.log(
        `============================================================`,
      )

      const context = await browser.newContext({
        viewport: { width: vp.width, height: vp.height },
      })
      const page = await context.newPage()

      // 1. Public Homepage
      await page.goto(`${baseURL}/`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_01_public_home.png`,
      })

      // 2. Login Screen
      await page.goto(`${baseURL}/login`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({ path: `${outputDir}/${vp.name}_02_login.png` })

      // 3. Onboarding / Get Started
      await page.goto(`${baseURL}/get-started`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_03_onboarding.png`,
      })

      // 4. Authenticate as Admin
      await page.goto(`${baseURL}/login`)
      await page.fill('input[type="email"]', "admin.demo@acceptiq.internal")
      await page.fill('input[type="password"]', DEMO_PASSWORD)
      await page.click('button:has-text("Sign in")')
      await page.waitForURL(/\/app/)

      // 5. App Overview Dashboard
      await page.goto(`${baseURL}/app`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_04_app_overview.png`,
      })

      // 6. Projects Directory
      await page.goto(`${baseURL}/app/projects`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({ path: `${outputDir}/${vp.name}_05_projects.png` })

      const projectCard = page.locator('.project-card:has-text("SHOP")').first()
      const projectHref = await projectCard.getAttribute("href")
      projectId = projectHref?.split("/").pop() || projectId

      const relResp = await page.request.get(
        `${baseURL}/api/v1/projects/${projectId}/releases`,
      )
      const releases = await relResp.json()
      const relV1 =
        releases.find((r: any) => r.build_id === "v1.0.0") || releases[1]
      const relV2 =
        releases.find((r: any) => r.build_id === "v2.0.0") || releases[0]
      releaseV1Id = relV1?.id || releaseV1Id
      releaseV2Id = relV2?.id || releaseV2Id

      const assignResp = await page.request.get(
        `${baseURL}/api/v1/releases/${releaseV1Id}/assignments`,
      )
      const assigns = await assignResp.json()
      const assign = assigns[0]
      const sessResp = await page.request.get(
        `${baseURL}/api/v1/assignments/${assign.id}/sessions`,
      )
      const sessions = await sessResp.json()
      sessionId = sessions[0]?.id || sessionId

      // 7. Project Detail / Release Index
      await page.goto(`${baseURL}/app/projects/${projectId}`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_06_project_detail.png`,
      })

      // 8. Requirement Studio
      await page.goto(`${baseURL}/app/projects/${projectId}/requirements`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_07_requirement_studio.png`,
      })

      // 9. Release Command Center (Build v1.0.0 with defect)
      await page.goto(`${baseURL}/app/releases/${releaseV1Id}`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_08_command_center_v1.png`,
      })

      // 10. Release Command Center (Build v2.0.0 approved)
      await page.goto(`${baseURL}/app/releases/${releaseV2Id}`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_09_command_center_v2.png`,
      })

      // 11. Tester Workspace (Admin view)
      await page.goto(`${baseURL}/app/my-tests`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_10_tester_workspace.png`,
      })

      // 11b. Tester Workspace as Devon Vance (Assigned Tester view)
      const testerContext = await browser.newContext({
        viewport: { width: vp.width, height: vp.height },
      })
      const testerPage = await testerContext.newPage()
      await testerPage.goto(`${baseURL}/login`)
      await testerPage.fill(
        'input[type="email"]',
        "tester.demo@acceptiq.internal",
      )
      await testerPage.fill('input[type="password"]', DEMO_PASSWORD)
      await testerPage.click('button:has-text("Sign in")')
      await testerPage.waitForURL(/\/app/)
      await testerPage.goto(`${baseURL}/app/my-tests`)
      await testerPage.waitForLoadState("networkidle")
      await testerPage.screenshot({
        path: `${outputDir}/${vp.name}_10_tester_workspace_devon.png`,
      })
      await testerContext.close()

      // 12. Evidence Inspector (with rrweb session playback)
      await page.goto(`${baseURL}/app/evidence/${sessionId}`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_11_evidence_inspector.png`,
      })

      // 13. Jira Issue Center
      await page.goto(`${baseURL}/app/releases/${releaseV1Id}/issues`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_12_jira_issue_center.png`,
      })

      // 14. Sign-Off Center (Approved state)
      await page.goto(`${baseURL}/app/releases/${releaseV2Id}/sign-off`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_13_signoff_center.png`,
      })

      // 15. Audit / Activity Center
      await page.goto(`${baseURL}/app/activity`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_14_audit_center.png`,
      })

      // 16. Settings - Team
      await page.goto(`${baseURL}/app/settings/team`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_15_settings_team.png`,
      })

      // 17. Settings - Integrations
      await page.goto(`${baseURL}/app/settings/integrations`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_16_settings_integrations.png`,
      })

      // 18. Settings - Policies
      await page.goto(`${baseURL}/app/settings/policies`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_17_settings_policies.png`,
      })

      // 19. Settings - Profile
      await page.goto(`${baseURL}/app/settings/profile`)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_18_settings_profile.png`,
      })

      // 20. ShopFlow Staging Application
      await page.goto(shopflowURL)
      await page.waitForLoadState("networkidle")
      await page.screenshot({
        path: `${outputDir}/${vp.name}_19_shopflow_staging.png`,
      })

      // Dark Mode captures for Desktop
      if (vp.name === "desktop") {
        // Toggle dark mode via localStorage and document class
        await page.evaluate(() => {
          localStorage.setItem("vite-ui-theme", "dark")
          document.documentElement.classList.add("dark")
        })

        await page.goto(`${baseURL}/`)
        await page.evaluate(() =>
          document.documentElement.classList.add("dark"),
        )
        await page.waitForLoadState("networkidle")
        await page.screenshot({
          path: `${outputDir}/desktop_01_public_home_dark.png`,
        })

        await page.goto(`${baseURL}/app/releases/${releaseV1Id}`)
        await page.evaluate(() =>
          document.documentElement.classList.add("dark"),
        )
        await page.waitForLoadState("networkidle")
        await page.screenshot({
          path: `${outputDir}/desktop_08_command_center_v1_dark.png`,
        })

        await page.goto(`${baseURL}/app/evidence/${sessionId}`)
        await page.evaluate(() =>
          document.documentElement.classList.add("dark"),
        )
        await page.waitForLoadState("networkidle")
        await page.screenshot({
          path: `${outputDir}/desktop_11_evidence_inspector_dark.png`,
        })

        await page.goto(`${baseURL}/app/releases/${releaseV2Id}/sign-off`)
        await page.evaluate(() =>
          document.documentElement.classList.add("dark"),
        )
        await page.waitForLoadState("networkidle")
        await page.screenshot({
          path: `${outputDir}/desktop_13_signoff_center_dark.png`,
        })
      }

      console.log(`  -> Successfully captured all screens for ${vp.name}!`)
      await context.close()
    }
  })
})
