import { expect, test } from '@playwright/test';

test.describe('TalentMatch AI End-to-End Flow', () => {
  test('landing page loads and candidate can sign in without localStorage', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByText('Analyze resumes honestly.')).toBeVisible();

    await page.getByRole('link', { name: /Sign In to Workspace/i }).click();
    await page.getByRole('button', { name: 'Candidate' }).click();
    await page.getByRole('button', { name: /^Sign In$/i }).click();

    await expect(page).toHaveURL(/\/dashboard/);
    await expect(page.getByText(/Resume Score/i)).toBeVisible();

    // Confirm zero localStorage tokens/data are used
    const localStorageKeys = await page.evaluate(() => Object.keys(window.localStorage));
    expect(localStorageKeys).toEqual([]);
  });
});
