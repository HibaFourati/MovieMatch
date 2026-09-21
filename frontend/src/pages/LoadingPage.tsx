import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'

const members = [
  { name: 'Hiba', initial: 'H', color: 'purple' },
  { name: 'Sarah', initial: 'S', color: 'pink' },
  { name: 'Lina', initial: 'L', color: 'blue' },
]

function LoadingPage() {
  const navigate = useNavigate()

  useEffect(() => {
    const timer = window.setTimeout(() => {
      navigate('/results')
    }, 2500)

    return () => {
      window.clearTimeout(timer)
    }
  }, [navigate])

  return (
    <main className="loading-page">
      <header className="navbar">
        <button
          className="logo logo-button"
          onClick={() => navigate('/')}
        >
          <span className="logo-icon">M</span>
          <span>MovieMatch</span>
        </button>

        <span className="step">Analyse</span>
      </header>

      <section className="loading-content">
        <p className="eyebrow">RECOMMANDATION DE GROUPE</p>

        <h1>On cherche votre match…</h1>

        <p className="loading-description">
          Nous comparons les goûts du groupe pour trouver un compromis,
          pas seulement une moyenne.
        </p>

        <div className="score-loader">
          <div className="score-loader-content">
            <strong>87 %</strong>
            <span>analysé</span>
          </div>
        </div>

        <div className="loading-members">
          {members.map((member) => (
            <div className="loading-member" key={member.name}>
              <span className={`avatar avatar-${member.color}`}>
                {member.initial}
              </span>

              <span>{member.name}</span>
            </div>
          ))}
        </div>

        <p className="analysis-status">
          Préférences analysées
        </p>
      </section>
    </main>
  )
}

export default LoadingPage