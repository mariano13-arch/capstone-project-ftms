import { expect, test } from "@playwright/test";

const adminEmail =
  process.env.FTMS_DEV_ADMIN_EMAIL ?? "admin@example.com";
const adminPassword = process.env.FTMS_DEV_ADMIN_PASSWORD;

test("administrator can log in, restore identity, and log out", async ({
  page,
}) => {
  test.skip(!adminPassword, "FTMS_DEV_ADMIN_PASSWORD is required.");

  await page.goto("/");
  await expect(
    page.getByRole("heading", {
      name: "Fleet & Transportation Management System",
    }),
  ).toBeVisible();

  await page.getByLabel("Email address", { exact: true }).fill(adminEmail);
  await page.getByLabel("Password", { exact: true }).fill(adminPassword ?? "");
  await page.getByRole("button", { name: "Sign In" }).click();

  await expect(
    page.getByRole("heading", { name: "Development Super Admin" }),
  ).toBeVisible();
  await expect(page.getByText("super_admin")).toBeVisible();

  await page.reload();
  await expect(
    page.getByRole("heading", { name: "Development Super Admin" }),
  ).toBeVisible();

  await page.getByRole("button", { name: "Logout" }).click();
  await expect(
    page.getByRole("heading", {
      name: "Fleet & Transportation Management System",
    }),
  ).toBeVisible();
});
