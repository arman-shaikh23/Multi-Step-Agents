import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import EmptyState from '../components/ui/EmptyState';
import ErrorState from '../components/ui/ErrorState';
import { Brain } from 'lucide-react';

describe('UI Components', () => {
  it('renders EmptyState', () => {
    render(
      <EmptyState
        icon={Brain}
        title="No data"
        description="Nothing here yet"
      />,
    );
    expect(screen.getByText('No data')).toBeInTheDocument();
    expect(screen.getByText('Nothing here yet')).toBeInTheDocument();
  });

  it('renders ErrorState with retry', () => {
    const onRetry = () => {};
    render(<ErrorState message="Test error" onRetry={onRetry} />);
    expect(screen.getByText('Test error')).toBeInTheDocument();
    expect(screen.getByText('Try again')).toBeInTheDocument();
  });
});
