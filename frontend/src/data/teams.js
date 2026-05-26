// Mapping nama tim Indonesia ke ISO country code untuk flagcdn.com
// 48 tim FIFA World Cup 2026
export const TEAM_FLAGS = {
  // Grup A
  'Meksiko': 'mx',
  'Afrika Selatan': 'za',
  'Korea Selatan': 'kr',
  'Ceko': 'cz',
  // Grup B
  'Kanada': 'ca',
  'Bosnia': 'ba',
  'Qatar': 'qa',
  'Swiss': 'ch',
  // Grup C
  'Brazil': 'br',
  'Maroko': 'ma',
  'Haiti': 'ht',
  'Skotlandia': 'gb-sct',
  // Grup D
  'Amerika Serikat': 'us',
  'Paraguay': 'py',
  'Australia': 'au',
  'Bolivia': 'bo',
  // Grup E
  'Jerman': 'de',
  'Curaçao': 'cw',
  'Pantai Gading': 'ci',
  'Ekuador': 'ec',
  // Grup F
  'Belanda': 'nl',
  'Jepang': 'jp',
  'Ukraina': 'ua',
  'Tunisia': 'tn',
  // Grup G
  'Belgia': 'be',
  'Mesir': 'eg',
  'Iran': 'ir',
  'Selandia Baru': 'nz',
  // Grup H
  'Spanyol': 'es',
  'Tanjung Verde': 'cv',
  'Arab Saudi': 'sa',
  'Uruguay': 'uy',
  // Grup I
  'Prancis': 'fr',
  'Senegal': 'sn',
  'DR Kongo': 'cd',
  'Norwegia': 'no',
  // Grup J
  'Argentina': 'ar',
  'Aljazair': 'dz',
  'Austria': 'at',
  'Yordania': 'jo',
  // Grup K
  'Portugal': 'pt',
  'Italia': 'it',
  'Uzbekistan': 'uz',
  'Kolombia': 'co',
  // Grup L
  'Inggris': 'gb-eng',
  'Kroasia': 'hr',
  'Ghana': 'gh',
  'Panama': 'pa',
  // Common aliases
  'Indonesia': 'id',
  'Polandia': 'pl',
  'Denmark': 'dk',
};

export const getFlagUrl = (teamName, size = 40) => {
  const code = TEAM_FLAGS[teamName];
  if (!code) return null;
  return `https://flagcdn.com/w${size}/${code}.png`;
};
