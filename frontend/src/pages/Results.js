import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Header } from '../components/Header';
import { TeamFlag } from '../components/TeamFlag';
import { Trophy, Clock } from 'lucide-react';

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
          <div className="bg-gradient-to-br from-[#12121A] to-[#1C1C26] border border-[#39FF14]/20 rounded-sm p-8 sm:p-16 text-center">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-[#39FF14]/10 rounded-full mb-6">
              <Clock className="w-10 h-10 text-[#39FF14]" />
            </div>
            <div className="inline-block mb-4 px-4 py-1 border border-[#39FF14]/50 rounded-sm bg-[#39FF14]/10">
              <span className="text-[#39FF14] text-xs uppercase tracking-[0.3em] font-bold">Coming Soon</span>
            </div>
            <h3 className="font-hero text-3xl sm:text-5xl text-white mb-4">
              BELUM ADA HASIL
            </h3>
            <p className="text-[#A0A0AB] max-w-md mx-auto text-sm sm:text-base">
              Piala Dunia 2026 akan dimulai pada <span className="text-white font-bold">11 Juni 2026</span>. Hasil pertandingan akan tampil di sini setelah pertandingan selesai.
            </p>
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
