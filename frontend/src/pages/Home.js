import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Header } from '../components/Header';
import { TeamFlag } from '../components/TeamFlag';
import { Calendar, MapPin } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const Home = () => {
  const [fixtures, setFixtures] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchFixtures();
  }, []);

  const fetchFixtures = async () => {
    try {
      const { data } = await axios.get(`${API}/fixtures`);
      setFixtures(data.filter(f => f.status === 'scheduled'));
    } catch (error) {
      console.error('Error fetching fixtures:', error);
    } finally {
      setLoading(false);
    }
  };

  const groupByDate = (fixtures) => {
    const grouped = {};
    fixtures.forEach((fixture) => {
      if (!grouped[fixture.date]) {
        grouped[fixture.date] = [];
      }
      grouped[fixture.date].push(fixture);
    });
    return grouped;
  };

  const groupedFixtures = groupByDate(fixtures);

  return (
    <div className="min-h-screen bg-[#0A0A0A]">
      <Header />
      <div className="hero-section">
        <div className="hero-overlay">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24">
            <div className="inline-block mb-3 px-3 py-1 border border-[#39FF14]/50 rounded-sm bg-[#39FF14]/10">
              <span className="text-[#39FF14] text-xs uppercase tracking-[0.3em] font-bold">FIFA Tournament</span>
            </div>
            <h1 className="font-hero text-4xl sm:text-6xl lg:text-8xl leading-none mb-6 hero-title-glow">
              <span className="text-white">Poker</span><span className="text-[#39FF14]">BOYA</span>
              <br />
              <span className="text-white">WORLD CUP </span>
              <span className="hero-title-gradient">2026</span>
            </h1>
            <p className="text-base sm:text-lg text-[#A0A0AB] max-w-2xl font-['DM_Sans']">
              Pantau jadwal, hasil pertandingan, klasemen grup, dan fase knockout Piala Dunia 2026
            </p>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
        <h2 className="text-2xl sm:text-4xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-6 sm:mb-8">
          Jadwal Pertandingan
        </h2>

        {loading ? (
          <div className="text-center py-12">
            <div className="text-[#39FF14] text-lg font-bold uppercase">Loading...</div>
          </div>
        ) : fixtures.length === 0 ? (
          <div className="text-center py-12 bg-[#12121A] border border-white/10 rounded-sm">
            <p className="text-[#A0A0AB] text-lg">Belum ada jadwal pertandingan</p>
          </div>
        ) : (
          <div className="space-y-6 sm:space-y-8">
            {Object.keys(groupedFixtures).sort().map((date) => (
              <div key={date}>
                <div className="flex items-center space-x-2 mb-4">
                  <Calendar className="w-5 h-5 text-[#39FF14] flex-shrink-0" />
                  <h3 className="text-base sm:text-xl font-bold text-white uppercase">
                    {new Date(date).toLocaleDateString('id-ID', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
                  </h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {groupedFixtures[date].map((fixture) => (
                    <div
                      key={fixture.id}
                      data-testid={`fixture-card-${fixture.id}`}
                      className="match-card bg-[#12121A] border border-white/10 rounded-sm p-4 sm:p-6 hover:border-[#39FF14]/30"
                    >
                      <div className="flex items-center justify-between mb-4">
                        <span className="text-[10px] sm:text-xs uppercase tracking-wider text-[#39FF14] font-bold bg-[#39FF14]/10 px-2 py-1 rounded-sm">
                          {fixture.match_type}
                        </span>
                        <span className="text-sm font-bold text-white">{fixture.time} WIB</span>
                      </div>
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex-1">
                          <TeamFlag team={fixture.home_team} size="md" />
                        </div>
                        <div className="px-2 sm:px-4 text-[#A0A0AB] font-bold text-sm">VS</div>
                        <div className="flex-1 flex justify-end">
                          <div className="flex items-center space-x-2 flex-row-reverse space-x-reverse">
                            <TeamFlag team={fixture.away_team} size="md" />
                          </div>
                        </div>
                      </div>
                      {fixture.stadium && (
                        <div className="flex items-center justify-center space-x-1 text-xs sm:text-sm text-[#A0A0AB] pt-3 border-t border-white/5">
                          <MapPin className="w-3 h-3 sm:w-4 sm:h-4 flex-shrink-0" />
                          <span className="truncate">{fixture.stadium}</span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
