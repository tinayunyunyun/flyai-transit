/**
 * Resolves image paths for airport-specific assets.
 * Each airport has a standard image set; aliases handle naming inconsistencies.
 */

// Per-airport aliases for image keys that don't match filenames
const IMAGE_ALIASES: Record<string, Record<string, string>> = {
  DOH: {
    security: 'services',   // DOH security photos are named services.jpg
    gate: 'lounges',        // DOH gate area photos named lounges.jpg
  },
}

export function resolveStepImage(airportIata: string, imageKey: string): string {
  const iata = airportIata.toUpperCase()
  const aliases = IMAGE_ALIASES[iata]
  const resolvedKey = aliases?.[imageKey] ?? imageKey
  return `/images/${iata.toLowerCase()}/${resolvedKey}.jpg`
}

export function resolveHeroImage(airportIata: string): string {
  return `/images/${airportIata.toLowerCase()}/hero-banner-1200.jpg`
}

export function resolveAttractionImage(city: string, key: string): string {
  return `/images/${city.toLowerCase()}-attractions/${key}.jpg`
}

export function resolveAircraftImage(): string {
  return '/images/airplane-a350.png'
}
