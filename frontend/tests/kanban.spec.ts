import { expect, test, type Page } from "@playwright/test";

async function loginAsUser(page: Page) {
  await page.goto("/");
  await expect(page.getByTestId("login-form")).toBeVisible();
  await page.getByLabel(/username/i).fill("user");
  await page.getByLabel(/password/i).fill("password");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
}

test("requires login before showing the board", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByTestId("login-form")).toBeVisible();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(0);
});

test("rejects invalid credentials", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel(/username/i).fill("user");
  await page.getByLabel(/password/i).fill("wrong");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByText(/invalid username or password/i)).toBeVisible();
  await expect(page.getByTestId("login-form")).toBeVisible();
});

test("logs in and loads the kanban board", async ({ page }) => {
  await loginAsUser(page);
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
  await expect(page.getByText(/signed in as/i)).toBeVisible();
});

test("logs out and returns to login", async ({ page }) => {
  await loginAsUser(page);
  await page.getByRole("button", { name: /log out/i }).click();
  await expect(page.getByTestId("login-form")).toBeVisible();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(0);
});

test("adds a card to a column", async ({ page }) => {
  await loginAsUser(page);
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill("Playwright card");
  await firstColumn.getByPlaceholder("Details").fill("Added via e2e.");
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await expect(firstColumn.getByText("Playwright card")).toBeVisible();
});

test("edits a card", async ({ page }) => {
  await loginAsUser(page);
  const card = page.getByTestId("card-card-1");
  await card.getByRole("button", { name: /^edit /i }).click();
  await card.getByLabel("Card title").fill("Edited via e2e");
  await card.getByRole("button", { name: /^save$/i }).click();
  await expect(card.getByText("Edited via e2e")).toBeVisible();
});

test("persists card edits across refresh", async ({ page }) => {
  await loginAsUser(page);
  const card = page.getByTestId("card-card-1");
  await card.getByRole("button", { name: /^edit /i }).click();
  await card.getByLabel("Card title").fill("Persisted via e2e");
  await Promise.all([
    page.waitForResponse(
      (response) =>
        response.url().includes("/api/board") &&
        response.request().method() === "PUT" &&
        response.ok()
    ),
    card.getByRole("button", { name: /^save$/i }).click(),
  ]);
  await expect(card.getByText("Persisted via e2e")).toBeVisible();

  await page.reload();
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await expect(page.getByTestId("card-card-1").getByText("Persisted via e2e")).toBeVisible();
});

test("moves a card between columns", async ({ page }) => {
  await loginAsUser(page);
  const card = page.getByTestId("card-card-1");
  const targetColumn = page.getByTestId("column-col-review");
  const cardBox = await card.boundingBox();
  const columnBox = await targetColumn.boundingBox();
  if (!cardBox || !columnBox) {
    throw new Error("Unable to resolve drag coordinates.");
  }

  await page.mouse.move(
    cardBox.x + cardBox.width / 2,
    cardBox.y + cardBox.height / 2
  );
  await page.mouse.down();
  await page.mouse.move(
    columnBox.x + columnBox.width / 2,
    columnBox.y + 120,
    { steps: 12 }
  );
  await page.mouse.up();
  await expect(targetColumn.getByTestId("card-card-1")).toBeVisible();
});
