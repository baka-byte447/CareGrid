import { test, expect, login } from './fixtures';

test('queue recovers from a failed patients request on retry', async ({ page, password }) => {
  await login(page, password);
  const patients = '**/api/patients?include_eligibility=true';
  await page.route(patients, route => route.abort());
  await page.goto('/queue');
  const alert = page.getByRole('alert').filter({ hasText: 'Failed to load hospital data' });
  await expect(alert).toBeVisible();
  await page.unroute(patients);
  const retry = page.waitForResponse(patients);
  await alert.getByRole('button', { name: 'Retry Connection' }).click();
  expect((await retry).ok()).toBeTruthy();
  await expect(page.getByRole('row').filter({ hasText: 'TEST01' })).toBeVisible();
  await expect(alert).toBeHidden();
});

test('administrator can inspect users and open user creation', async ({ page, password }) => {
  await login(page, password);
  await page.goto('/admin');
  await expect(page.getByRole('heading', { name: 'Hospital Administration' })).toBeVisible();
  await expect(page.getByText('test_doctor', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Create User' }).click();
  await expect(page.getByPlaceholder('Enter username')).toBeEditable();
});

test('doctor is redirected away from administration', async ({ page, password }) => {
  await login(page, password, 'doctor');
  await page.goto('/admin');
  await expect(page).toHaveURL(/\/command-centre$/);
  await expect(page.getByRole('heading', { name: 'Hospital Command Centre' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Create User' })).toHaveCount(0);
});
