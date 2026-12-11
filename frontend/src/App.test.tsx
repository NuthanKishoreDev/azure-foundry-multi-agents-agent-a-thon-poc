import { afterEach, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { FluentProvider, webLightTheme } from '@fluentui/react-components';
import App from './App';

const recommendation = {
  id: '0e90f326-adcd-4375-a126-f12d40f69187', mode: 'offline', category: 'VPN Support', priority: 'High',
  sentiment: 'Negative', triageConfidence: 0.82, confidence: 0.95, article: 'Repair a VPN profile',
  knowledgeArticleId: 'KB-2', resolution: 'Reconnect with the updated profile.',
};

afterEach(() => {
  cleanup(); sessionStorage.clear(); history.replaceState(null, '', '/'); vi.unstubAllGlobals();
});

it('shows the last successful triage until the operator opens its resolution and approves it', async () => {
  const request = vi.fn<typeof fetch>(async (path, init) => {
    if (path === '/health') return Response.json({status: 'ok', mode: 'offline'});
    if (path === '/api/process-email') {
      return JSON.parse(String(init?.body)).email === 'Broken VPN' ? Response.json(recommendation) : new Response(null, {status: 503});
    }
    if (path === `/api/cases/${recommendation.id}/decision`) return Response.json({decision: 'approved'});
    throw new Error(`Unexpected request: ${path}`);
  });
  vi.stubGlobal('fetch', request);
  render(<FluentProvider theme={webLightTheme}><App/></FluentProvider>);
  const analyze = (email: string) => {
    fireEvent.change(screen.getByLabelText('Customer email'), {target: {value: email}});
    fireEvent.click(screen.getByRole('button', {name: 'Analyze email'}));
  };
  expect(screen.getByText('IT Service Desk Email Automation Copilot')).toBeTruthy();
  analyze(' Broken VPN ');
  const last = within(screen.getByRole('region', {name: 'Last triage'}));
  await last.findByText('Broken VPN');
  expect(screen.getByRole('heading', {name: 'Service Desk Dashboard'})).toBeTruthy();
  for (const [label, value] of [['Category','VPN Support'],['Priority','High'],['Sentiment','Negative'],['Triage confidence','82%']]) {
    expect(last.getByText(label).nextElementSibling?.textContent).toBe(value);
  }
  analyze('Another issue');
  await screen.findByRole('alert');
  expect(last.getByText('Broken VPN')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', {name: 'Open Resolution Dashboard'}));
  expect(screen.getByRole('heading', {name: 'Resolution Dashboard'})).toBeTruthy();
  expect(screen.getByText(recommendation.article)).toBeTruthy();
  expect(screen.getByText(recommendation.resolution)).toBeTruthy();
  expect(screen.getByText('95%')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', {name: 'Approve resolution'}));
  await screen.findByText(/Decision recorded:/);
  expect(request).toHaveBeenCalledWith(`/api/cases/${recommendation.id}/decision`, expect.objectContaining({method:'POST', body:JSON.stringify({decision:'approved'})}));
});
