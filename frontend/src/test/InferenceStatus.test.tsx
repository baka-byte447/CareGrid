import { render, screen } from '@testing-library/react';
import { expect, it } from 'vitest';
import { InferenceStatus } from '@/components/domain/InferenceStatus';

it('separates adaptive degradation from upper agent availability and clears stale warnings', () => {
  const agents = { surge: 'trained', resource: 'trained' };
  const view = render(<InferenceStatus agents={agents} bed="mixed" fallbacks={2} los="fallback" assumedDays={3} />);
  expect(screen.getByText(/Surge agent trained/)).toBeTruthy();
  expect(screen.getByText(/2 bed decisions alongside DQN/)).toBeTruthy();
  expect(screen.getByText(/assumed 3 days/)).toBeTruthy();
  view.rerender(<InferenceStatus agents={agents} bed="trained" los="trained" />);
  expect(screen.queryByText(/fallback|assumed/)).toBeNull();
  view.rerender(<InferenceStatus />);
  expect(screen.getByText(/status unknown/)).toBeTruthy();
  expect(screen.queryByText(/fitted/)).toBeNull();
});
