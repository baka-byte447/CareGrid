import { useState } from 'react'
import { useAuth } from '@/auth/AuthContext'
import { ReviewListSchema } from '@/api/schemas'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiGet, apiPost } from '@/api/client'

interface Activity {
  telemetry: { patient_id: string, observed_at: string, news2: number, risk: string, sofa?: number | null, transfer_requested: boolean }[]
  fhir_encounters: string[]
}

export function ClinicalActivity() {
  const { user } = useAuth()
  const canReview = user?.role === 'admin' || user?.role === 'doctor'
  const cache = useQueryClient()
  const [reasons, setReasons] = useState<Record<number, string>>({})
  const reviews = useQuery({
    queryKey: ['icu-requests'],
    queryFn: async () => ReviewListSchema.parse(await apiGet('/clinical/requests')),
    refetchInterval: 30000,
  })
  const review = useMutation({
    mutationFn: ({ encounter, id, action }: { encounter: number, id: number, action: 'acknowledge' | 'close' }) =>
      apiPost(`/encounters/${encounter}/requests/${id}`, { action, reason: reasons[id] }),
    onSettled: async () => {
      await Promise.all(['icu-requests', 'audit'].map(key => cache.invalidateQueries({ queryKey: [key] })))
    },
  })
  const query = useQuery({
    queryKey: ['clinical-activity'],
    queryFn: () => apiGet<Activity>('/clinical/activity'),
    refetchInterval: 30000,
  })
  return (
    <section className="space-y-2">
      {reviews.isPending && <p>Loading ICU requests...</p>}
      {reviews.isError && <p role="alert">ICU requests unavailable. <button onClick={() => reviews.refetch()}>Retry</button></p>}
      {review.isError && <p role="alert">{review.error.message}</p>}
      {reviews.data?.map(row => (
        <div key={row.id} className="rounded-xl border p-4 space-y-2">
          <strong>ICU review #{row.id} / {row.patient_id} / Visit {row.encounter_id} / {row.status}</strong>
          {canReview && <div className="flex gap-3">
            {row.status === 'ACKNOWLEDGED' && (
              <input aria-label={`Closure reason for request ${row.id}`} placeholder="Closure reason"
                value={reasons[row.id] ?? ''} maxLength={500} className="border rounded px-2"
                onChange={e => setReasons({ ...reasons, [row.id]: e.target.value })} />
            )}
            <button className="font-semibold text-brand-primary disabled:opacity-50"
              disabled={review.isPending || (row.status === 'ACKNOWLEDGED' && !reasons[row.id]?.trim())}
              onClick={() => review.mutate({ encounter: row.encounter_id, id: row.id,
                action: row.status === 'OPEN' ? 'acknowledge' : 'close' })}>
              {row.status === 'OPEN' ? 'Acknowledge' : 'Close review'}
            </button>
          </div>}
        </div>
      ))}
    <details className="rounded-xl border p-4">
      <summary>Clinical observations and FHIR encounters</summary>
      {query.isPending && <p>Loading clinical activity...</p>}
      {query.isError && <p role="alert">Clinical activity could not be loaded.</p>}
      {query.data && (
        <div className="mt-3 space-y-2">
          <h3>Latest NEWS2 observations</h3>
          {query.data.telemetry.length === 0 && <p>No observations recorded.</p>}
          {query.data.telemetry.map((row, i) => (
            <p key={i}>{row.patient_id} ? {new Date(row.observed_at).toLocaleString()} ? NEWS2 {row.news2}
              {row.sofa != null && ` ? Classic SOFA ${row.sofa}`}
              {' ? '}{row.risk.replace('_', ' ')}{row.transfer_requested && ' / ICU review threshold reached'}</p>
          ))}
          <h3>Imported encounters</h3>
          <p>{query.data.fhir_encounters.join(', ') || 'No FHIR encounters imported.'}</p>
        </div>
      )}
    </details>
    </section>
  )
}
