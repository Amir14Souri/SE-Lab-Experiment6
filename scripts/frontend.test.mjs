import test from 'node:test';
import assert from 'node:assert/strict';
import { formatDateTime, gradeLabel } from '../frontend/src/format.js';

test('date formatting handles missing and invalid dates and pads local time', () => {
  assert.equal(formatDateTime(null), '—');
  assert.equal(formatDateTime('invalid'), '—');
  assert.equal(formatDateTime(new Date(2026, 0, 3, 9, 5)), '2026-01-03 09:05');
});

test('grade labels distinguish an ungraded submission from a zero grade', () => {
  assert.equal(gradeLabel(null), 'نمره‌داده‌نشده');
  assert.equal(gradeLabel(0), '0');
  assert.equal(gradeLabel(18, 'A'), '18 (A)');
});

debugger;
