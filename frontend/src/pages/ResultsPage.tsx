import { useNavigate } from 'react-router-dom'

import type { GroupRecommendationResponse } from '../services/movieMatchApi'


const posterColors = ['blue', 'orange', 'green']
const memberColors = ['purple', 'pink', 'blue']


function ResultsPage() {
  const navigate = useNavigate()

  const savedResponse = sessionStorage.getItem(
    'movieMatchRecommendations',
  )

  const response = savedResponse
    ? (JSON.parse(
        savedResponse,
      ) as GroupRecommendationResponse)
    : null

  const recommendations = response?.recommendations ?? []
  const bestRecommendation = recommendations[0]

  const memberScores =
    response?.members.map((memberName, index) => ({
      name: memberName,
      score: Number(
        bestRecommendation?.[`preference_${memberName}`] ?? 0,
      ),
      color: memberColors[index % memberColors.length],
    })) ?? []

  const chooseMovie = (movieTitle: string) => {
    sessionStorage.setItem(
      'movieMatchSelectedMovie',
      movieTitle,
    )

    alert(`${movieTitle} a été ajouté au vote final.`)
  }

  const startVote = () => {
    navigate('/final-choice')
  }

  if (!response || recommendations.length === 0) {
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

            <h1>Aucun résultat disponible</h1>

            <p>
              Renseigne les préférences du groupe avant de consulter
              les résultats.
            </p>

            <button
              className="primary-button"
              onClick={() => navigate('/preferences')}
            >
              Choisir mes préférences
            </button>
          </div>
        </section>
      </main>
    )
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
          <p className="eyebrow">RECOMMANDATIONS RÉELLES</p>

          <h1>Vos meilleurs matchs</h1>

          <p>
            Ces films ont été calculés à partir des préférences du
            groupe.
          </p>
        </div>

        <div className="results-layout">
          <div className="recommendation-list">
            {recommendations.map((movie, index) => {
              const formattedGenres = movie.genres.replaceAll(
                '|',
                ' · ',
              )

              return (
                <article
                  className={`recommendation-card ${
                    index === 0
                      ? 'best-recommendation'
                      : ''
                  }`}
                  key={movie.movieId}
                >
                  <div
                    className={`recommendation-poster poster-${
                      posterColors[index % posterColors.length]
                    }`}
                  >
                    <span className="match-score">
                      {movie.group_match_percentage} %
                    </span>

                    <div>
                      <strong>
                        {movie.title.toUpperCase()}
                      </strong>

                      <span>{formattedGenres}</span>
                    </div>
                  </div>

                  <div className="recommendation-content">
                    <h2>
                      {index === 0
                        ? 'Meilleur compromis'
                        : 'Pourquoi ce film ?'}
                    </h2>

                    <p>
                      Compatibilité calculée à partir des genres
                      préférés des membres. Note moyenne :{' '}
                      {movie.rating_mean.toFixed(1)}/5 sur{' '}
                      {movie.rating_count} évaluations.
                    </p>
                    <div className="movie-explanations">
  <h3>Pourquoi ce film pour chacun ?</h3>

  {response.members.map((memberName) => {
    const explanation =
      movie.member_explanations?.[memberName]

    return (
      <div
        className="member-explanation"
        key={memberName}
      >
        <strong>{memberName}</strong>

        <p>
          {explanation?.explanation ??
            'Aucune explication disponible.'}
        </p>

        {(explanation?.matching_genres.length ?? 0) > 0 && (
          <span>
            Genres correspondants :{' '}
            {explanation.matching_genres.join(', ')}
          </span>
        )}
      </div>
    )
  })}
</div>

                    <button
                      className={
                        index === 0
                          ? 'primary-button'
                          : 'secondary-button'
                      }
                      onClick={() =>
                        chooseMovie(movie.title)
                      }
                    >
                      {index === 0
                        ? 'Choisir'
                        : 'Ajouter au vote'}
                    </button>
                  </div>
                </article>
              )
            })}
          </div>

          <aside className="compromise-card">
            <h2>Le compromis</h2>

            <p>
              Notre méthode tient compte de la satisfaction moyenne
              du groupe et de la personne la moins satisfaite.
            </p>

            <div className="card-separator" />

            <h3>Compatibilité avec le premier film</h3>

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