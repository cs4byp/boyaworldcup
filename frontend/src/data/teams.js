// Mapping nama tim Indonesia ke ISO country code untuk flagcdn.com
export const TEAM_FLAGS = {
  // Grup A
  'Indonesia': 'id',
  'Brazil': 'br',
  'Belgia': 'be',
  'Maroko': 'ma',
  // Grup B
  'Argentina': 'ar',
  'Meksiko': 'mx',
  'Polandia': 'pl',
  'Arab Saudi': 'sa',
  // Grup C
  'Prancis': 'fr',
  'Denmark': 'dk',
  'Tunisia': 'tn',
  'Australia': 'au',
  // Grup D
  'Inggris': 'gb-eng',
  'Iran': 'ir',
  'Amerika Serikat': 'us',
  'Wales': 'gb-wls',
  // Grup E
  'Spanyol': 'es',
  'Jerman': 'de',
  'Jepang': 'jp',
  'Kosta Rika': 'cr',
  // Grup F
  'Belanda': 'nl',
  'Senegal': 'sn',
  'Ekuador': 'ec',
  'Qatar': 'qa',
  // Grup G
  'Portugal': 'pt',
  'Korea Selatan': 'kr',
  'Uruguay': 'uy',
  'Ghana': 'gh',
  // Grup H
  'Kroasia': 'hr',
  'Italia': 'it',
  'Kanada': 'ca',
  'Kamerun': 'cm',
  // Common aliases
  'Inggris Raya': 'gb',
  'USA': 'us',
  'Korea': 'kr',
  'Jerman Barat': 'de',
};

export const getFlagUrl = (teamName, size = 40) => {
  const code = TEAM_FLAGS[teamName];
  if (!code) return null;
  return `https://flagcdn.com/w${size}/${code}.png`;
};
