import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Header } from '../components/Header';
import { TeamFlag } from '../components/TeamFlag';
import { Trophy } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const Results = () => {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchResults();
  }, []);

  const fetchResults = async () => {
    try {
      const { data } = await axios.get(`${API}/results`);
      setResults(data);
    } catch (error) {
      console.error('Error fetching results:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0A0A0A]">
      <Header />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
        <div className="flex items-center space-x-3 mb-6 sm:mb-8">
          <Trophy className="w-7 h-7 sm:w-8 sm:h-8 text-[#39FF14]" />
          <h2 className="text-2xl sm:text-4xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed']">
            Hasil Pertandingan
          </h2>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="text-[#39FF14] text-lg font-bold uppercase">Loading...</div>
          </div>
        ) : results.length === 0 ? (
          <div className="text-center py-12 bg-[#12121A] border border-white/10 rounded-sm">
            <p className="text-[#A0A0AB] text-lg">Belum ada hasil pertandingan</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {results.map((result) => (
              <div
                key={result.id}
                data-testid={`result-card-${result.id}`}
                className="match-card bg-[#12121A] border border-white/10 rounded-sm p-4 sm:p-6 hover:border-[#39FF14]/30"
              >
                <div className="flex items-center justify-between mb-4">
                  <span className="text-[10px] sm:text-xs uppercase tracking-wider text-[#39FF14] font-bold bg-[#39FF14]/10 px-2 py-1 rounded-sm">
                    {result.match_type}
                  </span>
                  <span className="bg-white/10 text-[#A0A0AB] text-[10px] font-bold px-2 py-1 rounded-sm uppercase tracking-wider">
                    Selesai
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <div className="flex-1 flex flex-col items-center">
                    <TeamFlag team={result.home_team} size="lg" showName={false} />
                    <div className={`text-xs sm:text-sm font-bold uppercase mt-2 text-center ${
                      result.home_score > result.away_score ? 'text-white' : 'text-[#A0A0AB]'
                    }`}>
                      {result.home_team}
                    </div>
                    <div className="text-3xl sm:text-4xl font-[900] text-[#39FF14] mt-2">{result.home_score}</div>
                  </div>
                  <div className="px-4 sm:px-6 text-[#A0A0AB] font-bold text-2xl">-</div>
                  <div className="flex-1 flex flex-col items-center">
                    <TeamFlag team={result.away_team} size="lg" showName={false} />
                    <div className={`text-xs sm:text-sm font-bold uppercase mt-2 text-center ${
                      result.away_score > result.home_score ? 'text-white' : 'text-[#A0A0AB]'
                    }`}>
                      {result.away_team}
                    </div>
                    <div className="text-3xl sm:text-4xl font-[900] text-[#39FF14] mt-2">{result.away_score}</div>
                  </div>
                </div>
                <div className="text-xs uppercase tracking-wider text-[#A0A0AB] mt-4 text-center pt-3 border-t border-white/5">
                  {new Date(result.date).toLocaleDateString('id-ID', { year: 'numeric', month: 'long', day: 'numeric' })}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
