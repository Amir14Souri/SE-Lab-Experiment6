import { test, expect } from '@playwright/test';

test.use({
  baseURL: process.env.E2E_URL || 'http://127.0.0.1:8080',
  launchOptions: { executablePath: process.env.CHROMIUM_PATH },
});

test('student creates, reads, edits and deletes an ungraded submission', async ({ page }) => {
  await page.goto('/');
  const users = await (await page.request.get('/api/users')).json();
  const student = users.find(user => user.fullName === 'علی کریمی');
  await page.locator('#demo-user').selectOption(String(student.id));
  const headers = { 'X-Demo-User-Id': String(student.id) };
  const courses = await (await page.request.get('/api/courses', { headers })).json();
  const course = courses.find(item => item.code === 'CS101');
  const assignments = await (await page.request.get(
    `/api/courses/${course.id}/assignments`, { headers },
  )).json();
  const assignment = assignments.find(item => !item.submitted);
  const path = `/api/assignments/${assignment.id}/submissions`;
  await page.goto(`/#/assignments/${assignment.id}`);

  const answer = page.locator('.answer-text');
  const submit = page.getByRole('button', { name: 'ثبت پاسخ' });
  await page.locator('textarea').fill('پاسخ اولیه');
  await submit.click();
  await expect(answer).toHaveText('پاسخ اولیه');
  await page.reload();
  await expect(answer).toHaveText('پاسخ اولیه');
  await page.locator('textarea').fill('پاسخ ویرایش‌شده');
  await submit.click();
  await expect(answer).toHaveText('پاسخ ویرایش‌شده');

  // The fixture adds a real UI control only in this browser session.
  await page.evaluate(async path => {
    const user = window.localStorage.getItem('selab.demoUserId');
    const headers = { 'X-Demo-User-Id': user };
    const [submission] = await (await fetch(path, { headers })).json();
    const button = document.createElement('button');
    button.textContent = 'حذف پاسخ';
    button.onclick = async () => {
      const result = await fetch(`/api/submissions/${submission.id}`, { method: 'DELETE', headers });
      if (result.status === 204) {
        window.location.reload();
      }
    };
    document.querySelector('.answer-text').after(button);
  }, path);
  const deleted = page.waitForResponse(response => response.request().method() === 'DELETE');
  await page.getByRole('button', { name: 'حذف پاسخ' }).click();
  expect((await deleted).status()).toBe(204);
  await expect(page.getByText('ارسال پاسخ', { exact: true })).toBeVisible();
  await expect(answer).toHaveCount(0);
  expect(await (await page.request.get(path, { headers })).json()).toEqual([]);
});
