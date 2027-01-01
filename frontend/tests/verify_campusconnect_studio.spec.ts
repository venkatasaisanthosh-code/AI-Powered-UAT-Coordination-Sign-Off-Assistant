import { test, expect } from "@playwright/test";
import fs from "fs";

test("CampusConnect Requirement Studio displays 10 genuine portal criteria", async ({ context, page }) => {
  const sessionToken = process.env.CAMPUSCONNECT_SESSION_TOKEN || "00UPLozIAZG2ICwV7SryWBFZqydT5VhhT9ZYEsqwbQ8VPQEHuYPYIIB0_COL3Qiw";
  
  if (!fs.existsSync("reports")) {
    fs.mkdirSync("reports", { recursive: true });
  }

  // Set Owais's authenticated session cookie directly
  await context.addCookies([
    {
      name: "acceptiq_session",
      value: sessionToken,
      domain: "127.0.0.1",
      path: "/",
      httpOnly: false,
      secure: false,
      sameSite: "Lax"
    }
  ]);

  // 1. Navigate directly to CampusConnect Requirement Studio
  await page.goto("http://127.0.0.1:8000/app/projects/f686ba97-ac45-42b7-b48e-794a316f1e37/requirements");
  await page.waitForSelector(".requirement-studio", { timeout: 15000 });

  // 3. Verify Document metadata
  await expect(page.locator(".doc-metadata-panel")).toContainText("CampusConnect_BRD_v1.0.md");
  await expect(page.locator(".doc-tags")).toContainText("SHA: 778884093d5b");

  // 4. Verify Coverage metrics
  const coverageMetrics = page.locator(".coverage-metrics");
  await expect(coverageMetrics).toContainText("10"); // total criteria
  await expect(coverageMetrics).toContainText("8");  // mandatory count

  // 5. Verify the 10 university portal criteria keys are displayed
  const criteriaList = page.locator(".criteria-list");
  await expect(criteriaList).toContainText("BR-01");
  await expect(criteriaList).toContainText("Student authentication");
  await expect(criteriaList).toContainText("BR-02");
  await expect(criteriaList).toContainText("Student data isolation");
  await expect(criteriaList).toContainText("BR-03");
  await expect(criteriaList).toContainText("Attendance calculation");
  await expect(criteriaList).toContainText("BR-04");
  await expect(criteriaList).toContainText("Attendance eligibility");
  await expect(criteriaList).toContainText("BR-05");
  await expect(criteriaList).toContainText("Course registration");
  await expect(criteriaList).toContainText("BR-06");
  await expect(criteriaList).toContainText("Fee payment integrity");
  await expect(criteriaList).toContainText("BR-07");
  await expect(criteriaList).toContainText("Academic result publication");
  await expect(criteriaList).toContainText("BR-08");
  await expect(criteriaList).toContainText("Attendance editing permissions");
  await expect(criteriaList).toContainText("BR-09");
  await expect(criteriaList).toContainText("Attendance report export");
  await expect(criteriaList).toContainText("BR-10");
  await expect(criteriaList).toContainText("Notification preferences");

  // 6. Strictly verify NO ShopFlow criteria exist
  await expect(criteriaList).not.toContainText("SAVE10");
  await expect(criteriaList).not.toContainText("Free Delivery Threshold");
  await expect(criteriaList).not.toContainText("Product Catalog and Accurate Pricing");

  // 7. Save desktop verification screenshot
  await page.screenshot({ path: "reports/campusconnect_requirement_studio_desktop.png", fullPage: true });

  // 8. Mobile viewport verification
  await page.setViewportSize({ width: 375, height: 812 });
  await page.screenshot({ path: "reports/campusconnect_requirement_studio_mobile.png", fullPage: true });
});
