import { useNavigate } from 'react-router-dom'

const voters = [
  { name: 'Hiba', initial: 'H', color: 'purple' },
  { name: 'Sarah', initial: 'S', color: 'pink' },
  { name: 'Lina', initial: 'L', color: 'blue' },
]

function FinalChoicePage() {
  const navigate = useNavigate()

  return (
    <main className="final-page">
      <header className="navbar">
        <button
          className="logo logo-button"
          onClick={() => navigate('/')}
        >
          <span className="logo-icon">M</span>
          <span>MovieMatch</span>
        </button>

        <span className="step">Choix final</span>
      </header>

      <section className="final-container">
        <div className="final-heading">
          <p className="eyebrow">FILM SÉLECTIONNÉ</p>
          <h1>C’est un match !</h1>
          <p>Votre groupe a choisi son film.</p>
        </div>

        <div className="final-layout">
          <section className="chosen-movie-card">
            <div className="chosen-poster poster-blue">
              <div>
                <strong>INCEPTION</strong>
                <span>2010 · Science-fiction · Thriller</span>
              </div>
            </div>

            <div className="chosen-movie-content">
              <h2>Inception</h2>

              <p className="chosen-score">
                92 % de compatibilité
              </p>

              <p className="chosen-description">
                Un voleur capable de s’introduire dans les rêves
                reçoit une mission impossible : implanter une idée
                dans l’esprit d’un héritier.
              </p>

              <p className="card-label">VOTES</p>

              <div className="voter-list">
                {voters.map((voter) => (
                  <span
                    className={`avatar avatar-${voter.color}`}
                    key={voter.name}
                    title={voter.name}
                  >
                    {voter.initial}
                  </span>
                ))}
              </div>

              <button
                className="primary-button"
                onClick={() =>
                  alert(
                    'Les plateformes de streaming seront ajoutées plus tard.',
                  )
                }
              >
                Voir où le regarder
              </button>
            </div>
          </section>

          <aside className="evening-summary">
            <h2>Votre soirée</h2>
            <p>Movie Night</p>

            <div className="card-separator" />

            <div className="summary-stat">
              <strong>3</strong>
              <span>membres</span>
            </div>

            <div className="summary-stat">
              <strong>3</strong>
              <span>films évalués</span>
            </div>

            <div className="summary-stat">
              <strong>92 %</strong>
              <span>meilleur match</span>
            </div>

            <button
              className="secondary-button"
              onClick={() => navigate('/')}
            >
              Nouvelle soirée
            </button>
          </aside>
        </div>

        <p className="final-note">
          Notez le film après l’avoir vu pour améliorer vos prochains matchs.
        </p>
      </section>
    </main>
  )
}

export default FinalChoicePage