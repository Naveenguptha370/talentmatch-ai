import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ScoreGauge } from '../components/ui/ScoreGauge';

describe('ScoreGauge', () => {
  it('renders rounded clamped value and optional labels', () => {
    render(<ScoreGauge score={120} label="Overall" subtitle="Estimate" />);
    expect(screen.getByText('100')).toBeInTheDocument();
    expect(screen.getByText('Overall')).toBeInTheDocument();
    expect(screen.getByText('Estimate')).toBeInTheDocument();
  });
});
