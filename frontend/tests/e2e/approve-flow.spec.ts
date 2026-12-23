import type { Page, Response } from '@playwright/test';
import { test, expect, login } from './fixtures';

async function recommend(page: Page) {
  await page.getByRole('navigation').getByRole('link', { name: 'Admission Queue' }).click();
  await expect(page).toHaveURL(/\/queue$/);
  await expect(page.getByRole('heading', { name: 'Patient Admission Queue' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Waiting (1)' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Admitted (0)' })).toBeVisible();
  const row = page.getByRole('row').filter({ hasText: 'TEST01' });
  await expect(row).toContainText('Jan');
  // Strict Mode can request multiple recommendations. Check the one shown to the user.
  const responses: Response[] = [];
  const record = (response: Response) => {
    if (new URL(response.url()).pathname === '/api/allocation/recommend') responses.push(response);
  };
  page.on('response', record);
  await row.getByRole('button', { name: 'Allocate Bed' }).click();
  await expect(page.getByRole('button', { name: 'Approve Allocation' })).toBeEnabled();
  page.off('response', record);
  await expect(page.getByText('Bed ICU01', { exact: true })).toBeVisible();
  const label = await page.getByText(/Recommendation #\d+/).innerText();
  const id = Number(label.match(/#(\d+)/)?.[1]);
  expect(id).toBeGreaterThan(0);
  const recommendations = await Promise.all(responses.map(response => response.json()));
  expect(recommendations).toContainEqual(expect.objectContaining({
    recommendation_id: id, recommended_bed_id: 'ICU01', status: 'RECOMMENDED',
  }));
  return id;
}

async function checkHospital(page: Page, admitted: boolean) {
  const metrics = page.waitForResponse('**/api/metrics');
  const beds = page.waitForResponse('**/api/beds');
  await page.goto('/command-centre');
  const count = Number(admitted);
  expect(await (await metrics).json()).toMatchObject({
    approved_allocations: count, patients_admitted: count, patients_waiting: 1 - count,
    beds_occupied: count, ventilators_in_use: count, ventilators_available: 1 - count,
  });
  expect((await (await beds).json()).beds).toEqual([expect.objectContaining({
    bed_id: 'ICU01', status: admitted ? 'OCCUPIED' : 'AVAILABLE', patient_id: admitted ? 'TEST01' : null,
  })]);
  const card = page.locator('.card-interactive').filter({ hasText: 'Allocations Made' });
  await expect(card.getByText(String(count), { exact: true })).toBeVisible();
}

test('protected dashboard requires login and shows the empty hospital', async ({ page, password }) => {
  await login(page, password);
  await expect(page).toHaveTitle(/CareGrid/);
  await expect(page.getByRole('heading', { name: 'Hospital Command Centre' })).toBeVisible();
  await expect(page.getByText('Bed Occupancy', { exact: true })).toBeVisible();
  await expect(page.getByText('Ventilator Fleet', { exact: true })).toBeVisible();
  const queue = page.locator('div.card-interactive').filter({ hasText: 'Admission Queue' });
  await expect(queue.getByText('1', { exact: true })).toBeVisible();
  await checkHospital(page, false);
});

test('approval persists one admission and both matching audit events', async ({ page, password }) => {
  await login(page, password);
  const id = await recommend(page);
  const pending = page.waitForResponse('**/api/allocation/approve');
  await page.getByRole('button', { name: 'Approve Allocation' }).click();
  const response = await pending;
  expect(response.request().postDataJSON()).toEqual({ recommendation_id: id });
  expect(await response.json()).toMatchObject({ status: 'APPROVED', patient_id: 'TEST01', bed_id: 'ICU01' });
  await page.reload();
  await expect(page.getByRole('button', { name: 'Admitted (1)' })).toBeVisible();
  await checkHospital(page, true);
  await page.goto('/audit');
  for (const action of ['ADMITTED', 'APPROVED']) {
    const event = page.getByRole('row').filter({ hasText: action });
    await expect(event).toContainText('TEST01');
    await expect(event).toContainText('ICU01');
    await expect(event).toContainText('Visit 1');
    await expect(event).toContainText('Actor 1');
    await expect(event).toContainText('Recommendation #' + id);
  }
});

test('rejection requires a reason and preserves queue and inventory', async ({ page, password }) => {
  await login(page, password);
  const id = await recommend(page);
  const reject = page.getByRole('button', { name: 'Reject Recommendation' });
  await expect(reject).toBeDisabled();
  const reason = 'Clinical review pending';
  await page.getByLabel('Rejection reason').fill(reason);
  const pending = page.waitForResponse('**/api/allocation/reject');
  await reject.click();
  expect(await (await pending).json()).toMatchObject({ status: 'REJECTED', recommendation_id: id, reason });
  await page.reload();
  await expect(page.getByRole('row').filter({ hasText: 'TEST01' })).toContainText('WAITING');
  await checkHospital(page, false);
  await page.goto('/audit');
  await expect(page.getByRole('row').filter({ hasText: 'REJECTED' })).toContainText('TEST01');
});


test('model status follows the executed recommendation and simulation', async ({ page, password }) => {
  await login(page, password);
  await recommend(page);
  await expect(page.getByLabel('Model use')).toHaveCount(0);
  await page.getByRole('button', { name: 'DQN Safe (RL)' }).click();
  await expect(page.getByLabel('Model use')).toContainText('fitted estimate');
  await page.goto('/surge');
  await page.getByRole('checkbox', { name: /Simulate adaptive/ }).check();
  await page.getByRole('button', { name: 'Execute Simulation Run' }).click();
  await expect(page.getByLabel('Model use')).toContainText('Surge agent trained');
  await expect(page.getByLabel('Model use')).toContainText('Bed policy used DQN');
  await page.getByRole('button', { name: 'Clear Results' }).click();
  await expect(page.getByLabel('Model use')).toHaveCount(0);
  await checkHospital(page, false);
});
