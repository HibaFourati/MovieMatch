import { useNavigate, useSearchParams } from 'react-router-dom'

const members = [
  {
    id: 1,
    name: 'Hiba',
    initial: 'H',
    role: 'Hôte',
    color: 'purple',
  },
  {
    id: 2,
    name: 'Sarah',
    initial: 'S',
    role: 'Prête',
    color: 'pink',
  },
  {
    id: 3,
    name: 'Lina',
    initial: 'L',
    role: 'Prête',
    color: 'blue',
  },
]

function RoomPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()

  const roomCode = searchParams.get('code') || 'AB12CD'

  const copyRoomCode = async () => {
    await navigator.clipboard.writeText(roomCode)
    alert('Code copié !')
  }

  const startSelection = () => {
    navigate('/preferences')
  }

  return (
    <main className="room-page">
      <header className="navbar">
        <button
          className="logo logo-button"
          onClick={() => navigate('/')}
        >
          <span className="logo-icon">M</span>
          <span>MovieMatch</span>
        </button>

        <span className="step">Room</span>
      </header>

      <section className="room-container">
        <div className="room-heading">
          <p className="eyebrow">VOTRE GROUPE</p>

          <h1>Movie Night</h1>

          <p>
            Invitez votre groupe et démarrez quand tout le monde est prêt.
          </p>
        </div>

        <div className="room-grid">
          <section className="room-card">
            <p className="card-label">CODE DE LA ROOM</p>

            <div className="room-code-row">
              <strong>{roomCode}</strong>

              <button
                className="secondary-button"
                onClick={copyRoomCode}
              >
                Copier le code
              </button>
            </div>

            <div className="card-separator" />

            <h2>{members.length} membres connectés</h2>

            <div className="member-list">
              {members.map((member) => (
                <div className="member" key={member.id}>
                  <span
                    className={`avatar avatar-${member.color}`}
                  >
                    {member.initial}
                  </span>

                  <span className="member-name">
                    {member.name}
                  </span>

                  <span
                    className={
                      member.role === 'Hôte'
                        ? 'member-status host-status'
                        : 'member-status ready-status'
                    }
                  >
                    {member.role}
                  </span>
                </div>
              ))}
            </div>
          </section>

          <section className="room-card start-card">
            <h2>Tout le monde est là ?</h2>

            <p>
              Chaque membre choisira ses genres préférés puis
              évaluera quelques films.
            </p>

            <div className="room-details">
              <span>≈ 2 min</span>
              <span>10 films</span>
              <span>Privé</span>
            </div>

            <button
              className="primary-button"
              onClick={startSelection}
            >
              Commencer la sélection
            </button>

            <small>Seul l’hôte peut démarrer</small>
          </section>
        </div>
      </section>
    </main>
  )
}

export default RoomPage