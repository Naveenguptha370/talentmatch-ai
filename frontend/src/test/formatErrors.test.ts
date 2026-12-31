import { describe, expect, it } from 'vitest';
import { extractErrorMessage } from '../utils/format';

describe('extractErrorMessage', () => {
  it('extracts FastAPI detail string, validation list, Error, and fallback', () => {
    expect(extractErrorMessage({ response: { data: { detail: 'Bad creds' } } })).toBe('Bad creds');
    expect(extractErrorMessage({ response: { data: { detail: [{ msg: 'Field required' }] } } })).toBe('Field required');
    expect(extractErrorMessage(new Error('Network down'))).toBe('Network down');
    expect(extractErrorMessage({})).toBe('Something went wrong. Please try again.');
  });
});
