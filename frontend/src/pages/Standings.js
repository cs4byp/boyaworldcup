import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Header } from '../components/Header';
import { Award } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const Standings = () => {
  const [standings, setStandings] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStandings();
  }, []);

  const fetchStandings = async () => {
    try {
      const { data } = await axios.get(`${API}/standings`);
      setStandings(data);
    } catch (error) {
      console.error('Error fetching standings:', error);
    } finally {
      setLoading(false);
    }
  };

  const groupByGroup = (standings) => {
    const grouped = {};
    standings.forEach((standing) => {
      if (!grouped[standing.group]) {
        grouped[standing.group] = [];
      }
      grouped[standing.group].push(standing);
    });
    Object.keys(grouped).forEach((group) => {
      grouped[group].sort((a, b) => b.points - a.points || b.goal_diff - a.goal_diff);
    });
    return grouped;
  };

  const groupedStandings = groupByGroup(standings);
  const groups = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'];

  return (
    <div className="min-h-screen bg-[#0A0A0A]">
      <Header />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="flex items-center space-x-3 mb-8">
          <Award className="w-8 h-8 text-[#39FF14]" />
          <h2 className="text-3xl sm:text-4xl font-bold uppercase tracking-tight text-white font-['Barlow_Condensed']">
            Klasemen Grup
          </h2>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="text-[#39FF14] text-lg font-bold uppercase">Loading...</div>
          </div>
        ) : standings.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-[#A0A0AB] text-lg">Belum ada data klasemen</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {groups.map((group) => (
              groupedStandings[group] && groupedStandings[group].length > 0 && (
                <div key={group} data-testid={`group-${group}-table`} className="bg-[#12121A] border border-white/10 rounded-sm overflow-hidden">
                  <div className="bg-[#1C1C26] px-6 py-4 border-b border-white/10">
                    <h3 className="text-2xl font-bold uppercase text-white font-['Barlow_Condensed']">Grup {group}</h3>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="border-b border-white/20">
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Pos</th>
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 font-bold">Tim</th>
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 text-center font-bold">P</th>
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 text-center font-bold">W</th>
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 text-center font-bold">D</th>
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 text-center font-bold">L</th>
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 text-center font-bold">GD</th>
                          <th className="text-xs uppercase tracking-wider text-[#A0A0AB] py-3 px-4 text-center font-bold">Pts</th>
                        </tr>
                      </thead>
                      <tbody>
                        {groupedStandings[group].map((standing, index) => (
                          <tr
                            key={standing.id}
                            data-testid={`standing-row-${standing.id}`}
                            className={`border-b border-white/10 hover:bg-white/5 cursor-pointer ${
                              index < 2 ? 'bg-[#1C1C26] border-l-2 border-[#39FF14]' : ''
                            }`}
                          >
                            <td className="py-3 px-4 text-white font-bold">{index + 1}</td>
                            <td className="py-3 px-4 text-white font-bold uppercase">{standing.team}</td>
                            <td className="py-3 px-4 text-center text-[#A0A0AB]">{standing.played}</td>
                            <td className="py-3 px-4 text-center text-[#A0A0AB]">{standing.won}</td>
                            <td className="py-3 px-4 text-center text-[#A0A0AB]">{standing.draw}</td>
                            <td className="py-3 px-4 text-center text-[#A0A0AB]">{standing.lost}</td>
                            <td className="py-3 px-4 text-center text-[#A0A0AB]">{standing.goal_diff > 0 ? '+' : ''}{standing.goal_diff}</td>
                            <td className="py-3 px-4 text-center text-[#39FF14] font-bold">{standing.points}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )
            ))}
          </div>
        )}
      </div>
    </div>
  );
};