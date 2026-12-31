import { describe, expect, it } from 'vitest';
import { formatCurrencyRange } from '../utils/format';

describe('formatCurrencyRange', () => {
  it('formats min/max, min-only, max-only, and undisclosed ranges', () => {
    expect(formatCurrencyRange(null, null)).toBe('Compensation undisclosed');
    expect(formatCurrencyRange(100000, 150000)).toContain('$100,000');
    expect(formatCurrencyRange(120000, null)).toBe('From $120,000');
    expect(formatCurrencyRange(null, 90000)).toBe('Up to $90,000');
  });
});
