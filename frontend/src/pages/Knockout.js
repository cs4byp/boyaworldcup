import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Header } from '../components/Header';
import { Target } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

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
    const rounds = {
      'Round of 16': [],
      'Quarter Final': [],
      'Semi Final': [],
      '3rd Place': [],
      'Final': []
    };
    matches.forEach((match) => {
      if (rounds[match.round]) {
        rounds[match.round].push(match);
      }
    });
    return rounds;
  };

  const groupedMatches = groupByRound(knockout);

  const MatchCard = ({ match }) => (
    <div data-testid={`knockout-match-${match.id}`} className="bg-[#12121A] border border-white/10 rounded-sm p-4 mb-4 min-w-[220px]">
      <div className="space-y-2">
        <div className={`flex items-center justify-between p-2 rounded-sm ${
          match.home_score !== null && match.home_score > match.away_score ? 'bg-[#1C1C26]' : ''
        }`}>
          <span className="text-sm font-bold text-white uppercase">{match.home_team}</span>
          <span className="text-lg font-[900] text-[#39FF14] ml-3">
            {match.home_score !== null ? match.home_score : '-'}
          </span>
        </div>
        <div className={`flex items-center justify-between p-2 rounded-sm ${
          match.away_score !== null && match.away_score > match.home_score ? 'bg-[#1C1C26]' : ''
        }`}>
          <span className="text-sm font-bold text-white uppercase">{match.away_team}</span>
          <span className="text-lg font-[900] text-[#39FF14] ml-3">
            {match.away_score !== null ? match.away_score : '-'}
          </span>
        </div>
      </div>
      {match.status === 'finished' && (
        <div className="mt-2 text-center">
          <span className="bg-white/10 text-[#A0A0AB] text-[10px] font-bold px-2 py-1 rounded-sm uppercase tracking-wider">
            Selesai
          </span>
        </div>
      )}
    </div>
  );

  return (
    <div className="min-h-screen bg-[#0A0A0A]">
      <Header />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="flex items-center space-x-3 mb-8">
          <Target className="w-8 h-8 text-[#39FF14]" />
          <h2 className="text-3xl sm:text-4xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed']">
            Fase Knockout
          </h2>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="text-[#39FF14] text-lg font-bold uppercase">Loading...</div>
          </div>
        ) : knockout.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-[#A0A0AB] text-lg">Belum ada data knockout</p>
          </div>
        ) : (
          <div className="overflow-x-auto pb-4">
            <div className="flex space-x-8 min-w-max">
              {Object.entries(groupedMatches).map(([round, matches]) => (
                matches.length > 0 && (
                  <div key={round} data-testid={`knockout-round-${round.toLowerCase().replace(/\s+/g, '-')}`} className="flex-shrink-0">
                    <h3 className="text-xl font-bold uppercase text-white font-['Barlow_Condensed'] mb-4 text-center">
                      {round}
                    </h3>
                    <div className="space-y-4">
                      {matches.map((match) => (
                        <MatchCard key={match.id} match={match} />
                      ))}
                    </div>
                  </div>
                )
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};