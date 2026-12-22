import { test, expect, login } from './fixtures';

test('intake shows trained defaults and pediatric manual review', async ({ page, password }) => {
  await login(page, password);
  await page.goto('/queue');
  await page.getByRole('button', { name: 'New Patient' }).click();
  await expect(page.getByLabel('Age Group')).toHaveValue('36-50');
  await expect(page.getByLabel('Clinical Specialty')).toHaveValue('General');
  await page.getByLabel('Age Group').selectOption('0-17');
  const saved = page.waitForResponse('**/api/patients/intake');
  await page.getByRole('button', { name: 'Register Patient' }).click();
  const patient = await (await saved).json();
  expect(patient.age_group).toBe('0-17');
  const row = page.getByRole('row').filter({ hasText: patient.patient_id });
  await row.getByRole('button', { name: 'Allocate Bed' }).click();
  await expect(page.getByText(/Manual review required/)).toBeVisible();
  await expect(page.getByRole('button', { name: 'DQN Safe (RL)' })).toBeDisabled();
});

test('nurse can see an outstanding request and admin resolves it without transfer', async ({ page, password, context }) => {
  await login(page, password);
  // Use the signed-in browser session for setup through the real API.
  const visit = await page.evaluate(async () => {
    async function post(path: string, body: object) {
      const response = await fetch('/api' + path, {
        method: 'POST', body: JSON.stringify(body),
        headers: { 'Content-Type': 'application/json',
          Authorization: 'Bearer ' + sessionStorage.getItem('caregrid_access_token') },
      });
      if (!response.ok) throw new Error(path + ' failed with ' + response.status);
      return response.json();
    }
    await post('/beds', { bed_id: 'WARD01', bed_type: 'WARD', ward: 'North', isolation_capable: false });
    const patient = await post('/patients/intake', {
      patient_id: 'SIGNAL', acuity: 2, age_group: '36-50', specialty: 'General',
    });
    await post('/allocation/approve', { patient_id: 'SIGNAL', bed_id: 'WARD01' });
    await post('/patients/SIGNAL/telemetry', { respiratory_rate: 26, spo2: 90, systolic_bp: 100,
      pulse: 110, temperature: 37, consciousness: 'A', supplemental_oxygen: false });
    return patient.encounter_id;
  });
  const nurse = await context.newPage();
  await nurse.goto('/login');
  await nurse.getByPlaceholder('Enter your username').fill('test_nurse');
  await nurse.getByPlaceholder('Enter your password').fill(password);
  await nurse.getByRole('button', { name: 'Sign In' }).click();
  await expect(nurse).toHaveURL(/\/command-centre$/);
  await nurse.goto('/queue');
  await expect(nurse.getByText(/ICU review #.*SIGNAL/)).toBeVisible();
  await expect(nurse.getByRole('button', { name: 'Acknowledge' })).toHaveCount(0);
  await page.goto('/queue');
  await expect(page.getByText('Visit ' + visit + ' / OPEN', { exact: false })).toBeVisible();
  await page.getByRole('button', { name: 'Acknowledge' }).click();
  const close = page.getByRole('button', { name: 'Close review' });
  await expect(close).toBeDisabled();
  await page.getByLabel(/Closure reason for request/).fill('Reviewed at bedside');
  await close.click();
  await expect(page.getByText(/ICU review #.*SIGNAL/)).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole('button', { name: 'Admitted (1)' })).toBeVisible();
  await page.goto('/audit');
  await expect(page.getByRole('row').filter({ hasText: 'ICU_REQUEST_CLOSED' })).toContainText('Reviewed at bedside');
});
