type Status = {
  los?: string | null
  bed?: string | null
  assumedDays?: number | null
  fallbacks?: number | null
  agents?: { surge: string, resource: string } | null
}

export function InferenceStatus({ los, bed, assumedDays, fallbacks, agents }: Status) {
  const degraded = bed === 'rule_based_fallback' || bed === 'mixed' || bed === 'lowest_feasible'
    || los === 'fallback' || los === 'unavailable'
  return (
    <section aria-label="Model use" className={degraded ? 'text-sm text-amber-700' : 'text-sm text-text-secondary'}>
      {agents && <p>Surge agent {agents.surge} / Resource agent {agents.resource}</p>}
      {bed === 'rule_based_fallback' && <p>Bed DQN unavailable. Rule-based fallback used.</p>}
      {(bed === 'mixed' || bed === 'lowest_feasible') &&
        <p>Lowest feasible tier fallback used for {fallbacks ?? 'some'} bed decisions{bed === 'mixed' && ' alongside DQN'}.</p>}
      {(bed === 'trained' || bed === 'dqn_safe') && <p>Bed policy used DQN.</p>}
      {bed === 'injected' && <p>Supplied bed policy used.</p>}
      {!bed && <p>Adaptive policy status unavailable.</p>}
      {los === 'trained' ? <p>LOS model supplied a fitted estimate.</p>
        : los === 'injected' ? <p>Supplied LOS predictor used.</p>
        : los === 'fallback' || los === 'unavailable'
          ? <p>LOS prediction unavailable.{assumedDays != null && ` Bed scoring assumed ${assumedDays} days.`}</p>
          : <p>LOS model status unknown.</p>}
    </section>
  )
}
