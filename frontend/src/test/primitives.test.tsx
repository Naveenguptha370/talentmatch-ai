import { render, screen } from '@testing-library/react';
import { Award } from 'lucide-react';
import { describe, expect, it } from 'vitest';
import { EmptyState, ErrorBanner, StatCard } from '../components/ui/Primitives';

describe('UI Primitives', () => {
  it('renders StatCard, EmptyState, and ErrorBanner cleanly', () => {
    render(
      <div>
        <StatCard label="Score" value="89%" icon={Award} hint="Estimated" />
        <EmptyState icon={Award} title="Nothing yet" description="Upload something." />
        <ErrorBanner message="Oops" />
      </div>
    );
    expect(screen.getByText('89%')).toBeInTheDocument();
    expect(screen.getByText('Nothing yet')).toBeInTheDocument();
    expect(screen.getByText('Oops')).toBeInTheDocument();
  });
});
