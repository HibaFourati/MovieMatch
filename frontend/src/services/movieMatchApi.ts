export type MemberPreferences = {
  name: string
  preferred_genres: string[]
}

export type MovieRecommendation = {
  movieId: number
  title: string
  genres: string
  rating_mean: number
  rating_count: number
  group_match_percentage: number
  [key: string]: string | number
}

export type GroupRecommendationResponse = {
  members: string[]
  recommendation_count: number
  recommendations: MovieRecommendation[]
}

const getApiBaseUrl = () => {
  // En production (Azure), la pipeline fournit l'adresse de l'API
  const configuredUrl = import.meta.env.VITE_API_URL
  if (configuredUrl) {
    return configuredUrl.replace(/\/$/, '')
  }

  const { protocol, hostname } = window.location

  if (hostname.endsWith('.app.github.dev')) {
    const backendHostname = hostname.replace(
      /-5173(?=\.app\.github\.dev$)/,
      '-8000',
    )

    return `${protocol}//${backendHostname}`
  }
  return `${protocol}//${hostname}:8000`
}

export const requestGroupRecommendations = async (
  members: MemberPreferences[],
  numberOfResults = 3,
): Promise<GroupRecommendationResponse> => {
  const response = await fetch(
    `${getApiBaseUrl()}/recommendations/group`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        members,
        number_of_results: numberOfResults,
      }),
    },
  )

  if (!response.ok) {
    const errorBody = await response.text()

    throw new Error(
      `Erreur API ${response.status} : ${errorBody}`,
    )
  }

  return response.json()
}