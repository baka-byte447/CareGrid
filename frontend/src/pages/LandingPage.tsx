import {
  Activity, ArrowDown, ArrowRight, BedDouble, ClipboardCheck,
  Gauge, Hospital, ShieldCheck, Stethoscope, Users,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import { useAuth } from '@/auth/AuthContext'
import './LandingPage.css'

const wards = [
  { name: 'Intensive care', prefix: 'I', beds: ['occupied', 'occupied', 'reserved', 'occupied', 'occupied', 'occupied'] },
  { name: 'Step-down', prefix: 'S', beds: ['occupied', 'available', 'occupied', 'recommended', 'occupied', 'available'] },
  { name: 'General ward', prefix: 'W', beds: ['available', 'occupied', 'occupied', 'available', 'reserved', 'available'] },
]

const workflow = [
  {
    icon: BedDouble,
    title: 'Bed Management',
    description: 'Check bed availability and occupancy by ward, and track which beds are being cleaned.',
  },
  {
    icon: Users,
    title: 'Staff Roster',
    description: 'See the active roster, average workload and sort staff by their workload. Filter by role, shift or skill level.',
  },
  {
    icon: Stethoscope,
    title: 'Equipment',
    description: 'Track inventory, available devices, equipment in use and equipment under maintenance.',
  },
  {
    icon: ClipboardCheck,
    title: 'Review recommendations',
    description: 'See which beds meet a patient’s needs and why CareGrid recommends a placement before approving or rejecting it.',
  },
  {
    icon: Gauge,
    title: 'Plan for surges',
    description: 'Simulate increased arrivals and compare how different staffing, equipment and bed decisions affect wait times.',
  },
]

function CapacityPreview() {
  return (
    <figure className="landing-preview">
      <figcaption className="landing-preview-header">
        <span className="landing-preview-mark"><Hospital size={21} aria-hidden="true" /></span>
        <div>
          <strong>Hospital capacity</strong>
          <span>Sample data</span>
        </div>
      </figcaption>

      <div className="landing-wards">
        {wards.map(({ name, prefix, beds }) => (
          <div className="landing-ward" key={name}>
            <h2>{name}</h2>
            <ul className="landing-ward-beds">
              {beds.map((status, index) => {
                const id = `${prefix}-0${index + 1}`
                return (
                  <li key={id} className={`landing-bed landing-bed--${status}`}>
                    <BedDouble size={17} aria-hidden="true" />
                    <span>{id}<span className="sr-only">, {status}</span></span>
                  </li>
                )
              })}
            </ul>
          </div>
        ))}
      </div>

      <div className="landing-recommendation">
        <ShieldCheck size={19} aria-hidden="true" />
        <span><strong>S-04 recommended</strong><small>Step-down bed meets the patient’s care needs.</small></span>
      </div>

      <ul className="landing-legend" aria-label="Bed status legend">
        <li><i className="landing-bed--available" />Available</li>
        <li><i className="landing-bed--occupied" />Occupied</li>
        <li><i className="landing-bed--reserved" />Reserved</li>
        <li><i className="landing-bed--recommended" />Recommended</li>
      </ul>
    </figure>
  )
}

export function LandingPage() {
  const { isAuthenticated } = useAuth()
  const accessPath = isAuthenticated ? '/command-centre' : '/login'
  const accessLabel = isAuthenticated ? 'Open Command Centre' : 'Sign in'

  return (
    <div className="landing">
      <header className="landing-header">
        <div className="landing-container landing-header-inner">
          <Link className="landing-brand" to="/">
            <span><Activity size={21} aria-hidden="true" /></span>
            CareGrid
          </Link>
          <nav className="landing-nav" aria-label="Main navigation">
            <a className="landing-nav-overview" href="#how-it-works">How it works</a>
            <Link className="landing-button landing-button--outline" to={accessPath}>
              {accessLabel} <ArrowRight size={16} aria-hidden="true" />
            </Link>
          </nav>
        </div>
      </header>

      <main>
        <section className="landing-hero" aria-labelledby="landing-title">
          <div className="landing-container landing-hero-inner">
            <div>
              <p className="landing-eyebrow">Hospital operations</p>
              <h1 id="landing-title">A clearer view of <em>hospital capacity.</em></h1>
              <p className="landing-summary">
                Track beds, staff and equipment, review placement recommendations,
                and plan for surges as demand changes.
              </p>
              <div className="landing-actions">
                <Link className="landing-button landing-button--primary" to={accessPath}>
                  {accessLabel} <ArrowRight size={17} aria-hidden="true" />
                </Link>
                <a className="landing-button landing-button--outline" href="#how-it-works">
                  How it works <ArrowDown size={16} aria-hidden="true" />
                </a>
              </div>
            </div>
            <CapacityPreview />
          </div>
        </section>

        <section id="how-it-works" className="landing-container landing-workflow" aria-labelledby="landing-workflow-title">
          <h2 id="landing-workflow-title">From capacity to placement</h2>
          <div className="landing-workflow-grid">
            {workflow.map(({ icon: Icon, title, description }) => (
              <article key={title}>
                <span><Icon size={23} aria-hidden="true" /></span>
                <h3>{title}</h3>
                <p>{description}</p>
              </article>
            ))}
          </div>
        </section>
      </main>

      <footer className="landing-footer">
        <div className="landing-container">
          <p>CareGrid supports hospital operations research and simulation.</p>
          <Link to={accessPath}>{accessLabel} <ArrowRight size={16} aria-hidden="true" /></Link>
        </div>
      </footer>
    </div>
  )
}
