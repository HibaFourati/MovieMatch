import { useNavigate } from 'react-router-dom'

const recommendations = [
  {
    id: 1,
    title: 'Inception',
    genres: 'Science-fiction · Thriller',
    score: 92,
    color: 'blue',
    explanation:
      'Vos trois profils aiment les thrillers et les univers complexes.',
  },
  {
    id: 2,
    title: 'Knives Out',
    genres: 'Mystère · Comédie',
    score: 87,
    color: 'orange',
    explanation:
      'Un bon équilibre entre mystère et humour pour le groupe.',
  },
  {
    id: 3,
    title: 'Interstellar',
    genres: 'Science-fiction · Drame',
    score: 83,
    color: 'green',
    explanation:
      'Très proche de vos goûts science-fiction, avec une dimension émotionnelle.',
  },
]

const memberScores = [
  {
    name: 'Hiba',
    score: 95,
    color: 'purple',
  },
  {
    name: 'Sarah',
    score: 91,
    color: 'pink',
  },
  {
    name: 'Lina',
    score: 89,
    color: 'blue',
  },
]

function ResultsPage() {
  const navigate = useNavigate()

  const chooseMovie = (movieTitle: string) => {
    alert(`${movieTitle} a été ajouté au vote final.`)
  }

  const startVote = () => {
    navigate('/final-choice')
  }

  return (
    <main className="results-page">
      <header className="navbar">
        <button
          className="logo logo-button"
          onClick={() => navigate('/')}
        >
          <span className="logo-icon">M</span>
          <span>MovieMatch</span>
        </button>

        <span className="step">Résultats</span>
      </header>

      <section className="results-container">
        <div className="results-heading">
          <p className="eyebrow">RECOMMANDATIONS</p>

          <h1>Vos meilleurs matchs</h1>

          <p>
            Des films choisis pour satisfaire l’ensemble du groupe.
          </p>
        </div>

        <div className="results-layout">
          <div className="recommendation-list">
            {recommendations.map((movie, index) => (
              <article
                className={`recommendation-card ${
                  index === 0 ? 'best-recommendation' : ''
                }`}
                key={movie.id}
              >
                <div
                  className={`recommendation-poster poster-${movie.color}`}
                >
                  <span className="match-score">
                    {movie.score} %
                  </span>

                  <div>
                    <strong>
                      {movie.title.toUpperCase()}
                    </strong>

                    <span>{movie.genres}</span>
                  </div>
                </div>

                <div className="recommendation-content">
                  <h2>Pourquoi ce film ?</h2>

                  <p>{movie.explanation}</p>

                  <button
                    className={
                      index === 0
                        ? 'primary-button'
                        : 'secondary-button'
                    }
                    onClick={() => chooseMovie(movie.title)}
                  >
                    {index === 0
                      ? 'Choisir'
                      : 'Voir le détail'}
                  </button>
                </div>
              </article>
            ))}
          </div>

          <aside className="compromise-card">
            <h2>Le compromis</h2>

            <p>
              Notre méthode évite qu’un film adoré par deux
              personnes mais détesté par la troisième arrive
              en première position.
            </p>

            <div className="card-separator" />

            <h3>Compatibilité par membre</h3>

            <div className="member-score-list">
              {memberScores.map((member) => (
                <div
                  className="member-score"
                  key={member.name}
                >
                  <div className="member-score-heading">
                    <span>{member.name}</span>
                    <strong>{member.score} %</strong>
                  </div>

                  <div className="member-score-track">
                    <div
                      className={`member-score-value score-${member.color}`}
                      style={{
                        width: `${member.score}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>

            <button
              className="primary-button"
              onClick={startVote}
            >
              Lancer le vote
            </button>
          </aside>
        </div>
      </section>
    </main>
  )
}

export default ResultsPage