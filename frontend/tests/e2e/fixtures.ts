import { test as base, expect, type Page } from '@playwright/test';
import { spawn } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { once } from 'node:events';
import { createInterface } from 'node:readline';
import { createServer } from 'vite';

export { expect };

export const test = base.extend<{ password: string }>({
  password: async ({}, use) => use(randomBytes(24).toString('hex')),
  baseURL: async ({ password }, use) => {
    const api = spawn('python', ['tests/e2e/server.py'], {
      env: { ...process.env, E2E_PASSWORD: password },
      stdio: ['pipe', 'pipe', 'inherit'],
    });
    const closed = once(api, 'close');
    let vite;
    try {
      const lines = createInterface({ input: api.stdout });
      let target;
      for await (const line of lines) {
        const port = /^API_PORT=(\d+)$/.exec(line);
        if (port) {
          target = 'http://127.0.0.1:' + port[1];
          break;
        }
      }
      if (!target) throw new Error('Test API exited before binding');
      await expect.poll(async () => fetch(target + '/health/los').then(r => r.ok, () => false)).toBe(true);
      vite = await createServer({
        envDir: false,
        define: { 'import.meta.env.VITE_API_BASE_URL': JSON.stringify('/api') },
        server: {
          host: '127.0.0.1', port: 0, hmr: false,
          proxy: { '/api': { target, rewrite: path => path.replace(/^\/api/, '') } },
        },
      });
      await vite.listen();
      const url = vite.resolvedUrls!.local[0];
      expect((await fetch(new URL('/api/health/los', url))).ok).toBe(true);
      await use(url);
    } finally {
      api.stdin.end();
      await vite?.close();
      const [code] = await closed;
      expect(code).toBe(0);
    }
  },
});

export async function login(page: Page, password: string, role = 'admin') {
  await page.goto('/command-centre');
  await expect(page).toHaveURL(/\/login$/);
  await page.getByPlaceholder('Enter your username').fill('test_' + role);
  await page.getByPlaceholder('Enter your password').fill(password);
  await page.getByRole('button', { name: 'Sign In' }).click();
  await expect(page).toHaveURL(/\/command-centre$/);
  await expect(page.getByText('0 of 1 beds occupied')).toBeVisible();
  const allocations = page.locator('div.card-interactive').filter({ hasText: 'Allocations Made' });
  await expect(allocations.getByText('0', { exact: true })).toBeVisible();
}
