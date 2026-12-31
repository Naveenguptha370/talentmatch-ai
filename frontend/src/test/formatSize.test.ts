import { describe, expect, it } from 'vitest';
import { formatFileSize, statusBadgeClass } from '../utils/format';

describe('format utilities', () => {
  it('formats bytes, kilobytes, and megabytes', () => {
    expect(formatFileSize(512)).toBe('512 B');
    expect(formatFileSize(2048)).toBe('2.0 KB');
    expect(formatFileSize(2 * 1024 * 1024)).toBe('2.00 MB');
  });
  it('returns semantic badge classes per application status', () => {
    expect(statusBadgeClass('shortlisted')).toContain('emerald');
    expect(statusBadgeClass('rejected')).toContain('rose');
  });
});
