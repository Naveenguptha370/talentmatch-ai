import { describe, expect, it } from 'vitest';
import { scoreColorClass, scoreStrokeColor } from '../utils/format';

describe('score color helpers', () => {
  it('maps score bands to consistent colors', () => {
    expect(scoreColorClass(88)).toContain('emerald');
    expect(scoreStrokeColor(88)).toBe('#10b981');
    expect(scoreStrokeColor(65)).toBe('#6366f1');
    expect(scoreStrokeColor(45)).toBe('#f59e0b');
    expect(scoreStrokeColor(20)).toBe('#f43f5e');
  });
});
