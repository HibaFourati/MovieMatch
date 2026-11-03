import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

const genres = [
  'Thriller',
  'Science-fiction',
  'Comédie',
  'Action',
  'Romance',
  'Mystère',
  'Animation',
  'Horreur',
]

const genreApiNames: Record<string, string> = {
  Thriller: 'Thriller',
  'Science-fiction': 'Sci-Fi',
  Comédie: 'Comedy',
  Action: 'Action',
  Romance: 'Romance',
  Mystère: 'Mystery',
  Animation: 'Animation',
  Horreur: 'Horror',
}

const movies = [
  {
    id: 1,
    title: 'Dune',
    year: 2021,
    duration: '2 h 35',
    genres: 'Science-fiction · Aventure',
    description:
      'Dans un futur lointain, Paul Atréides rejoint la planète la plus dangereuse de l’univers pour protéger l’avenir de sa famille et de son peuple.',
    color: 'orange',
  },
  {
    id: 2,
    title: 'Inception',
    year: 2010,
    duration: '2 h 28',
    genres: 'Science-fiction · Thriller',
    description:
      'Un voleur capable de pénétrer dans les rêves reçoit une mission impossible : implanter une idée dans l’esprit d’un héritier.',
    color: 'blue',
  },
  {
    id: 3,
    title: 'Parasite',
    year: 2019,
    duration: '2 h 12',
    genres: 'Thriller · Drame',
    description:
      'Une famille en difficulté s’introduit progressivement dans la vie d’une famille aisée, avec des conséquences inattendues.',
    color: 'green',
  },
]

type Opinion = 'dislike' | 'unseen' | 'like'

function PreferencesPage() {
  const navigate = useNavigate()

  const [selectedGenres, setSelectedGenres] = useState<string[]>([
    'Thriller',
    'Science-fiction',
    'Action',
  ])

  const [movieIndex, setMovieIndex] = useState(0)

  const currentMovie = movies[movieIndex]

  const toggleGenre = (genre: string) => {
    setSelectedGenres((currentGenres) =>
      currentGenres.includes(genre)
        ? currentGenres.filter((item) => item !== genre)
        : [...currentGenres, genre],
    )
  }

  const saveOpinion = (opinion: Opinion) => {
    console.log({
      movieId: currentMovie.id,
      opinion,
    })

    const isLastMovie = movieIndex === movies.length - 1

    if (isLastMovie) {
  if (selectedGenres.length < 3) {
    alert('Choisis au moins trois genres.')
    return
  }

  const apiGenres = selectedGenres.map(
    (genre) => genreApiNames[genre],
  )

  sessionStorage.setItem(
    'movieMatchUserGenres',
    JSON.stringify(apiGenres),
  )

  navigate('/loading')
  return
}

    setMovieIndex((currentIndex) => currentIndex + 1)
  }

  const progress = ((movieIndex + 1) / movies.length) * 100

  return (
    <main className="preferences-page">
      <header className="navbar">
        <button
          className="logo logo-button"
          onClick={() => navigate('/')}
        >
          <span className="logo-icon">M</span>
          <span>MovieMatch</span>
        </button>

        <span className="step">Tes goûts</span>
      </header>

      <section className="preferences-container">
        <div className="preferences-heading">
          <p className="eyebrow">PERSONNALISATION</p>

          <h1>Qu’est-ce qui te fait vibrer ?</h1>

          <p>
            Choisis au moins trois genres. Tu pourras les modifier plus tard.
          </p>
        </div>

        <div className="genre-list">
          {genres.map((genre) => {
            const isSelected = selectedGenres.includes(genre)

            return (
              <button
                className={`genre-chip ${
                  isSelected ? 'genre-selected' : ''
                }`}
                key={genre}
                onClick={() => toggleGenre(genre)}
              >
                {genre}
              </button>
            )
          })}
        </div>

        <div className="movie-section-heading">
          <h2>Maintenant, donne-nous quelques indices</h2>

          <span>
            Film {movieIndex + 1} sur {movies.length}
          </span>
        </div>

        <section className="preference-card">
          <div
            className={`preference-poster poster-${currentMovie.color}`}
          >
            <div>
              <strong>{currentMovie.title.toUpperCase()}</strong>
              <span>{currentMovie.genres}</span>
            </div>
          </div>

          <div className="preference-content">
            <h2>{currentMovie.title}</h2>

            <p className="movie-metadata">
              {currentMovie.year} · {currentMovie.duration} ·{' '}
              {currentMovie.genres}
            </p>

            <p className="movie-description">
              {currentMovie.description}
            </p>

            <div className="opinion-buttons">
              <button
                className="secondary-button"
                onClick={() => saveOpinion('dislike')}
              >
                Je n’aime pas
              </button>

              <button
                className="secondary-button"
                onClick={() => saveOpinion('unseen')}
              >
                Pas vu
              </button>

              <button
                className="primary-button"
                onClick={() => saveOpinion('like')}
              >
                J’aime
              </button>
            </div>
          </div>
        </section>

        <div className="progress-track">
          <div
            className="progress-value"
            style={{ width: `${progress}%` }}
          />
        </div>

        <p className="privacy-message">
          Tes réponses servent uniquement à améliorer le match du groupe.
        </p>
      </section>
    </main>
  )
}

export default PreferencesPage