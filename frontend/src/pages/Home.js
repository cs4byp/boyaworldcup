import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Header } from '../components/Header';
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
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
            <h1 className="text-5xl sm:text-6xl font-[900] uppercase tracking-tighter leading-none text-white font-['Barlow_Condensed'] mb-4">
              POKERBOYA WORLD CUP 2026
            </h1>
            <p className="text-lg text-[#A0A0AB] max-w-2xl">Track jadwal, hasil, dan klasemen Piala Dunia 2026</p>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <h2 className="text-3xl sm:text-4xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed'] mb-8">
          Jadwal Pertandingan
        </h2>

        {loading ? (
          <div className="text-center py-12">
            <div className="text-[#39FF14] text-lg font-bold uppercase">Loading...</div>
          </div>
        ) : fixtures.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-[#A0A0AB] text-lg">Belum ada jadwal pertandingan</p>
          </div>
        ) : (
          <div className="space-y-8">
            {Object.keys(groupedFixtures).sort().map((date) => (
              <div key={date}>
                <div className="flex items-center space-x-2 mb-4">
                  <Calendar className="w-5 h-5 text-[#39FF14]" />
                  <h3 className="text-xl font-bold text-white uppercase">{new Date(date).toLocaleDateString('id-ID', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {groupedFixtures[date].map((fixture) => (
                    <div
                      key={fixture.id}
                      data-testid={`fixture-card-${fixture.id}`}
                      className="match-card bg-[#12121A] border border-white/10 rounded-sm p-6 hover:border-white/20"
                    >
                      <div className="flex items-center justify-between mb-4">
                        <span className="text-xs uppercase tracking-wider text-[#A0A0AB] font-bold">{fixture.stage}</span>
                        <span className="text-sm font-bold text-[#39FF14]">{fixture.time}</span>
                      </div>
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex-1 text-center">
                          <div className="text-lg font-bold text-white uppercase">{fixture.home_team}</div>
                        </div>
                        <div className="px-4 text-[#A0A0AB] font-bold">VS</div>
                        <div className="flex-1 text-center">
                          <div className="text-lg font-bold text-white uppercase">{fixture.away_team}</div>
                        </div>
                      </div>
                      {fixture.group && (
                        <div className="text-xs uppercase tracking-wider text-[#A0A0AB] mb-2">Grup {fixture.group}</div>
                      )}
                      {fixture.stadium && (
                        <div className="flex items-center space-x-1 text-sm text-[#A0A0AB]">
                          <MapPin className="w-4 h-4" />
                          <span>{fixture.stadium}</span>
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