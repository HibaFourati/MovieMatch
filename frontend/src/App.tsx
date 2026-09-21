import { useState } from 'react'
import './App.css'

function App() {
  const [roomCode, setRoomCode] = useState('')

  const createRoom = () => {
    alert('La création de room sera développée ensuite.')
  }

  const joinRoom = () => {
    if (!roomCode.trim()) {
      alert('Entre d’abord le code de la room.')
      return
    }

    alert(`Tentative pour rejoindre la room ${roomCode}`)
  }

  return (
    <main className="home">
      <header className="navbar">
        <a className="logo" href="/">
          <span className="logo-icon">M</span>
          <span>MovieMatch</span>
        </a>

        <span className="step">Accueil</span>
      </header>

      <section className="hero">
        <div className="hero-content">
          <p className="eyebrow">VOTRE PROCHAINE SOIRÉE FILM</p>

          <h1>
            Le bon film.
            <br />
            <span>Pour tout le monde.</span>
          </h1>

          <p className="description">
            Fini les longues minutes à chercher. Créez une room,
            combinez vos goûts et trouvez le film qui met tout
            votre groupe d’accord.
          </p>

          <button className="primary-button" onClick={createRoom}>
            Créer une room
          </button>

          <p className="separator">ou rejoindre avec un code</p>

          <div className="join-form">
            <input
              type="text"
              placeholder="Ex. AB12CD"
              value={roomCode}
              maxLength={6}
              onChange={(event) =>
                setRoomCode(event.target.value.toUpperCase())
              }
            />

            <button className="secondary-button" onClick={joinRoom}>
              Rejoindre
            </button>
          </div>
        </div>

        <div className="movie-showcase">
          <article className="movie-card movie-card-blue">
            <div>
              <h2>INCEPTION</h2>
              <p>Sci-fi · Thriller</p>
            </div>
          </article>

          <article className="movie-card movie-card-orange">
            <div>
              <h2>LA LA LAND</h2>
              <p>Musical · Romance</p>
            </div>
          </article>

          <article className="movie-card movie-card-green">
            <div>
              <h2>PARASITE</h2>
              <p>Thriller · Drame</p>
            </div>
          </article>

          <p className="showcase-text">
            Des goûts différents. Un seul match.
          </p>
        </div>
      </section>
    </main>
  )
}

export default App