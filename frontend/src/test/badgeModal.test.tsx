import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { Badge } from '../components/ui/Badge';
import { Modal } from '../components/ui/Modal';

describe('Badge and Modal', () => {
  it('renders Badge tone and closes Modal on Escape key', () => {
    const onClose = vi.fn();
    render(
      <div>
        <Badge tone="success">Shortlisted</Badge>
        <Modal open title="Details" onClose={onClose}><p>Body text</p></Modal>
      </div>
    );
    expect(screen.getByText('Shortlisted')).toBeInTheDocument();
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    fireEvent.keyDown(window, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
