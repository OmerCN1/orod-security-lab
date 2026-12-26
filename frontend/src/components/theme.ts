export type Theme = 'light' | 'dark'

const KEY = 'orod-theme'

/** Storage can be missing or blocked by the browser; the theme then follows the system. */
export function storedTheme(): Theme | null {
  try {
    const value = localStorage.getItem(KEY)
    return value === 'light' || value === 'dark' ? value : null
  } catch {
    return null
  }
}

/** An explicit choice wins; without one the CSS follows the operating system. */
export function applyStoredTheme(): void {
  const theme = storedTheme()
  if (theme) document.documentElement.dataset.theme = theme
}

export function chooseTheme(theme: Theme): void {
  document.documentElement.dataset.theme = theme
  try {
    localStorage.setItem(KEY, theme)
  } catch {
    // The choice still applies to this page; it just is not remembered.
  }
}
