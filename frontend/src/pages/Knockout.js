import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Header } from '../components/Header';
import { TeamFlag } from '../components/TeamFlag';
import { Target, Clock } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ROUND_ORDER = ['32 Besar', '16 Besar', 'Perempat Final', 'Semi Final', 'Perebutan Juara 3', 'Final'];

export const Knockout = () => {
  const [knockout, setKnockout] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchKnockout();
  }, []);

  const fetchKnockout = async () => {
    try {
      const { data } = await axios.get(`${API}/knockout`);
      setKnockout(data);
    } catch (error) {
      console.error('Error fetching knockout:', error);
    } finally {
      setLoading(false);
    }
  };

  const groupByRound = (matches) => {
    const rounds = {};
    ROUND_ORDER.forEach(r => { rounds[r] = []; });
    matches.forEach((match) => {
      if (rounds[match.round]) {
        rounds[match.round].push(match);
      }
    });
    return rounds;
  };

  const groupedMatches = groupByRound(knockout);
  const activeRounds = ROUND_ORDER.filter(r => groupedMatches[r] && groupedMatches[r].length > 0);

  const MatchCard = ({ match }) => (
    <div data-testid={`knockout-match-${match.id}`} className="bracket-card bg-[#12121A] border border-white/10 rounded-sm p-3 hover:border-[#39FF14]/30 transition-colors w-[220px]">
      <div className="space-y-2">
        <div className={`flex items-center justify-between p-2 rounded-sm ${
          match.home_score !== null && match.home_score > match.away_score ? 'bg-[#1C1C26] border-l-2 border-[#39FF14]' : ''
        }`}>
          <TeamFlag team={match.home_team} size="sm" />
          <span className="text-base font-[900] text-[#39FF14] ml-3">
            {match.home_score !== null ? match.home_score : '-'}
          </span>
        </div>
        <div className={`flex items-center justify-between p-2 rounded-sm ${
          match.away_score !== null && match.away_score > match.home_score ? 'bg-[#1C1C26] border-l-2 border-[#39FF14]' : ''
        }`}>
          <TeamFlag team={match.away_team} size="sm" />
          <span className="text-base font-[900] text-[#39FF14] ml-3">
            {match.away_score !== null ? match.away_score : '-'}
          </span>
        </div>
      </div>
      <div className="mt-2 text-center">
        <span className={`text-[9px] font-bold px-2 py-0.5 rounded-sm uppercase tracking-wider ${
          match.status === 'finished' ? 'bg-white/10 text-[#A0A0AB]' : 'bg-[#39FF14]/10 text-[#39FF14]'
        }`}>
          {match.status === 'finished' ? 'Selesai' : 'Akan Datang'}
        </span>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-[#0A0A0A]">
      <Header />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
        <div className="flex items-center space-x-3 mb-6 sm:mb-8">
          <Target className="w-7 h-7 sm:w-8 sm:h-8 text-[#39FF14]" />
          <h2 className="text-2xl sm:text-4xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed']">
            Fase Knockout
          </h2>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="text-[#39FF14] text-lg font-bold uppercase">Loading...</div>
          </div>
        ) : knockout.length === 0 ? (
          <div className="bg-gradient-to-br from-[#12121A] to-[#1C1C26] border border-[#39FF14]/20 rounded-sm p-8 sm:p-16 text-center">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-[#39FF14]/10 rounded-full mb-6">
              <Clock className="w-10 h-10 text-[#39FF14]" />
            </div>
            <div className="inline-block mb-4 px-4 py-1 border border-[#39FF14]/50 rounded-sm bg-[#39FF14]/10">
              <span className="text-[#39FF14] text-xs uppercase tracking-[0.3em] font-bold">Coming Soon</span>
            </div>
            <h3 className="font-hero text-3xl sm:text-5xl text-white mb-4">
              FASE GUGUR BELUM DIMULAI
            </h3>
            <p className="text-[#A0A0AB] max-w-md mx-auto text-sm sm:text-base mb-6">
              Round of 32 akan dimulai <span className="text-white font-bold">28 Juni 2026</span> setelah fase grup selesai. Top 2 setiap grup + 8 peringkat 3 terbaik akan lolos.
            </p>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 max-w-xl mx-auto mt-8">
              {['32 Besar', '16 Besar', 'Perempat Final', 'Semi Final', 'Perebutan 3', 'Final'].map((round) => (
                <div key={round} className="bg-black/40 border border-white/10 rounded-sm p-3 text-center">
                  <div className="text-[#A0A0AB] text-[10px] uppercase tracking-wider font-bold">{round}</div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div className="overflow-x-auto pb-4 bracket-container">
            <div className="flex items-stretch space-x-6 sm:space-x-8 min-w-max relative">
              {activeRounds.map((round, roundIdx) => (
                <div key={round} data-testid={`knockout-round-${round.toLowerCase().replace(/\s+/g, '-')}`} className="flex-shrink-0 flex flex-col">
                  <div className="mb-4 text-center">
                    <h3 className="text-base sm:text-xl font-bold uppercase text-white font-['Barlow_Condensed']">
                      {round}
                    </h3>
                    <div className="h-1 w-12 bg-[#39FF14] mx-auto mt-2"></div>
                  </div>
                  <div className="flex-1 flex flex-col justify-around space-y-3">
                    {groupedMatches[round].map((match) => (
                      <div key={match.id} className="bracket-match-wrapper relative">
                        <MatchCard match={match} />
                        {roundIdx < activeRounds.length - 1 && (
                          <div className="bracket-connector hidden sm:block"></div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
